from django.utils.deprecation import MiddlewareMixin
from ..models import Module,DemandCategory,Requirement,MonthDemand

class MyQueryMiddleware(MiddlewareMixin):
    def process_view(self, request, view_func, view_args, view_kwargs):
        # 执行重复的查询
        category_module_dic = {}  # 把种类和模块组合
        _ = [category_module_dic.setdefault(d.category_title, []) for d in DemandCategory.objects.all()]
        _ = [category_module_dic[m.category.category_title].append(m.module_title) for m in
             Module.objects.all()]
        # 将查询结果存储在请求对象上
        
        request.category_module_dic = category_module_dic



