from datetime import datetime
from django.core.paginator import Paginator
from django.shortcuts import render, redirect, reverse, get_object_or_404
from .forms import RequireCreateForm, MonthDemandCreateForm
from .models import Intern, Requirement, MonthDemand,User
from .decorators import ordinary_superuser_required
from django.http import HttpResponse,JsonResponse
from .LibCode.date_exist import months_ahead,is_date_today,is_within_days
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings
from urllib.parse import urlparse, parse_qs
import pandas as pd
from django.core.mail import send_mail
from django.conf import settings
import threading
from django.db.models import Count, Q, F
from datetime import datetime, timedelta

@login_required
def requirement_add(request):
    if request.method == "GET":
        # 获取当前登录用户并赋予查看的组 和地区
        category_module_dic = request.category_module_dic  # 把种类和模块组合

        user_data = getattr(request, f'user_data', None)
        if not user_data:
            print("requirement_add 缓存数据未加载")
        # 输出结果
        user = user_data["user"]
        groups = user_data['groups']  # 组别
        areas = user_data['areas']  # 地区
        is_superuser_user = user_data["is_superuser"]
        group_choices = [(group.id, group.group_title) for group in groups]
        area_choices = ((area.id, area.area_title) for area in areas)
        mentor_choices = [(user.id, user.username)]
        initial_data = {
            'demand_subcategory': '数据标注',
            "isRefresh": "1"
        }
        require_form = RequireCreateForm(initial=initial_data)
        require_form.fields['group'].choices = group_choices  # 将数据内容修改后赋值个form
        require_form.fields['area'].choices = area_choices
        require_form.fields['mentor'].choices = mentor_choices
        if not is_superuser_user:
            require_form.fields['isRefresh'].choices = [("1", "待生效")]  # 不是管理员只能待生效
        month_demand_form = MonthDemandCreateForm()
        return render(request, "requirement/require_add.html",
                      {"require_form": require_form, "month_demand_form": month_demand_form,
                       "category_module_dic": category_module_dic})
    else:
        require_form = RequireCreateForm(request.POST)
        month_demand_form = MonthDemandCreateForm(request.POST)
        if require_form.is_valid() and month_demand_form.is_valid():
            requirement = require_form.save()
            month_demand = month_demand_form.save(commit=False)
            month_demand.requirement = requirement
            month_demand.save()

            (current_year, current_month), (next_year, next_month), (next_next_year, next_next_month) = months_ahead()
            # 格式化显示当前月和次月
            current_month_str = f"year_{current_year}_{current_month}"
            next_month_str = f"year_{next_year}_{next_month}"
            next_next_month_str = f"year_{next_next_year}_{next_next_month}"
            current_month_demand = getattr(requirement.monthdemand, current_month_str)  # 获取当前的月份的数据库值
            next_month_demand = getattr(requirement.monthdemand, next_month_str)  # 获取次前的月份的数据库值
            next_next_month_demand = getattr(requirement.monthdemand, next_next_month_str)  # 获取次次月前的月份的数据库值   
            # 发送邮件给责任人
            area_title = requirement.area.area_title
            user = User.object.filter(id=requirement.mentor.id).first()
            print(user.email_notice)
            print(user.email_notice.split("@")[0])  #通知人 
            subject = f'实习生管理系统新需求提醒：'
            message = f'{user.email_notice.split("@")[0]}，您好：\n\n{requirement.mentor.username}在实习生管理平台新提交了实习生招聘需求：地区：{area_title}，{requirement.station}模块，{current_year}年{current_month}月需求人数：{current_month_demand}人，{next_year}年{next_month}月需求人数：{next_month_demand}人，{next_next_year}年{next_next_month}月需求人数：{next_next_month_demand}人，请您查阅审核，一天后管理员将自动通过。\n\n'
            #print(message)    
            recipient_list = [user.email_notice,"kxduan2@iflytek.com"]
            print(recipient_list)
            # 异步发送邮件
            # threading.Thread(
            # target=send_mail,
            # kwargs={
            # 'subject': subject,
            # 'message': message,
            # 'from_email': settings.DEFAULT_FROM_EMAIL,
            # 'recipient_list': list(set(recipient_list)),
            # 'fail_silently': False,
            #     }
            # ).start()

    
            return redirect("MMS:requirement_list")
        else:
            print(require_form.errors)
            print(month_demand_form.errors)
            return HttpResponse("failed")


@login_required
def requirement_list(request):
    # 查询当前用户并返回当前用户的所有需求表，在查询需求表的组别，当前导师下面组别的所有实习生
    system_choices = Requirement.system_choices
    user_data = getattr(request, f'user_data', None)
    if not user_data:
        print("用户中间件缓存数据未加载")
    # 输出结果
    groups = user_data['groups']  # 组别
    areas = user_data['areas']  # 地区
    is_superuser_user = user_data["is_superuser"]
    requirement_list = user_data["requirement_list"]
    context = {}
    if is_superuser_user:
        # 取取来所有标签的值，并去重复，保留一个最小id，用于反向查询
        demand_tags = user_data["demand_tags"]
        # print(demand_tags)
        refresh_choices = (("1", "待生效"), ("2", "进行中"), ("3", "已结束"))
        name_query = request.GET.get('name', '')
        group_query = request.GET.get('group', '')
        area_query = request.GET.get('area', '')
        module_query = request.GET.get('module', '')
        system_query = request.GET.get('system', '')
        subcategory_query = request.GET.get('subcategory', '')
        refresh_query = request.GET.get('refresh', '')
        update_time_query = request.GET.get("update_time")
        if update_time_query == None:
            update_time_query = ""
        if name_query:
            requirement_list = requirement_list.filter(mentor__username__icontains=name_query)
        if group_query:
            requirement_list = requirement_list.filter(group_id=group_query)
        if area_query:
            requirement_list = requirement_list.filter(area_id=area_query)
        if module_query:
            requirement_list = requirement_list.filter(station__exact=module_query)
        if system_query:
            requirement_list = requirement_list.filter(system=system_query)
        if subcategory_query:
            # 通过id反向查询，对应的所有分类的require的list
            demand_tag_r = Requirement.objects.get(id=int(subcategory_query))
            requirement_list = requirement_list.filter(demand_tag=demand_tag_r.demand_tag)
        if refresh_query:
            requirement_list = requirement_list.filter(isRefresh=refresh_query)
        if update_time_query:
            # 查询更新时间，是否是属于当前的时间，并且统一数据库类型，进行查询
            update_time_query = datetime.strptime(update_time_query, '%Y-%m-%d').date()
            requirement_list = requirement_list.filter(update_time__date=update_time_query)
            update_time_query = str(update_time_query).replace("年", "/").replace("月", "/").replace("日", "/")

        context1 = {
            "demand_tags": demand_tags,
            "groups": groups,
            "areas": areas,
            "system_choices": system_choices,
            "name_query": name_query,
            "group_query": group_query,
            "area_query": area_query,
            "module_query": module_query,
            "system_query": system_query,
            "subcategory_query": subcategory_query,
            "refresh_query": refresh_query,
            "update_time_query": update_time_query,
            "refresh_choices": refresh_choices
        }
        context.update(context1)

    (current_year, current_month), (next_year, next_month), (next_next_year, next_next_month) = months_ahead()
    sum_gap_total = 0  # 当月总缺口的人数
    sum_current_month_demand = 0  # 当月总需求的人数
    sum_gap_next_month_total = 0  # 次月总缺口的人数
    sum_next_month_demand = 0  # 次月总需求的人数
    sum_gap_next_next_month_total = 0  # 次次月总缺口的人数
    sum_next_next_month_demand = 0  # 次次月总需求的人数

    # 格式化显示当前月和次月
    current_month_str = f"year_{current_year}_{current_month}"
    next_month_str = f"year_{next_year}_{next_month}"
    next_next_month_str = f"year_{next_next_year}_{next_next_month}"

    # requirement_list = requirement_list.order_by("-update_time")
    # for requirement in requirement_list:
        # 实习生和需求表比较的应该是 同一个导师，地区，组别，模块
        # 基础查询：筛选当前需求的实习生，
        #base_query = Intern.objects.filter(requirement_id=requirement.id)
        # on_job_total = 0  # 在职
        # on_hired_total = 0  # 待入职
        # resigned_total = 0  # 当月离职
        # next_resigned_total = 0  # 次月离职
        # next_next_resigned_total = 0  # 次次月离职
        
        # for intern in interns:
        #     if intern.status == "10":
        #         on_job_total += 1
        #         if is_within_days(str(intern.exit_time),30):  #判断实习生是否是下月离职
        #             resigned_total += 1
        #         if is_within_days(str(intern.exit_time),60):  #判断实习生是否是下下月离职
        #             next_resigned_total += 1
        #         if is_within_days(str(intern.exit_time),90):  #判断实习生是否是下下下月离职
        #             next_next_resigned_total += 1
        #     if intern.status == "8":
        #         on_hired_total += 1

        # print("old",on_job_total,on_hired_total,resigned_total,next_resigned_total,next_next_resigned_total)


        # today = datetime.now().date()
        # thirty_days_later = today + timedelta(days=30)
        # sixty_days_later = today + timedelta(days=60)
        # ninety_days_later = today + timedelta(days=90)


        # # 1. 统计在职和待入职总数
        # on_job_total = base_query.filter(status="10").count()
        # on_hired_total = base_query.filter(status="8").count()

        # # 2. 统计在职实习生的离职时间分布（基于在职查询结果，避免重复过滤 status）
        # on_job_interns = base_query.filter(status="10")
        # resigned_total = on_job_interns.filter(exit_time__gte=today, exit_time__lte=thirty_days_later).count()
        # next_resigned_total = on_job_interns.filter(exit_time__gt=thirty_days_later, exit_time__lte=sixty_days_later).count()
        # next_next_resigned_total = on_job_interns.filter(exit_time__gt=sixty_days_later, exit_time__lte=ninety_days_later).count()

        
        # #print("new",on_job_total,on_hired_total,resigned_total,next_resigned_total,next_next_resigned_total)
                
        # current_month_demand = getattr(requirement.monthdemand, current_month_str)  # 获取当前的月份的数据库值
        # next_month_demand = getattr(requirement.monthdemand, next_month_str)  # 获取次前的月份的数据库值
        # next_next_month_demand = getattr(requirement.monthdemand, next_next_month_str)  # 获取次次月前的月份的数据库值

        # gap_total = current_month_demand - on_job_total - on_hired_total + resigned_total  # 缺口
        # gap_next_month_total = next_month_demand - on_job_total - on_hired_total + next_resigned_total  # 缺口
        # gap_next_next_month_total = next_next_month_demand - on_job_total - on_hired_total + next_next_resigned_total  # 缺口

        # # 将显示的字段赋值给对应的对象，显示在列表页面
        # requirement.on_job_total = on_job_total
        # requirement.on_hired_total = on_hired_total
        # requirement.resigned_total = resigned_total
        # requirement.gap_total = gap_total
        # requirement.gap_next_month_total = gap_next_month_total
        # requirement.current_month_demand = current_month_demand
        # requirement.next_month_demand = next_month_demand
        # requirement.next_next_month_demand = next_next_month_demand
        # if requirement.isRefresh == "2":  # 只有进行中计算当前的人数的显示
        #     sum_gap_total += gap_total
        #     sum_gap_next_month_total += gap_next_month_total
        #     sum_gap_next_next_month_total += gap_next_next_month_total
        #     sum_current_month_demand += current_month_demand
        #     sum_next_month_demand += next_month_demand
        #     sum_next_next_month_demand += next_next_month_demand


    """
    ("10", "在职")
    ("8", "待入职")
    """
    # -------------------------- 优化1：预加载 monthdemand 外键（解决 N+1 查询） --------------------------
    # 原代码中循环访问 requirement.monthdemand 会触发额外查询，提前用 select_related 预加载
    requirement_list = requirement_list.select_related("monthdemand").order_by("-update_time")

    # -------------------------- 优化2：批量统计所有 requirement 的实习生指标（仅 1 次数据库查询） --------------------------
    # 1. 计算时间阈值（只算1次，避免循环中重复计算）
    today = datetime.now().date()
    thirty_days_later = today + timedelta(days=30)
    sixty_days_later = today + timedelta(days=60)
    ninety_days_later = today + timedelta(days=90)

    # 2. 提取所有 requirement 的 id（用于批量过滤 Intern）
    requirement_ids = [req.id for req in requirement_list]

    # 3. 批量统计：按 requirement_id 分组，一次性计算所有指标
    intern_stats = Intern.objects.filter(
        requirement_id__in=requirement_ids  # 只统计当前 requirement_list 相关的实习生
    ).values(
        "requirement_id"  # 按 requirement_id 分组，对应每个需求
    ).annotate(
        # 在职总数：status="10"
        on_job_total=Count("id", filter=Q(status="10")),
        # 待入职总数：status="8"
        on_hired_total=Count("id", filter=Q(status="8")),
        # 当月离职：在职 + exit_time 在 [今天, 30天后]
        resigned_total=Count("id", filter=Q(
            status="10",
            exit_time__gte=today,
            exit_time__lte=thirty_days_later
        )),
        # 次月离职：在职 + exit_time 在 (30天后, 60天后]
        next_resigned_total=Count("id", filter=Q(
            status="10",
            exit_time__gt=thirty_days_later,
            exit_time__lte=sixty_days_later
        )),
        # 次次月离职：在职 + exit_time 在 (60天后, 90天后]
        next_next_resigned_total=Count("id", filter=Q(
            status="10",
            exit_time__gt=sixty_days_later,
            exit_time__lte=ninety_days_later
        ))
    ).order_by(
        "requirement_id"
    )

    # 4. 转为字典：key=requirement_id，value=统计结果（方便后续快速查找）
    stats_dict = {
        item["requirement_id"]: item 
        for item in intern_stats
    }

    # -------------------------- 优化3：循环赋值（无额外数据库查询） --------------------------
    # 初始化汇总变量
    sum_gap_total = 0
    sum_gap_next_month_total = 0
    sum_gap_next_next_month_total = 0
    sum_current_month_demand = 0
    sum_next_month_demand = 0
    sum_next_next_month_demand = 0

    for requirement in requirement_list:
        # 从统计字典中取当前 requirement 的指标（无数据库查询）
        # 若该 requirement 无对应实习生，默认值为 0
        req_stats = stats_dict.get(requirement.id, {
            "on_job_total": 0,
            "on_hired_total": 0,
            "resigned_total": 0,
            "next_resigned_total": 0,
            "next_next_resigned_total": 0
        })
        
        # 提取统计指标（直接从字典取，无查询）
        on_job_total = req_stats["on_job_total"]
        on_hired_total = req_stats["on_hired_total"]
        resigned_total = req_stats["resigned_total"]
        next_resigned_total = req_stats["next_resigned_total"]
        next_next_resigned_total = req_stats["next_next_resigned_total"]
        
         # 检查当前 requirement 是否有对应的 MonthDemand
        has_demand = MonthDemand.objects.filter(requirement=requirement).exists()
        if not has_demand:
            continue
        # 获取 monthdemand 数据（已预加载，无额外查询）
        #print(requirement.id)
        current_month_demand = getattr(requirement.monthdemand, current_month_str)
        next_month_demand = getattr(requirement.monthdemand, next_month_str)
        next_next_month_demand = getattr(requirement.monthdemand, next_next_month_str)

        # 计算缺口（逻辑不变）
        gap_total = current_month_demand - on_job_total - on_hired_total + resigned_total
        gap_next_month_total = next_month_demand - on_job_total - on_hired_total + next_resigned_total
        gap_next_next_month_total = next_next_month_demand - on_job_total - on_hired_total + next_next_resigned_total

        # 赋值给 requirement 对象（逻辑不变）
        requirement.on_job_total = on_job_total
        requirement.on_hired_total = on_hired_total
        requirement.resigned_total = resigned_total
        requirement.gap_total = gap_total
        requirement.gap_next_month_total = gap_next_month_total
        requirement.current_month_demand = current_month_demand
        requirement.next_month_demand = next_month_demand
        requirement.next_next_month_demand = next_next_month_demand

        # 汇总计算（逻辑不变）
        if requirement.isRefresh == "2":
            sum_gap_total += gap_total
            sum_gap_next_month_total += gap_next_month_total
            sum_gap_next_next_month_total += gap_next_next_month_total
            sum_current_month_demand += current_month_demand
            sum_next_month_demand += next_month_demand
            sum_next_next_month_demand += next_next_month_demand
    paginator = Paginator(requirement_list, 10)  # 每页显示 10 条记录
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context2 = {
        "requirement_list": page_obj,
        "current_month_year": f"{current_year}-{current_month}",
        "next_month_year": f"{next_year}-{next_month}",
        "next_next_month_year": f"{next_next_year}-{next_next_month}",
        "sum_gap_total": sum_gap_total,  # 当月总缺口
        "sum_gap_next_month_total":sum_gap_next_month_total, #次月总缺口
        "sum_gap_next_next_month_total":sum_gap_next_next_month_total, #次次月总缺口
        "sum_current_month_demand": sum_current_month_demand,  # 当月总需求
        "sum_next_month_demand":sum_next_month_demand, # 次月总需求
        "sum_next_next_month_demand":sum_next_next_month_demand, # 次次月总需求
    }
    context.update(context2)
    return render(request, "requirement/require_list.html",
                  context=context)


# def requirement_demand(request):
#     return JsonResponse()

@login_required
def requirement_edit(request, pk):
    page_number = request.GET.get('page', "")  # 进入编辑前，加入了page参数，用户返回编辑后指定的页面

    requirement = get_object_or_404(Requirement, pk=pk)
    user_data = getattr(request, f'user_data', None)
    if not user_data:
        print("requirement_add 缓存数据未加载")
    # 输出结果
    user = user_data["user"]
    groups = user_data['groups']  # 组别
    areas = user_data['areas']  # 地区
    is_superuser_user = user_data["is_superuser"]

    if not is_superuser_user:
        user_id = user.id
        if user_id != requirement.mentor.id:
            return redirect('MMS:requirement_list')
    has_demand = MonthDemand.objects.filter(requirement=requirement).exists()
    if has_demand:
        month_demand = requirement.monthdemand

    if request.method == 'GET':
        # 获取当前登录用户并赋予查看的组和地区
        category_module_dic = request.category_module_dic  # 把种类和模块组合
        group_choices = [(group.id, group.group_title) for group in groups]  # 需求中心城市
        area_choices = [(area.id, area.area_title) for area in areas]
        mentor_choices = [(requirement.mentor.id, requirement.mentor.username)]
        start_time = requirement.start_time.strftime('%Y-%m-%d')
        end_time = requirement.end_time.strftime('%Y-%m-%d')
        require_form = RequireCreateForm(instance=requirement)
        require_form.fields['group'].choices = group_choices  # 将数据内容修改后赋值个form
        require_form.fields['area'].choices = area_choices
        require_form.fields['mentor'].choices = mentor_choices
        month_demand_form = MonthDemandCreateForm(instance=month_demand)

        if not is_superuser_user:
            require_form.fields['isRefresh'].choices = [(requirement.isRefresh, requirement.get_isRefresh_display())]
        # print(require_form.fields['isRefresh'].disable)
        return render(request, "requirement/require_add.html",
                      {"require_form": require_form, "month_demand_form": month_demand_form, "start_time": start_time,
                       "end_time": end_time, "category_module_dic": category_module_dic})
    else:
        require_form = RequireCreateForm(request.POST, instance=requirement)
        month_demand_form = MonthDemandCreateForm(request.POST, instance=month_demand)

        if require_form.is_valid() and month_demand_form.is_valid():
            requirement = require_form.save()
            month_demand = month_demand_form.save(commit=False)
            month_demand.requirement = requirement
            month_demand.save()
            # 获取page参数，并重定向到page指定的位置
            url_to_page = reverse('MMS:requirement_list') + f"?page={page_number}"
            return redirect(url_to_page)
        else:
            print(require_form.errors)
            print(month_demand_form.errors)
            return HttpResponse(f"failed message：{require_form.errors},{month_demand_form.errors}")


@ordinary_superuser_required
def requirement_delete(request, pk):
    requirement = get_object_or_404(Requirement, pk=pk)
    month_demand = MonthDemand.objects.get(requirement_id=pk)
    month_demand.delete()
    requirement.delete()
    try:
        messages.success(request, f'需求表{pk}已成功删除。')
    except Exception as e:
        messages.error(request, f'删除需求表{pk}时出错：{e}')

    return redirect('MMS:requirement_list')


@login_required
def requirement_refresh(request, pk):
    page_number = request.GET.get('page', "")  # 进入编辑前，加入了page参数，用户返回编辑后指定的页面
    # 函数用于刷新，更新数据库的最新时间，后期检验导师是否刷新
    requirement = get_object_or_404(Requirement, pk=pk)
    month_demand = requirement.monthdemand
    requirement.save()
    month_demand.save()
    # 获取page参数，并重定向到page指定的位置
    url_to_page = reverse('MMS:requirement_list') + f"?page={page_number}"
    return redirect(url_to_page)


@login_required
def requirement_all_refresh(request):
    #用于一键刷新功能
    user_data = getattr(request, f'user_data', None)
    if not user_data:
        print("requirement_all_refresh 缓存数据未加载")
    # 输出结果
    user_requirement_list = user_data["user_requirement_list"]
    for user_requirement in user_requirement_list:
        user_requirement.save()
    return redirect(reverse('MMS:requirement_list'))

@ordinary_superuser_required
def download_requirement_data(request):
    url = request.META.get('HTTP_REFERER')
    # 使用urlparse解析URL
    parsed_url = urlparse(url)
    # 使用parse_qs解析查询参数
    query_params = parse_qs(parsed_url.query)

    # 打印出所有查询参数 #group: ['1'] #area: ['1']
    user_data = getattr(request, f'user_data', None)
    requirement_list = user_data["requirement_list"]
    requirement_list = requirement_list.select_related('monthdemand', 'group', 'area', 'mentor').order_by("-update_time")
    # requirement_list = requirement_list.order_by("-update_time")
    # print(requirement_list)
    #读取url参数进行查询过滤
    for key,value in query_params.items():
        if key == "group":
            requirement_list = requirement_list.filter(group_id__in=value)
        elif key == "area":
            requirement_list = requirement_list.filter(area_id__in=value)
    id_list = []
    r_group_list,area_list,mentor_list,station_list,system_list,demand_tag_list = [],[],[],[],[],[]
    expected_major_list,major_add_list = [],[]
    isLargeModel_list,job_responsibilities_list,job_requirements_list,salary_list = [],[],[],[]
    start_time_list,end_time_list = [],[]
    data_difficulty_list ,demand_category_list ,demand_subcategory_list =  [],[],[]
    edu_bg_list,investment_direction_list,job_content_list,total_task_list=  [],[],[],[]
    per_production_list,demand_priority_list,isRefresh_list= [],[],[]
    year_2025_1_list = []
    year_2025_2_list = []
    year_2025_3_list = []
    year_2025_4_list = []
    year_2025_5_list = []
    year_2025_6_list = []
    year_2025_7_list = [] 
    year_2025_8_list = []
    year_2025_9_list = []
    year_2025_10_list = []
    year_2025_11_list = []
    year_2025_12_list = []
    id_list = []
    for ind,requirement in enumerate(requirement_list):
        id_list.append(ind+1)
        r_group_list.append(requirement.group)
        area_list.append(requirement.area)
        mentor_list.append(requirement.mentor.username)
        station_list.append(requirement.station)
        system_list.append(requirement.get_system_display())
        demand_tag_list.append(requirement.demand_tag)
        expected_major_list.append(requirement.get_expected_major_display())
        major_add_list.append(requirement.major_add)
        isLargeModel_list.append(requirement.get_isLargeModel_display())
        job_responsibilities_list.append(requirement.job_responsibilities)
        job_requirements_list.append(requirement.job_requirements)
        salary_list.append(requirement.salary)
        start_time_list.append(requirement.start_time.strftime('%Y-%m-%d'))
        end_time_list.append(requirement.end_time.strftime('%Y-%m-%d'))
        md_obj = getattr(requirement, 'monthdemand', None)
        year_2025_1_list.append(getattr(md_obj, "year_2025_1", 0) if md_obj else 0)
        year_2025_2_list.append(getattr(md_obj, "year_2025_2", 0) if md_obj else 0)
        year_2025_3_list.append(getattr(md_obj, "year_2025_3", 0) if md_obj else 0)
        year_2025_4_list.append(getattr(md_obj, "year_2025_4", 0) if md_obj else 0)
        year_2025_5_list.append(getattr(md_obj, "year_2025_5", 0) if md_obj else 0)
        year_2025_6_list.append(getattr(md_obj, "year_2025_6", 0) if md_obj else 0)
        year_2025_7_list.append(getattr(md_obj, "year_2025_7", 0) if md_obj else 0)
        year_2025_8_list.append(getattr(md_obj, "year_2025_8", 0) if md_obj else 0)
        year_2025_9_list.append(getattr(md_obj, "year_2025_9", 0) if md_obj else 0)
        year_2025_10_list.append(getattr(md_obj, "year_2025_10", 0) if md_obj else 0)
        year_2025_11_list.append(getattr(md_obj, "year_2025_11", 0) if md_obj else 0)
        year_2025_12_list.append(getattr(md_obj, "year_2025_12", 0) if md_obj else 0)
        data_difficulty_list.append(requirement.get_data_difficulty_display())
        demand_category_list.append(requirement.get_demand_category_display())
        demand_subcategory_list.append(requirement.get_demand_subcategory_display())
        edu_bg_list.append(requirement.get_edu_bg_display())
        investment_direction_list.append(requirement.get_investment_direction_display())
        job_content_list.append(requirement.job_content)
        total_task_list.append(requirement.total_task)
        per_production_list.append(requirement.per_production)
        demand_priority_list.append(requirement.get_demand_priority_display())
        isRefresh_list.append(requirement.get_isRefresh_display())

    df1 = pd.DataFrame(
        data = {
            "序号":id_list,
            "所属组别":r_group_list,
            "所属地区":area_list,
            "关联导师":mentor_list,
            "模块名称":station_list,
            "系统":system_list,
            "需求标签":demand_tag_list,
            "专业属性":expected_major_list,
            "专业属性补充":major_add_list,
            "是否大模型":isLargeModel_list,
            "岗位职则":job_responsibilities_list,
            "岗位要求":job_requirements_list,
            "薪资待遇":salary_list,
            "开始时间":start_time_list,
            "结束时间":end_time_list,
            "year_2025_1": year_2025_1_list,
            "year_2025_2": year_2025_2_list,
            "year_2025_3": year_2025_3_list, 
            "year_2025_4": year_2025_4_list,
            "year_2025_5": year_2025_5_list,
            "year_2025_6": year_2025_6_list,
            "year_2025_7": year_2025_7_list,
            "year_2025_8": year_2025_8_list,
            "year_2025_9": year_2025_9_list,
            "year_2025_10": year_2025_10_list,
            "year_2025_11": year_2025_11_list,
            "year_2025_12": year_2025_12_list,
            "数据难度":data_difficulty_list,
            "需求分类":demand_category_list,
            "需求子分类":demand_subcategory_list,
            "学历":edu_bg_list,
            "投入方向":investment_direction_list,
            "工作内容":job_content_list,
            "数据规划总量":total_task_list,
            "人均产量":per_production_list,
            "需求优先级":demand_priority_list,
            "需求表状态":isRefresh_list,
        }
    )
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename=Intern_requirement-{is_date_today()}.xlsx'
    with pd.ExcelWriter(response, engine='openpyxl') as writer:
        df1.to_excel(writer,index=False)
    return response

    #return HttpResponse("success")
    # file_name = r"upload_template.xlsx"  # 模版存放地址
    # file_path = os.path.join(os.path.join(settings.MEDIA_ROOT, "download_template"), file_name)
    # if os.path.exists(file_path):
    #     response = FileResponse(open(file_path, 'rb'), content_type="application/octet-stream")
    #     response['Content-Disposition'] = 'attachment; filename="{}"'.format(file_name)
    #     return response
    # else:
    #     return HttpResponse("File not found", status=404)

def ajax_view(request):
    if request.method == 'POST' and request.is_ajax():
        # 接收 AJAX 请求中的参数，假设参数名为 'param'
        param = request.POST.get('param')
        # 这里可以根据参数进行一些后端处理，例如从数据库获取数据等
        data = [{'id': 1, 'name': 'Item 1'}, {'id': 2, 'name': 'Item 2'}]  # 示例数据
        return JsonResponse({'data': data})
    return render(request, "intern/1.html")



