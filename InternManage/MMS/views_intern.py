import os
from django.core.paginator import Paginator
from django.shortcuts import render, redirect, reverse, get_object_or_404
from .forms import InternCreateForm
from django.db.models import Q
from .decorators import superuser_required, ordinary_superuser_required
from .models import Intern,Requirement
from django.http import HttpResponse, FileResponse, JsonResponse
from django.conf import settings
from .LibCode.date_folders import create_date_folder_files
from django.views.decorators.cache import cache_page
from django.contrib.auth.decorators import login_required
from .LibCode.date_exist import is_date_today
import pandas as pd
from urllib.parse import urlparse, parse_qs
from datetime import date

@ordinary_superuser_required
def intern_expire_warning(request):
    today = date.today()

    interns = Intern.objects.filter(
        exit_time__lte=today,
        status="10"
    )

    data = []
    for i in interns:
        data.append({
            "id": i.id,
            "name": i.name,
            "exit_time": i.exit_time.strftime("%Y-%m-%d"),
            "mentor": i.mentor.username
        })

    return JsonResponse({
        "count": len(data),
        "data": data
    })

@ordinary_superuser_required
def intern_add(request):
    user_data = getattr(request, f'user_data', None)
    groups = user_data['groups']  # 组别
    areas = user_data['areas']  # 地区
    mentors = user_data["mentor_list"]
    if request.method == "GET":
        category_module_dic = request.category_module_dic
        group_choices = [(group.id, group.group_title) for group in groups]  # 需求中心城市
        area_choices = [(area.id, area.area_title) for area in areas]
        mentors_choices = [(mentor.id, mentor.username) for mentor in mentors]
        form = InternCreateForm()
        form.fields['stu_group'].choices = group_choices  # 将数据内容修改后赋值个form
        form.fields['stu_area'].choices = area_choices
        form.fields['mentor'].choices = mentors_choices
        return render(request, "intern/intern_add.html",
                      {"form": form, "category_module_dic": category_module_dic})
    else:
        form = InternCreateForm(request.POST, request.FILES)
        # print(request.POST['meeting_time'])
        if form.is_valid():
            # 获取cleaned_data中的数据
            try:
                # 获取cleaned_data中的数据
                cleaned_data = form.cleaned_data

                # 关键修改：如果是ModelChoiceField，这里直接获取的就是Requirement实例
                requirement_instance = cleaned_data.pop('requirement')

                # 直接使用这个实例创建Intern
                intern = Intern.objects.create(
                    requirement=requirement_instance,** cleaned_data
                )
                return redirect("MMS:intern_list")
            except Requirement.DoesNotExist:
                form.add_error('requirement', '选择的需求不存在')
        else:
            # 表单数据无效，获取错误消息
            errors = form.errors
            return HttpResponse(f"{errors}")

@ordinary_superuser_required
def intern_list(request):
    # 当前是管理员才能访问的
    user_data = getattr(request, f'user_data', None)
    if not user_data:
        print("intern_list缓存数据未加载")
    # 输出结果
    status = Intern.statu_choices
    groups = user_data['groups']  # 组别
    areas = user_data['areas']  # 地区
    mentors = user_data["mentor_list"]  # 导师
    interns_list = user_data["interns_list"]  #查询的所有实习生列表，过滤为管理员可以看到的地区和组别的实习生

    system_choices = Intern.system_choices
    # 系统 查询，姓名，组别，地区，模块,系统
    name_query = request.GET.get('name', '')
    group_query = request.GET.get('group', '')
    area_query = request.GET.get('area', '')
    module_query = request.GET.get('module', '')
    mentor_query = request.GET.get('mentor', '')
    system_query = request.GET.get('system', '')
    statu_query = request.GET.get("status", "")

    if name_query:
        interns_list = interns_list.filter(name__icontains=name_query)
    if group_query:
        interns_list = interns_list.filter(stu_group_id=group_query)
    if area_query:
        interns_list = interns_list.filter(stu_area_id=area_query)
    if module_query:
        interns_list = interns_list.filter(station__exact=module_query)
    if mentor_query:
        interns_list = interns_list.filter(mentor_id=mentor_query)
    if system_query:
        interns_list = interns_list.filter(system=system_query)
    if statu_query:
        interns_list = interns_list.filter(status=statu_query)

    interns_list = interns_list.order_by("-create_time")
    paginator = Paginator(interns_list, 10)  # 每页显示 10 条记录
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'interns': page_obj,
        "name_query": name_query,
        "groups": groups,
        "areas": areas,
        "mentors": mentors,
        "status": status,
        "system_choices": system_choices,
        "group_query": group_query,
        "area_query": area_query,
        "module_query": module_query,
        "mentor_query": mentor_query,
        "system_query": system_query,
        "statu_query": statu_query
    }

    return render(request,
                  'intern/intern_list.html',
                  context=context)


@ordinary_superuser_required
def intern_edit(request, pk):
    user_data = getattr(request, f'user_data', None)
    groups = user_data['groups']  # 组别
    areas = user_data['areas']  # 地区
    mentors = user_data["mentor_list"]  # 导师
    page_number = request.GET.get('page', "")  # 进入编辑前，加入了page参数，用户返回编辑后指定的页面
    interns = get_object_or_404(Intern, pk=pk)
    if request.method == 'POST':
        form = InternCreateForm(request.POST, request.FILES, instance=interns)
        if form.is_valid():
            form.save()
            # 获取page参数，并重定向到page指定的位置
            url_to_page = reverse('MMS:intern_list') + f"?page={page_number}"
            return redirect(url_to_page)
    else:
        exit_time = interns.exit_time.strftime('%Y-%m-%d')
        enter_time = interns.enter_time.strftime('%Y-%m-%d')
        graduation_time = interns.graduation_time.strftime('%Y-%m-%d')
        group_choices = [(group.id, group.group_title) for group in groups]  # 需求中心城市
        area_choices = [(area.id, area.area_title) for area in areas]
        mentors_choices = [(mentor.id, mentor.username) for mentor in mentors]
        form = InternCreateForm(instance=interns)
        category_module_dic = request.category_module_dic
        form.fields['stu_group'].choices = group_choices  # 将数据内容修改后赋值个form
        form.fields['stu_area'].choices = area_choices
        form.fields['mentor'].choices = mentors_choices
        return render(request, 'intern/intern_add.html',
                      {'form': form, "exit_time": exit_time, "enter_time": enter_time,
                       "graduation_time": graduation_time, "category_module_dic": category_module_dic})
    # 表单数据无效，获取错误消息
    errors = form.errors
    return HttpResponse(f"{errors}")


@login_required
def download(request, pk):
    # 查看用户简历，一级和二级管理员可以查看，但存在问题，可能数据的索引位置会被暴露，后期考虑加密
    my_link = Intern.objects.get(pk=pk)
    file_path = my_link.link.path  # 文件地址
    return FileResponse(open(file_path, 'rb'))


@login_required
def interns_written_examination(request):
    # 笔试页面
    statu_choices = ("2", "笔试通过"), ("3", "笔试不通过"), ("4", "免笔试")
    user_data = getattr(request, f'user_data', None)
    if not user_data:
        print("用户中间件缓存 interns_written_examination 数据未加载")
    # 输出结果
    user = user_data["user"]
    groups = user_data["groups"]
    name_query = request.GET.get('name', '')
    group_query = request.GET.get('group', '')

    is_superuser_user = user_data["is_superuser"]
    if not is_superuser_user:
        # 导师页面
        interns_list = Intern.objects.filter(Q(mentor=user) & Q(status="1"))  # 查询的所有实习生列表
    else:
        # 管理员需要过滤只能看见对应的地区和组别，所有导师的需求表，以及自己名下的
        groups = user_data['groups']  # 组别
        areas = user_data['areas']  # 地区
        interns_list = Intern.objects.filter(
            Q(stu_area__in=areas) & Q(status="1") & Q(stu_group__in=groups))  # 查询的所有实习生列表

    if name_query:
        interns_list = interns_list.filter(name__icontains=name_query)
    if group_query:
        interns_list = interns_list.filter(stu_group_id=group_query)

    paginator = Paginator(interns_list, 10)  # 每页显示 10 条记录
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, "intern/interns_written_examination.html",
                  context={'interns': page_obj, "statu_choices": statu_choices, "groups": groups,
                           "name_query": name_query, "group_query": group_query})


@login_required
def interns_written_examination_edit(request, pk):
    # 笔试编辑
    if request.method == "POST":
        intern = Intern.objects.get(id=pk)
        status = request.POST.get("status")
        if status == "3":
            # 笔试不通过 ，则进入资源池
            intern.status = "3"
        else:
            # 只要提交的是笔试通过/免笔试都进入面试阶段，防止有人输入1。
            intern.status = "5"
        intern.save()
    return redirect("MMS:interns_written_examination")


@login_required
def interns_interview_examination(request):
    user_data = getattr(request, f'user_data', None)
    if not user_data:
        print("用户中间件缓存 interns_interview_examination 数据未加载")
    # 输出结果
    user = user_data["user"]
    groups = user_data["groups"]
    name_query = request.GET.get('name', '')
    group_query = request.GET.get('group', '')
    is_superuser_user = user_data["is_superuser"]
    statu_choices = (("6", "面试通过"), ("7", "面试不通过"))
    if not is_superuser_user:
        interns_list = Intern.objects.filter(Q(mentor=user) & Q(status="5"))  # 查询的所有实习生列表
    else:
        # 管理员需要过滤只能看见对应的地区和组别，所有导师的需求表，以及自己名下的
        groups = user_data['groups']  # 组别
        areas = user_data['areas']  # 地区
        interns_list = Intern.objects.filter(
            Q(stu_area__in=areas) & Q(status="5") & Q(stu_group__in=groups))  # 查询的所有实习生列表

    if name_query:
        interns_list = interns_list.filter(name__icontains=name_query)
    if group_query:
        interns_list = interns_list.filter(stu_group_id=group_query)

    paginator = Paginator(interns_list, 10)  # 每页显示 10 条记录
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, "intern/interns_interview_examination.html",
                  context={'interns': page_obj, "statu_choices": statu_choices, "groups": groups,
                           "name_query": name_query, "group_query": group_query})


@login_required
def interns_interview_examination_edit(request, pk):
    # 面试编辑
    if request.method == "POST":
        intern = Intern.objects.get(id=pk)
        status = request.POST.get("status")
        if status == "7":
            # 面试不通过 ，则进入资源池，
            intern.status = "7"
        else:
            # 只要提交的是面试通过都进入待入职阶段。
            intern.status = "8"
        intern.save()  # 保存
    return redirect("MMS:interns_interview_examination")


@login_required
def interns_pending_employment(request):
    user_data = getattr(request, f'user_data', None)
    if not user_data:
        print("用户中间件缓存 interns_pending_employment 数据未加载")
    # 输出结果
    user = user_data["user"]
    groups = user_data["groups"]
    name_query = request.GET.get('name', '')
    group_query = request.GET.get('group', '')
    is_superuser_user = user_data["is_superuser"]
    statu_choices = (("9", "放弃入职"), ("10", "在职"))
    if not is_superuser_user:
        interns_list = Intern.objects.filter(Q(mentor=user) & Q(status="8"))  # 查询的所有实习生列表
    else:
        # 管理员需要过滤只能看见对应的地区和组别，所有导师的需求表，以及自己名下的
        groups = user_data['groups']  # 组别
        areas = user_data['areas']  # 地区
        interns_list = Intern.objects.filter(
            Q(stu_area__in=areas) & Q(status="8") & Q(stu_group__in=groups))  # 查询的所有实习生列表

    if name_query:
        interns_list = interns_list.filter(name__icontains=name_query)
    if group_query:
        interns_list = interns_list.filter(stu_group_id=group_query)

    interns_list = interns_list.order_by("enter_time")
    paginator = Paginator(interns_list, 10)  # 每页显示 10 条记录
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, "intern/interns_pending_employment.html",
                  context={'interns': page_obj, "statu_choices": statu_choices, "groups": groups,
                           "name_query": name_query, "group_query": group_query})


@login_required
def interns_pending_employment_edit(request, pk):
    # 面试编辑
    if request.method == "POST":
        intern = Intern.objects.get(id=pk)
        status = request.POST.get("status")
        if status == "9":
            # 面试不通过 ，则进入资源池，即字段认为离职状态
            intern.status = "9"
        else:
            # 只要提交的是面试通过都进在职。
            intern.status = "10"
        intern.save()  # 保存
    return redirect("MMS:interns_pending_employment")


@login_required
def interns_on_job(request):
    user_data = getattr(request, f'user_data', None)
    if not user_data:
        print("用户中间件缓存 interns_on_job 数据未加载")
    # 输出结果
    user = user_data["user"]
    groups = user_data["groups"]
    name_query = request.GET.get('name', '')
    group_query = request.GET.get('group', '')
    is_superuser_user = user_data["is_superuser"]
    statu_choices = (("10", "在职"), ("11", "离职"))
    if not is_superuser_user:
        interns_list = Intern.objects.filter(Q(mentor=user) & Q(status="10"))  # 查询的所有实习生列表
    else:
        # 管理员需要过滤只能看见对应的地区和组别，所有导师的需求表，以及自己名下的
        groups = user_data['groups']  # 组别
        areas = user_data['areas']  # 地区
        interns_list = Intern.objects.filter(
            Q(stu_area__in=areas) & Q(status="10") & Q(stu_group__in=groups))  # 查询的所有实习生列表
    if name_query:
        interns_list = interns_list.filter(name__icontains=name_query)
    if group_query:
        interns_list = interns_list.filter(stu_group_id=group_query)
    on_job_count = len(interns_list)

    interns_list = interns_list.order_by('exit_time')
    paginator = Paginator(interns_list, 10)  # 每页显示 10 条记录
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, "intern/interns_on_job_employment.html",
                  context={'interns': page_obj, "statu_choices": statu_choices, "groups": groups,
                           "name_query": name_query, "group_query": group_query,"on_job_count":on_job_count})


@login_required
def interns_on_job_edit(request, pk):
    user_data = getattr(request, f'user_data', None)
    if not user_data:
        print("用户中间件缓存 interns_on_job 数据未加载")
    # 面试编辑
    is_superuser_user = user_data["is_superuser"]
    page_number = request.GET.get('page', "")
    interns = get_object_or_404(Intern, pk=pk)
    if not is_superuser_user:
        # 判断是否是管理员工,防止通过索引直接访问数据库对应的信息，判断该实习生导师是否和登录用户一致，管理员除外
        user = user_data["user"]
        if user.id != interns.mentor.id:
            return redirect('MMS:interns_on_job')
    if request.method == 'POST':
        form = InternCreateForm(request.POST, request.FILES, instance=interns)
        if form.is_valid():
            form.save()
            # 获取page参数，并重定向到page指定的位置return redirect("MMS:interns_on_job")
            url_to_page = reverse('MMS:interns_on_job') + f"?page={page_number}"
            return redirect(url_to_page)
    else:
        exit_time = interns.exit_time.strftime('%Y-%m-%d')
        enter_time = interns.enter_time.strftime('%Y-%m-%d')
        graduation_time = interns.graduation_time.strftime('%Y-%m-%d')
        form = InternCreateForm(instance=interns)
        return render(request, 'intern/interns_on_job_employment_edit.html',
                      {'form': form, "exit_time": exit_time, "enter_time": enter_time,
                       "graduation_time": graduation_time})
    return render(request, 'intern/interns_on_job_employment_edit.html', {'form': form})


@ordinary_superuser_required
@cache_page(60)
def interns_resource_pool(request):
    # 资源池 存放已经离职的学生信息
    ## ("1", "待笔试"), ("2", "笔试通过"), ("3", "笔试不通过"), ("4", "免笔试"), ("5", "待面试"),
    # ("6", "面试通过"), ("7", "面试不通过"), ("8", "待入职"), ("9", "放弃入职"), ("10", "在职"), ("11", "离职"))
    interns_list = Intern.objects.filter(status__in=["3", "7", "9", "11"])  # 查询的所有实习生列表
    user_data = getattr(request, f'user_data', None)
    if not user_data:
        print("用户中间件缓存 interns_resource_pool 数据未加载")
    # 输出结果
    groups = user_data["groups"]
    name_query = request.GET.get('name', '')
    group_query = request.GET.get('group', '')
    status_query = request.GET.get('status', '')
    if name_query:
        interns_list = interns_list.filter(name__icontains=name_query)
    if group_query:
        interns_list = interns_list.filter(stu_group_id=group_query)
    if status_query:
        interns_list = interns_list.filter(status=status_query)

    status = (("3", "笔试不通过"), ("7", "面试不通过"), ("9", "放弃入职"), ("11", "离职"))
    paginator = Paginator(interns_list, 10)  # 每页显示 10 条记录
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    context = {
        "interns": page_obj,
        "groups": groups,
        "status": status,
        "group_query": group_query,
        "status_query": status_query,
        "name_query": name_query
    }

    return render(request, "intern/interns_resource_pool.html", context=context)


@superuser_required
def upload_interns(request):
    # 后期需要异步函数处理，读取excel
    file = request.FILES.get('file_intern')  # 前端input标签的name属性值为file_intern
    # df = pd.read_excel(file)
    # 将写入文件磁盘
    # 直接使用settings.BASE_DIR
    project_root = os.path.join(settings.MEDIA_ROOT, "upload_excel")
    os.makedirs(project_root, exist_ok=True)
    # result_path = os.path.join(project_root, "upload_excel")
    folder_path, formatted_file_time = create_date_folder_files(project_root)

    with open(os.path.join(folder_path, formatted_file_time + f"-{request.user.username}-upload.xlsx"), 'wb') as f:
        # read()方法得到文本对象，一次性写入
        f.write(file.read())
    return redirect("MMS:intern_list")


@superuser_required
def download_template(request):
    file_name = r"upload_template.xlsx"  # 模版存放地址
    file_path = os.path.join(os.path.join(settings.MEDIA_ROOT, "download_template"), file_name)
    if os.path.exists(file_path):
        response = FileResponse(open(file_path, 'rb'), content_type="application/octet-stream")
        response['Content-Disposition'] = 'attachment; filename="{}"'.format(file_name)
        return response
    else:
        return HttpResponse("File not found", status=404)


@ordinary_superuser_required
def download_intern_data(request):
    url = request.META.get('HTTP_REFERER')
    # 使用urlparse解析URL
    parsed_url = urlparse(url)
    # 使用parse_qs解析查询参数
    query_params = parse_qs(parsed_url.query)
    #打印出所有查询参数 #group: ['1'] #area: ['1']
    user_data = getattr(request, f'user_data', None)
    interns = user_data["interns_list"]  #查询的所有实习生列表，过滤为管理员可以看到的地区和组别的实习生
    #读取url参数进行查询过滤
    for key,value in query_params.items():
        if key == "group":
            interns = interns.filter(stu_group_id=value[0])
        elif key == "area":
            interns = interns.filter(stu_area_id=value[0])
    id_list = []
    source_list,stu_group_list ,station_list,mentor_list = [],[],[],[]
    name_list,system_list,stu_area_list,school_list = [],[],[],[]
    major_list,edu_bg_list,graduation_time_list,stu_home_list = [],[],[],[]
    phone_number_list,email_list,enter_time_list,exit_time_list = [],[],[],[]
    attendance_days_list,number_list,is_accommodation_list,status_list = [],[],[],[]
    for ind,intern in enumerate(interns):
        id_list.append(ind+1)
        source_list.append(intern.get_source_display())
        stu_group_list.append(intern.stu_group)
        station_list.append(intern.station)
        mentor_list.append(intern.mentor.username)
        name_list.append(intern.name)
        system_list.append(intern.get_system_display())
        stu_area_list.append(intern.stu_area)
        school_list.append(intern.school)
        major_list.append(intern.major)
        edu_bg_list.append(intern.get_edu_bg_display())
        graduation_time_list.append(intern.graduation_time.strftime('%Y-%m-%d'))
        stu_home_list.append(intern.stu_home)
        phone_number_list.append(intern.phone_number)
        email_list.append(intern.email)
        enter_time_list.append(intern.enter_time.strftime('%Y-%m-%d'))
        exit_time_list.append(intern.exit_time.strftime('%Y-%m-%d'))
        attendance_days_list.append(intern.attendance_days)
        number_list.append(intern.number)
        is_accommodation_list.append(intern.get_is_accommodation_display())
        status_list.append(intern.get_status_display())
    df = pd.DataFrame(
        data = {
            "序号":id_list,
            "来源":source_list, 
            "组别":stu_group_list,
            "模块":station_list,
            "导师":mentor_list,
            "学生姓名":name_list,
            "系统":system_list,
            "办公地区":stu_area_list,
            "学校":school_list,
            "专业":major_list,
            "学历":edu_bg_list,
            "毕业时间":graduation_time_list, 
            "户籍地":stu_home_list, 
            "手机号":phone_number_list, 
            "邮箱":email_list, 
            "入职时间":enter_time_list, 
            "离职时间":exit_time_list, 
            "一周出勤天数":attendance_days_list, 
            "工号":number_list, 
            "是否住宿":is_accommodation_list, 
            "状态":status_list, 
        }
    )  

    #遍历列表
    #excel_name = f"实习生需求明细-{is_date_today()}"
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename=Intern_Information-{is_date_today()}.xlsx'
    with pd.ExcelWriter(response, engine='openpyxl') as writer:
        df.to_excel(writer,index=False)
    return response
            

def download_intern_data_on_job(request):
    

    user_data = getattr(request, f'user_data', None)
    if not user_data:
        print("用户中间件缓存 interns_on_job 数据未加载")
    # 输出结果
    user = user_data["user"]
    groups = user_data["groups"]
    is_superuser_user = user_data["is_superuser"]
    if not is_superuser_user:
        interns_lists = Intern.objects.filter(Q(mentor=user) & Q(status="10"))  # 查询的所有实习生列表
    else:
        # 管理员需要过滤只能看见对应的地区和组别，所有导师的需求表，以及自己名下的
        groups = user_data['groups']  # 组别
        areas = user_data['areas']  # 地区
        interns_lists = Intern.objects.filter(
            Q(stu_area__in=areas) & Q(status="10") & Q(stu_group__in=groups))  # 查询的所有实习生列表
    url = request.META.get('HTTP_REFERER')
    # 使用urlparse解析URL
    parsed_url = urlparse(url)
    # 使用parse_qs解析查询参数
    query_params = parse_qs(parsed_url.query)
    #读取url参数进行查询过滤
    for key,value in query_params.items():
        if key == "group":
            interns_lists = interns_lists.filter(stu_group_id=value[0])
    
    id_list = []
    source_list,stu_group_list ,station_list,mentor_list = [],[],[],[]
    name_list,system_list,stu_area_list,school_list = [],[],[],[]
    major_list,edu_bg_list,graduation_time_list,stu_home_list = [],[],[],[]
    phone_number_list,email_list,enter_time_list,exit_time_list = [],[],[],[]
    attendance_days_list,number_list,is_accommodation_list,status_list = [],[],[],[]
    for ind,intern in enumerate(interns_lists):
        id_list.append(ind+1)
        source_list.append(intern.get_source_display())
        stu_group_list.append(intern.stu_group)
        station_list.append(intern.station)
        mentor_list.append(intern.mentor.username)
        name_list.append(intern.name)
        system_list.append(intern.get_system_display())
        stu_area_list.append(intern.stu_area)
        school_list.append(intern.school)
        major_list.append(intern.major)
        edu_bg_list.append(intern.get_edu_bg_display())
        graduation_time_list.append(intern.graduation_time.strftime('%Y-%m-%d'))
        stu_home_list.append(intern.stu_home)
        phone_number_list.append(intern.phone_number)
        email_list.append(intern.email)
        enter_time_list.append(intern.enter_time.strftime('%Y-%m-%d'))
        exit_time_list.append(intern.exit_time.strftime('%Y-%m-%d'))
        attendance_days_list.append(intern.attendance_days)
        number_list.append(intern.number)
        is_accommodation_list.append(intern.get_is_accommodation_display())
        status_list.append(intern.get_status_display())
    df = pd.DataFrame(
        data = {
            "序号":id_list,
            "来源":source_list, 
            "组别":stu_group_list,
            "模块":station_list,
            "导师":mentor_list,
            "学生姓名":name_list,
            "系统":system_list,
            "办公地区":stu_area_list,
            "学校":school_list,
            "专业":major_list,
            "学历":edu_bg_list,
            "毕业时间":graduation_time_list, 
            "户籍地":stu_home_list, 
            "手机号":phone_number_list, 
            "邮箱":email_list, 
            "入职时间":enter_time_list, 
            "离职时间":exit_time_list, 
            "一周出勤天数":attendance_days_list, 
            "工号":number_list, 
            "是否住宿":is_accommodation_list, 
            "状态":status_list, 
        }
    ) 

    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename=Intern_zaizhi_Information-{is_date_today()}.xlsx'
    with pd.ExcelWriter(response, engine='openpyxl') as writer:
        df.to_excel(writer,index=False)
    return response