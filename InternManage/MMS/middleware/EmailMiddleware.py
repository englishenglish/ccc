# from django.utils.deprecation import MiddlewareMixin

# class EmailMiddleware(MiddlewareMixin):
#     def process_view(self, request, view_func, view_args, view_kwargs):
#         # 执行重复的查询
#         """
#         北京、上海：周文杰
#         合肥：王祖燕
#         武汉：王启瑞、王祖燕
#         西安：魏宇波
#         昆明：王祖燕、魏宇波
#         """
#         #后续需要给对应的地区添加邮件  只需要在这边添加key value即可
#         email_dic = {
#           "北京":{"周文杰":"wjzhou15@iflytek.com","段克邪":"kxduan2@iflytek.com"},
#           "上海":{"周文杰":"wjzhou15@iflytek.com","段克邪":"kxduan2@iflytek.com"},
#           "合肥":{"王祖燕":"zywang9@iflytek.com","段克邪":"kxduan2@iflytek.com"},
#           "武汉":{"王启瑞":"qrwang14@iflytek.com","王祖燕":"zywang9@iflytek.com","段克邪":"kxduan2@iflytek.com"},
#           "西安":{"魏宇波":"ybwei@iflytek.com","段克邪":"kxduan2@iflytek.com"},
#           "昆明":{"王祖燕":"zywang9@iflytek.com","魏宇波":"ybwei@iflytek.com","段克邪":"kxduan2@iflytek.com"}
#         }  # 把种类和模块组合
#         # 将查询结果存储在请求对象上
        
#         request.email_dic = email_dic



