import os
import uuid
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.core.files.storage import FileSystemStorage
from django.conf import settings

from .decorators import ordinary_superuser_required
from .extractPDF.resume_parser.main import get_all_info
from .forms import InternCreateForm


@csrf_exempt
@ordinary_superuser_required# 如果前端请求没有带 CSRF token，可以加上这个装饰器；如果前端带了，建议去掉以保证安全
def parse_resume_api(request):
    if request.method == 'POST':
        # 1. 获取前端上传的文件
        uploaded_file = request.FILES.get('file')  # 注意：前端 FormData 中 file 的字段名需对应

        if not uploaded_file:
            return JsonResponse({'status': 'error', 'message': '未找到上传的文件'}, status=400)

        # 2. 限制只处理 PDF (你目前的脚本只支持 PDF)
        if not uploaded_file.name.lower().endswith('.pdf'):
            return JsonResponse({'status': 'error', 'message': '目前仅支持 PDF 格式的文件'}, status=400)

        # 3. 将文件保存到服务器的 media 目录，以便后续解析和前端预览
        # 使用 UUID 重命名文件，防止文件名冲突或中文文件名报错
        ext = os.path.splitext(uploaded_file.name)[1]
        name = os.path.splitext(uploaded_file.name)[0]
        new_filename = f"{name}_{uuid.uuid4().hex}{ext}"

        fs = FileSystemStorage()
        saved_filename = fs.save(f"resumes/{new_filename}", uploaded_file)
        file_path = fs.path(saved_filename)  # 服务器上的绝对物理路径
        file_url = fs.url(saved_filename)  # 前端可以通过这个 URL 预览 PDF
        print(file_path)
        try:
            # 4. 调用你的解析函数
            # 注意：这里的 file_path 是服务器上的绝对路径
            parsed_data = get_all_info(file_path)
            print(parsed_data)
            # 5. 组装前端需要的 JSON 格式并返回
            response_data = {
                'status': 'success',
                'resume_file_url': file_url,  # 前端用于 PDF.js 渲染预览
                'parsed_data': parsed_data  # 包含 contact_token, education_token 等
            }
            return JsonResponse(response_data)

        except Exception as e:
            # 解析失败时的错误处理
            print(f"解析简历失败: {e}")
            return JsonResponse({'status': 'error', 'message': f'解析失败: {str(e)}'}, status=500)

    return JsonResponse({'status': 'error', 'message': '仅支持 POST 请求'}, status=405)


@ordinary_superuser_required
def resume_parse_view(request):
    """
    智能简历解析页面渲染视图
    直接复用 intern_add 的 GET 逻辑，确保表单动态选项完全一致
    """
    # 1. 从 request 中获取动态用户数据
    user_data = getattr(request, 'user_data', None)
    groups = user_data['groups']  # 组别
    areas = user_data['areas']  # 地区
    mentors = user_data["mentor_list"]  # 导师
    # 获取模块级联字典
    category_module_dic = request.category_module_dic

    # 2. 构造下拉菜单的 choices 列表
    group_choices = [(group.id, group.group_title) for group in groups]
    area_choices = [(area.id, area.area_title) for area in areas]
    mentors_choices = [(mentor.id, mentor.username) for mentor in mentors]

    # 3. 实例化表单并动态赋值 choices
    form = InternCreateForm(initial={
        'attendance_days': 5,
        'is_accommodation': 2
    })
    form.fields['stu_group'].choices = group_choices
    form.fields['stu_area'].choices = area_choices
    form.fields['mentor'].choices = mentors_choices

    # 4. 组装上下文并渲染前端页面
    context = {
        "form": form,
        "category_module_dic": category_module_dic
    }

    return render(request, "resume/resume_parse.html", context)