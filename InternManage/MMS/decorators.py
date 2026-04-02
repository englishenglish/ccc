# decorators.py
from django.http import HttpResponseForbidden
from django.contrib.auth.decorators import login_required
from functools import wraps
from .models import User, Area, DepartmentGroup


def superuser_required(view_func):
    @wraps(view_func)
    @login_required
    def _wrapped_view(request, *args, **kwargs):
        # 判断用户是否已经登录，并且是超级管理员,并且是管理的所有地区和所有的组才能看到
        user_id = request.user.id
        user = User.object.get(id=user_id)
        areas = user.extension_area.all()
        groups = user.extension_department.all()
        use_areas = [area.area_title for area in areas]
        use_groups = [group.group_title for group in groups]
        all_areas = [area.area_title for area in Area.objects.all()]
        all_groups = [group.group_title for group in DepartmentGroup.objects.all()]
        if (request.user.is_superuser) and (use_areas == all_areas) and (use_groups == all_groups):
            return view_func(request, *args, **kwargs)
        else:
            return HttpResponseForbidden("你没有权限访问此页面")

    return _wrapped_view


def ordinary_superuser_required(view_func):
    @wraps(view_func)
    @login_required
    def _wrapped_view(request, *args, **kwargs):
        # 判断用户是否已经登录，并且是超级管理员
        if request.user.is_superuser:
            return view_func(request, *args, **kwargs)
        else:
            return HttpResponseForbidden("你没有权限访问此页面")

    return _wrapped_view
