from django.http import HttpResponse,JsonResponse
from django.core.paginator import Paginator
from django.shortcuts import render,redirect,get_object_or_404
from .models import WorkRecord
from django.db.models import Q,F
from .LibCode.date_range import get_date_range
import json
from datetime import datetime
from .models import Intern
from .decorators import ordinary_superuser_required,login_required
from urllib.parse import urlparse, parse_qs
import pandas as pd

@login_required
def attendance_list(request):
    # 如果year和month没有提供，则使用当前年份和月份
    user_data = getattr(request, f'user_data', None)
    status = (("10", "在职"), ("11", "离职"))
    groups = user_data['groups']  # 组别
    areas = user_data['areas']  # 地区
    mentors = user_data["mentor_list"]  # 导师
    user = user_data["user"]
    if not user_data:
        print("intern_list缓存数据未加载")
    # 输出结果
    interns_list = user_data["interns_list"]  #查询的所有实习生列表，过滤为管理员可以看到的地区和组别的实习生
    interns_list = interns_list.filter((Q(status="10")| Q(status="11")) )   # 查询的所有实习生列表 离职和在职
    year = datetime.now().year
    month = datetime.now().month 

    # 系统 查询，姓名，组别，地区，模块,系统
    name_query = request.GET.get('name', '')
    group_query = request.GET.get('group', '')
    area_query = request.GET.get('area', '')
    module_query = request.GET.get('module', '')
    mentor_query = request.GET.get('mentor', '')
    statu_query = request.GET.get("status", "")
    attendence_time_query = request.GET.get("attendence_time", "")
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
    if statu_query:
        interns_list = interns_list.filter(status=statu_query)

    if attendence_time_query:
        attendence_time_query = str(attendence_time_query)
        year,month = int(attendence_time_query.split("-")[0]),int(attendence_time_query.split("-")[-1])
        WorkRecord_list = WorkRecord.objects.filter(year=year,month=month).all() #获取当前月份的记录
        print(len(WorkRecord_list))
        #根据当前月份记录过滤，保证添加了实习生考勤的实习生，才会在维护的页面上显示
        exist_intern_ids = WorkRecord_list.filter(intern__in = interns_list).values_list("intern_id").distinct()
        interns_list = interns_list.filter(id__in=exist_intern_ids)
        num_days = get_date_range(year, month)

    if not attendence_time_query:
        WorkRecord_list = WorkRecord.objects.filter(year=year,month=month).all() #获取当前月份的记录
        #根据当前月份记录过滤，保证添加了实习生考勤的实习生，才会在维护的页面上显示
        exist_intern_ids = WorkRecord_list.filter(intern__in = interns_list).values_list("intern_id").distinct() 
        interns_list = interns_list.filter(id__in=exist_intern_ids)
        num_days = get_date_range(year, month)
    interns_list = interns_list.order_by("-create_time")

    #显示分页数据
    paginator = Paginator(interns_list, 15)  # 每页显示 15 条记录
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)


    return render(request, "attendance/attendance_list.html",context={
        'interns': page_obj,
        "name_query": name_query,
        "groups": groups,
        "areas": areas,
        "mentors": mentors,
        "status": status,
        "group_query": group_query,
        "area_query": area_query,
        "module_query": module_query,
        "mentor_query": mentor_query,
        "statu_query": statu_query,
        "attendence_time_query":attendence_time_query if attendence_time_query else f"{year}-0{month}",
        'year': year,
        'month': month,
        "days": list(range(1, len(num_days) + 1)),
        "origin_days":[ str(origin_day.month)+"-"+ str(origin_day.day) for origin_day in num_days]
    })

@login_required
def get_work_records(request, intern_id, year, month, day):
    intern = get_object_or_404(Intern, id=intern_id)
    records = intern.work_records.filter(year=year, month=month, day=day)
    
    data = []
    for record in records:
        data.append({
            'id': record.id,
            'leave_reason1_hours_worked': record.leave_reason1_hours_worked,
            'leave_reason2_hours_worked': record.leave_reason2_hours_worked,
        })
    
    return JsonResponse(data, safe=False)

@login_required
def manage_work_records(request,year, month):
    user_data = getattr(request, f'user_data', None)
    user = user_data["user"]
    if not user_data:
        print("intern_list缓存数据未加载")
    # 输出结果
    interns_list = user_data["interns_list"]  #查询的所有实习生列表，过滤为管理员可以看到的地区和组别的实习生
    interns_list = interns_list.filter(Q(mentor=user) & (Q(status="10")| Q(status="11")) )   # 查询的所有实习生列表 离职和在职

    WorkRecord_list = WorkRecord.objects.filter(year=year,month=month).all()   #获取当前月份的记录
    #根据当前月份记录过滤，保证添加了实习生考勤的实习生，才会在维护的页面上显示
    exist_intern_ids = WorkRecord_list.filter(intern__in = interns_list).values_list("intern_id").distinct() 
    #intern.work_records.filter(year=year,month=month,day=i).exists()
    interns_list = interns_list.filter(id__in=exist_intern_ids)
    num_days = get_date_range(year, month)
    
    return render(request, 'attendance/manage_work_records.html', {
        'interns': interns_list,
        'year': year,
        'month': month,
        "days": list(range(1, len(num_days) + 1)),
        "origin_days":[ str(origin_day.month)+"-"+ str(origin_day.day) for origin_day in num_days]
    })

@login_required
def manage_work_records_edit(request,pk):
    record = get_object_or_404(WorkRecord, id=pk)
    data = {
        'id': record.id,
        'leave_reason1_hours_worked': record.leave_reason1_hours_worked,  # 转为 float
        'leave_reason2_hours_worked': record.leave_reason2_hours_worked,  # 转为 float
    }
    return JsonResponse(data)

@login_required
def manage_work_records_edit_reason(request,record_id):
    # 获取对应的 WorkRecord 对象 修改对应的实习生考勤时长
    raw_data = request.body.decode('utf-8') 
    raw_data = json.loads(raw_data) #获取提交的ajax的原因json
    errors = {} 
    print(raw_data)
    if request.method == "POST":
        leave_reason1_hours_worked = float(raw_data["leave_reason1_hours_worked"]) if raw_data["leave_reason1_hours_worked"] else None  
        leave_reason2_hours_worked = float(raw_data["leave_reason2_hours_worked"]) if raw_data["leave_reason2_hours_worked"] else None

        #写入对应的数据库
        record = WorkRecord.objects.get(id=record_id)
        record.leave_reason1_hours_worked = leave_reason1_hours_worked
        record.leave_reason2_hours_worked = leave_reason2_hours_worked
        record.save()
        #返回成功响应 
        return JsonResponse({'status': 'success', 'message': '操作成功'})

@login_required
def add_intern_workrecord(request):
    #用于添加实习生考勤逻辑
    user_data = getattr(request, f'user_data', None)
    user = user_data["user"]
    if not user_data:
        print("intern_list缓存数据未加载")
    # 输出结果
    interns_list = user_data["interns_list"]  #查询的所有实习生列表，过滤为管理员可以看到的地区和组别的实习生
    interns_list1 = interns_list.filter(Q(mentor=user) & (Q(status="10")| Q(status="11")) ) #匹配导师名下的在职和离职的实习生
    
    year, month = datetime.now().year,datetime.now().month
    num_days = get_date_range(year, month) #返回datetime.datetime(2025, 2, 25, 0, 0)对象
    i_list = list(range(1, len(num_days) + 1))
    #查询条件为 入职时间<=考勤终止点 ，离职时间大于等于 考勤起始点
    interns_list1 = interns_list1.filter(Q(enter_time__lte = num_days[-1] ) & Q(exit_time__gte = num_days[0])).distinct()
    # print(interns_list1)
    #用于添加需要的实习生考勤
    if request.method == "POST":
        #year, month = 2025,3
        #自动创建匹配实习生的表记录。
        for intern in interns_list1:
            # 获取该月份的天数 考勤天数应该为上月的上月26，当月25号，如2月考勤应该为1.26-2.25号,生成天数列表（1, 2, 3, ..., num_days）
            for i in i_list:
                # 创建或更新记录 以id遍历天数1个实习生一个月所有的考勤记录
                WorkRecord.objects.update_or_create(
                    intern_id=intern.id,
                    year=year,
                    month=month,
                    day= i
                )    
        #返回响应
        return redirect("MMS:add_intern_workrecord")
    else:  
        # 查询 WorkRecord 表中 intern_id 在 interns_list 中的记录
        my_dict = {}
        for intern in interns_list1:
            my_dict.setdefault(intern.id, {'name': '', 'periods': []})
            my_dict[intern.id]["name"] = intern.name
            for wr in WorkRecord.objects.filter(Q(intern_id=intern.id)):
                 my_dict[intern.id]['periods'].append((wr.year,wr.month))
            my_dict[intern.id]['periods'] = list(sorted(set(my_dict[intern.id]['periods'])))
        
        if my_dict:
            max_length = max(len(v['periods']) for v in dict(my_dict).values())
        else:
            max_length = 0

        return render(request, "attendance/intern_add_attendance.html",context={
        "interns_list":interns_list1,
        "result_dict":dict(my_dict),
        "max_lengths":list(range(0,max_length)),
    })

@ordinary_superuser_required
def download_attendance_data(request):
    url = request.META.get('HTTP_REFERER')
    if not url:
        # 处理没有 referer 的情况，可能需要返回错误或重定向
        return HttpResponse("Invalid request", status=400)

    parsed_url = urlparse(url)
    query_params = parse_qs(parsed_url.query)

    user_data = getattr(request, 'user_data', None)
    if not user_data:
        print("intern_list缓存数据未加载")
        return HttpResponse("User data not loaded", status=500)

    interns_list = user_data["interns_list"]
    # 过滤状态：离职(10) 和 在职(11)
    interns_list = interns_list.filter(Q(status="10") | Q(status="11"))

    num_days = None
    year = None
    month = None

    attendence_time_query = query_params.get("attendence_time", [None])[0]

    if attendence_time_query:
        try:
            parts = attendence_time_query.split("-")
            year = int(parts[0])
            month = int(parts[-1])
            num_days = get_date_range(year, month)

            # 获取当前月份的记录用于过滤
            WorkRecord_list = WorkRecord.objects.filter(year=year, month=month).all()
            exist_intern_ids = WorkRecord_list.filter(intern__in=interns_list).values_list("intern_id",flat=True).distinct()
            interns_list = interns_list.filter(id__in=exist_intern_ids)
        except (ValueError, IndexError):
            # 如果日期格式解析失败，回退到当前月份
            year = datetime.now().year
            month = datetime.now().month
            num_days = get_date_range(year, month)
    else:
        # 如果没有传递时间参数，默认使用当前年月
        now = datetime.now()
        year = now.year
        month = now.month
        num_days = get_date_range(year, month)
        WorkRecord_list = WorkRecord.objects.filter(year=year, month=month).all()
        exist_intern_ids = WorkRecord_list.filter(intern__in=interns_list).values_list("intern_id",flat=True).distinct()
        interns_list = interns_list.filter(id__in=exist_intern_ids)

    if "group" in query_params:
        interns_list = interns_list.filter(stu_group_id=query_params["group"][0])
    if "mentor" in query_params:
        interns_list = interns_list.filter(mentor_id=query_params["mentor"][0])

    # --- 构建字典 ---
    dic = {
        "姓名": [],
        "组别": [],
        "导师": [],
        "状态": []
    }

    if num_days:
        for day in num_days:
            dic[f"{day.month}-{day.day}"] = []

    for intern in interns_list:
        dic["姓名"].append(intern.name)
        dic["组别"].append(intern.stu_group)
        mentor_name = intern.mentor.username if intern.mentor else "无导师"
        dic["导师"].append(mentor_name)
        dic["状态"].append(intern.get_status_display())

        len_num_days = len(num_days) if num_days else 0
        intern_records = list(intern.work_records.all())

        for i in range(1, len_num_days + 1):
            target_day = i
            found = False
            for record in intern_records:
                # 确保 record 的年月与当前导出的年月一致
                if record.year == year and record.month == month and record.day == target_day:
                    val1 = str(record.leave_reason1_hours_worked) if record.leave_reason1_hours_worked else ""
                    val2 = str(record.leave_reason2_hours_worked) if record.leave_reason2_hours_worked else ""
                    col_key = f"{num_days[i - 1].month}-{num_days[i - 1].day}"
                    if col_key in dic:
                        dic[col_key].append(f"{val1};{val2}")
                    found = True
                    break

            if not found:
                col_key = f"{num_days[i - 1].month}-{num_days[i - 1].day}"
                if col_key in dic:
                    dic[col_key].append("")

    df1 = pd.DataFrame(dic)
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename=Intern_attendance-{year}-{month}.xlsx'

    with pd.ExcelWriter(response, engine='openpyxl') as writer:
        df1.to_excel(writer, index=False)

    return response