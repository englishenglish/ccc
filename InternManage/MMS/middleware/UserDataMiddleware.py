from django.shortcuts import get_object_or_404
from django.utils.deprecation import MiddlewareMixin
from django.contrib.auth import get_user_model
from django.core.cache import cache
from ..models import Requirement,Intern
from django.db.models import Q,Min

User = get_user_model()


class UserDataMiddleware(MiddlewareMixin):
    def process_view(self, request, view_func, view_args, view_kwargs):
        # 检查用户是否已认证
        user = request.user
        if user.is_authenticated:
            # 尝试从缓存中获取用户数据
            user_data = cache.get(f'user_data_{user}')
            if user_data is None:
                # 缓存中不存在，则从数据库中获取
                # 假设extension_area和extension_department是User模型的外键或M2M关系
                areas = user.extension_area.all()
                groups = user.extension_department.all()
                is_superuser = user.is_superuser
                mentor_list = []
                demand_tags = None
                if is_superuser:
                    requirement_list = Requirement.objects.filter(Q(area__in=areas) & Q(group__in=groups))
                    interns_list = Intern.objects.filter(Q(stu_group__in=groups) & Q(stu_area__in=areas))

                    mentor_list = User.object.filter((Q(extension_area__in=areas)) & (Q(extension_department__in=groups))).distinct()
                    demand_tags = [(str(r["min_id"]), r["demand_tag"]) for r in requirement_list.values('demand_tag').distinct().annotate(min_id=Min('id'))]

                else:
                    requirement_list = Requirement.objects.filter(Q(mentor=user) & Q(isRefresh__in = ["1","2"]))
                    interns_list = Intern.objects.filter(mentor=user) 
                user_requirement_list = Requirement.objects.filter(mentor=user)
                # 将数据存储在缓存中，以便后续使用
                # 注意：这里我们存储的是整个用户数据字典，而不是单独的用户对象
                user_data = {
                    'user': user,
                    'areas': areas,
                    'groups': groups,
                    "is_superuser": is_superuser,
                    "requirement_list": requirement_list,
                    "mentor_list": mentor_list,
                    "interns_list":interns_list,
                    "user_requirement_list":user_requirement_list,
                    "demand_tags":demand_tags
                }
                cache.set(f'user_data_{user}', user_data, timeout=600)  # 加入缓存，时间600s

            # 将数据存储在请求对象的属性中，以便后续使用
            request.user_data = user_data
        else:
            # 用户未认证，可以设置一个默认值或None
            request.user_data = None
