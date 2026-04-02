import math
import re
from collections import Counter

from django.http import JsonResponse
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.db.models import Count, Q, Sum, F, Subquery, IntegerField, OuterRef, Avg
from django.db.models.functions import TruncMonth, ExtractMonth, Coalesce, Greatest
from django.utils import timezone
from datetime import timedelta, datetime
import json

from .decorators import superuser_required
from .models import Intern, Requirement, Area, DepartmentGroup, WorkRecord, MonthDemand

User = get_user_model()


@superuser_required
def data_screen(request):
    today = timezone.now()
    month_start = today.replace(day=1, hour=0, minute=0, second=0)

    # === 1. 核心总览卡片 (KPI) ===
    # 在职
    active_count = Intern.objects.filter(status='10').count()
    # 本月入职
    new_entry_count = Intern.objects.filter(enter_time__gte=month_start).count()
    # 本月离职
    exit_count = Intern.objects.filter(exit_time__gte=month_start, status='11').count()
    # 待入职
    pending_count = Intern.objects.filter(status='8').count()
    # 进行中需求
    active_req_count = Requirement.objects.filter(isRefresh='2').count()

    kpi_data = [
        {"label": "当前在职 (人)", "value": active_count, "unit": "人", "color": "#00f6ff"},
        {"label": "本月新入职", "value": new_entry_count, "unit": "人", "color": "#2ecc71"},
        {"label": "本月离职", "value": exit_count, "unit": "人", "color": "#ff4757"},
        {"label": "待入职Offer", "value": pending_count, "unit": "人", "color": "#f1c40f"},
        {"label": "进行中需求单", "value": active_req_count, "unit": "个", "color": "#9b59b6"},
    ]

    # === 2. 需求 vs 实际 (各导师满足率) ===
    now = datetime.now()
    current_month_col = f"year_{now.year}_{now.month}"

    # --- 子查询 A：计算每个导师的【需求总人数】 ---
    # 直接查 MonthDemand 表，通过 requirement__mentor 关联到外部的 User
    req_subquery = MonthDemand.objects.filter(
        requirement__mentor=OuterRef('pk'),  # 关联到主查询的用户ID
        requirement__isRefresh='2'  # 只统计进行中的需求
    ).values(
        'requirement__mentor'  # 按导师分组
    ).annotate(
        total=Sum(current_month_col)  # 求和当前月份字段
    ).values('total')

    # --- 子查询 B：计算每个导师的【在职实习生数】 ---
    intern_subquery = Intern.objects.filter(
        mentor=OuterRef('pk'),  # 关联到主查询的用户ID
        status='10'  # 只统计在职
    ).values(
        'mentor'  # 按导师分组
    ).annotate(
        cnt=Count('id')  # 计数
    ).values('cnt')

    # --- 主查询：查询 User 表 ---
    mentors = User.object.annotate(
        req_person_count=Coalesce(Subquery(req_subquery, output_field=IntegerField()), 0),
        intern_count=Coalesce(Subquery(intern_subquery, output_field=IntegerField()), 0)
    ).annotate(
        # 计算缺口：需求 - 在职。Greatest 确保结果不会出现负数（即超编时显示0）
        gap_count=Greatest(F('req_person_count') - F('intern_count'), 0)
    ).filter(
        Q(req_person_count__gt=0) | Q(intern_count__gt=0)
    ).order_by('-gap_count')  # 按缺口最大的导师排在前面

    mentor_names = [m.username for m in mentors]
    mentor_req = [m.req_person_count for m in mentors]
    mentor_act = [m.intern_count for m in mentors]


    # === 3. 实习生结构分析 ===
    # 学历
    edu_data = list(Intern.objects.filter(status='10').values('edu_bg').annotate(value=Count('id')))
    edu_map = dict(Intern.edu_choices)
    for item in edu_data:
        item['name'] = edu_map.get(item['edu_bg'], '未知')

    # 年级
    GRADE_CHOICES = (
        ("1", "大一"), ("2", "大二"), ("3", "大三"), ("4", "大四"),
        ("5", "研一"), ("6", "研二"), ("7", "研三"),
        ("8", "博一"), ("9", "博二"), ("10", "博三")
    )
    grade_data = Intern.objects.filter(status='10').values('grade').annotate(value=Count('id'))
    data_map = {item['grade']: item['value'] for item in grade_data}
    grade_x = []
    grade_y = []
    for code, name in GRADE_CHOICES:
        grade_x.append(name)
        grade_y.append(data_map.get(code, 0))

    # 来源
    source_data = list(Intern.objects.values('source').annotate(value=Count('id')))
    source_map = dict(Intern.source_choices)
    for item in source_data:
        item['name'] = source_map.get(item['source'], '未知')

    # === 4. 组织维度 & 地图 ===
    prov_id_to_name = {}
    city_name_to_prov_id = {}

    with open('./cityprovice.json', 'r', encoding='utf-8') as f:
        area_list = json.load(f)

        # 1. 先遍历一遍，把所有的省份存起来
        for item in area_list:
            if str(item['city']) in ['0', '00'] and str(item['area']) in ['0', '00']:
                pid = str(item['province'])
                pname = clean_area_name(item['name'])
                prov_id_to_name[pid] = pname

        # 2. 再遍历一遍，把所有的城市存起来
        for item in area_list:
            # city 不为0，area 为0，代表是城市节点
            if str(item['city']) not in ['0', '00'] and str(item['area']) in ['0', '00']:
                cid = str(item['province'])  # 城市的 province 字段就是它所属省份的ID
                cname = clean_area_name(item['name'])
                # 建立 城市名 -> 省ID 的映射
                city_name_to_prov_id[cname] = cid

    with open('./大学.json', 'r', encoding='utf-8') as f:
        school_list = json.load(f)
        school_to_province = {clean_school_name(item['name']): item['province'] for item in school_list}
    intern_schools = Intern.objects.filter(status='10').values('school').annotate(count=Count('id'))
    map_data = []

    # 4. 统计各省份数量
    total=0
    province_counts = Counter()
    for item in intern_schools:
        school_name = item['school']
        count = item['count']
        total=total+count
        province = school_to_province.get(school_name, "未知")
        province = clean_area_name(province)
        if province == "未知":
            # 尝试：学校名字里是否包含【省份】名？
            for pid, pname in prov_id_to_name.items():
                if pname in school_name:
                    province = pname
                    break  # 找到了就停止

            # 尝试：学校名字里是否包含【城市】名？
            if province == "未知":
                for cname, pid in city_name_to_prov_id.items():
                    if len(cname) > 1 and cname in school_name:
                        # 找到了城市，通过 省ID 反查 省名
                        province = prov_id_to_name.get(pid, "未知")
                        if province != "未知":
                            break

        if province != "未知":
            province_counts[province] += count
        else:
            # 实在找不到，可以打印出来后续手动维护到字典里
            print(f"无法识别: {school_name}")
            province_counts[province] += count

    for province, count in province_counts.items():
        clean_name = province.replace("北京市", "北京").replace("省", "").replace("自治区", "").replace("特别行政区", "")

        map_data.append({
            "name": clean_name,
            "value": count
        })



    # === 5. 人员流动趋势 (双折线) ===
    twelve_months_ago = today - timedelta(days=365)

    # 入职趋势
    entry_trend = Intern.objects.filter(enter_time__gte=twelve_months_ago) \
        .annotate(month=TruncMonth('enter_time')) \
        .values('month').annotate(count=Count('id')).order_by('month')

    # 离职趋势
    exit_trend = Intern.objects.filter(exit_time__gte=twelve_months_ago, status='11') \
        .annotate(month=TruncMonth('exit_time')) \
        .values('month').annotate(count=Count('id')).order_by('month')

    # 合并日期轴
    trend_dates = []
    entry_vals = []
    exit_vals = []

    # 简单的日期生成逻辑
    temp_date = twelve_months_ago.replace(day=1)
    while temp_date <= today:
        d_str = temp_date.strftime("%Y-%m")
        trend_dates.append(d_str)
        # 查找
        e = next((x['count'] for x in entry_trend if x['month'].strftime("%Y-%m") == d_str), 0)
        q = next((x['count'] for x in exit_trend if x['month'].strftime("%Y-%m") == d_str), 0)
        entry_vals.append(e)
        exit_vals.append(q)

        # 下月
        if temp_date.month == 12:
            temp_date = temp_date.replace(year=temp_date.year + 1, month=1)
        else:
            temp_date = temp_date.replace(month=temp_date.month + 1)

    # === 6. 考勤分析 (月均出勤 & 加班) ===
    # 统计上个月的数据，因为本月还没过完
    last_month = today.month - 1 if today.month > 1 else 12
    last_month_year = today.year if today.month > 1 else today.year - 1

    # 按组别统计加班时长
    ot_data = WorkRecord.objects.filter(year=last_month_year, month=last_month) \
                  .values('intern__stu_group__group_title') \
                  .annotate(total_ot=Sum('leave_reason2_hours_worked')) \
                  .order_by('-total_ot')[:10]


    ot_groups = [x['intern__stu_group__group_title'] or "未分组" for x in ot_data]
    ot_hours = [x['total_ot'] or 0 for x in ot_data]

    # === 7. 需求状态分布 ===
    req_status_data = list(Requirement.objects.values('isRefresh').annotate(value=Count('id')))
    req_status_map = dict(Requirement.isRefresh_choices)
    for item in req_status_data:
        item['name'] = req_status_map.get(item['isRefresh'], '未知')

    # === 修改部分：导师全量数据分析 ===
    # 8. 获取所有名下有"在职(status='10')"实习生的导师
    # 使用 distinct() 去重

    mentor_data_list = []
    now_date = timezone.now().date()

    for m in mentors:
        # 获取该导师名下的在职实习生
        active_interns = m.interns.filter(status='10')
        count = active_interns.count()

        # 计算平均在职时长 (天)
        total_days = 0
        valid_dates = 0
        for intern in active_interns:
            if intern.enter_time:
                # 在职时长 = 当前日期 - 入职日期
                days = (now_date - intern.enter_time).days
                total_days += days
                valid_dates += 1

        avg_days = int(total_days / valid_dates) if valid_dates > 0 else 0

        mentor_data_list.append({
            "name": m.username,  # 或 m.get_full_name()
            "count": count,
            "avg_days": avg_days
        })

    # 2. 按在职人数降序排列，让人数多的排在前面
    mentor_data_list.sort(key=lambda x: x['count'], reverse=True)

    # ==========================================
    # 4. [高级图表] 人才漏斗 - 桑基图 (Sankey Diagram)
    # 逻辑：来源 -> 学历 -> 状态
    # ==========================================
    sankey_nodes = set()
    sankey_links = []

    # 4.1 第一阶段：来源 (Source) -> 学历 (Edu)
    link1_qs = Intern.objects.values('source', 'edu_bg').annotate(value=Count('id'))
    for item in link1_qs:
        src_name = source_map.get(item['source'], f"来源-{item['source']}")
        target_name = edu_map.get(item['edu_bg'], f"学历-{item['edu_bg']}")

        sankey_nodes.add(src_name)
        sankey_nodes.add(target_name)
        sankey_links.append({"source": src_name, "target": target_name, "value": item['value']})

    # 4.2 第二阶段：学历 (Edu) -> 状态 (Status)
    status_map = dict(Intern.statu_choices)
    link2_qs = Intern.objects.values('edu_bg', 'status').annotate(value=Count('id'))
    for item in link2_qs:
        src_name = edu_map.get(item['edu_bg'], f"学历-{item['edu_bg']}")
        target_name = status_map.get(item['status'], f"状态-{item['status']}")

        # 为了避免循环引用或节点名重复（如学历和状态同名），给状态节点加个后缀区分，或者直接使用
        if src_name == target_name: target_name = target_name + "(状态)"

        sankey_nodes.add(src_name)
        sankey_nodes.add(target_name)
        sankey_links.append({"source": src_name, "target": target_name, "value": item['value']})

    # 整理 Sankey 数据格式
    sankey_nodes_list = [{"name": name} for name in sankey_nodes]
    sankey_data = {"nodes": sankey_nodes_list, "links": sankey_links}

    # ==========================================
    # 5. [高级图表] 业务分布 - 矩形树图 (TreeMap)
    # 逻辑：按 需求种类(Category) -> 需求子类(SubCategory) 嵌套
    # ==========================================
    cat_map = dict(Requirement.demand_category_choices)
    sub_cat_map = dict(Requirement.demand_subcategory_choices)

    # 获取分组聚合数据
    tree_qs = Requirement.objects.values('demand_category', 'demand_subcategory').annotate(value=Count('id'))

    tree_dict = {}
    for item in tree_qs:
        c_name = cat_map.get(item['demand_category'], '未知大类')
        s_name = sub_cat_map.get(item['demand_subcategory'], '未知子类')
        val = item['value']

        if c_name not in tree_dict:
            tree_dict[c_name] = []
        tree_dict[c_name].append({"name": s_name, "value": val})

    tree_data = []
    for k, v in tree_dict.items():
        # 计算大类的总值（ECharts有时需要，或者它自己算）
        total_val = sum(child['value'] for child in v)
        tree_data.append({
            "name": k,
            "value": total_val,
            "children": v
        })

    # ==========================================
    # 6. [高级图表] 效能对比 - 雷达图 (Radar Chart)
    # 维度：在职规模、人均加班、全勤率、硕博占比、人员稳定性(平均在职月数)
    # ==========================================

    groups = DepartmentGroup.objects.all()
    temp_series_data = []
    max_values = [0, 0, 0, 0, 0]

    # 时间相关
    today = timezone.now().date()
    last_month = today.month - 1 if today.month > 1 else 12
    last_month_year = today.year if today.month > 1 else today.year - 1

    for group in groups:
        # (1) 在职规模 (Count)
        active_interns = Intern.objects.filter(stu_group=group, status='10')
        curr_active_count = active_interns.count()

        # (2) 人均加班 (Avg Hours)
        avg_ot = WorkRecord.objects.filter(
            intern__stu_group=group,
            year=last_month_year,
            month=last_month
        ).aggregate(avg=Avg('leave_reason2_hours_worked'))['avg'] or 0
        avg_ot = round(avg_ot, 1)
        # (3) 业务自招占比 (Percentage)
        self_recruit_rate = 0
        if curr_active_count > 0:
            # 使用 count 配合 filter
            self_recruit_count = active_interns.filter(source__in=['1', '2']).count()
            self_recruit_rate = int((self_recruit_count / curr_active_count) * 100)

        # (4) 硕博占比 (Percentage)
        high_edu_rate = 0
        if curr_active_count > 0:
            # edu_bg: "3"=硕士, "4"=博士
            high_edu_count = active_interns.filter(edu_bg__in=['3', '4']).count()
            high_edu_rate = int((high_edu_count / curr_active_count) * 100)

        # (5) 人员稳定性 (Average Months)
        avg_stability_months = 0.0
        if curr_active_count > 0:
            total_days = 0
            valid_interns_count = 0
            for intern in active_interns:
                if intern.enter_time:
                    # 计算入职到今天的天数
                    days_worked = (today - intern.enter_time).days
                    total_days += days_worked if days_worked > 0 else 0
                    valid_interns_count += 1

            if valid_interns_count > 0:
                # 将天数转换为月数 (粗略按30天/月)
                avg_stability_months = round((total_days / valid_interns_count) / 30, 1)

        current_values = [
            curr_active_count,  # 0: 规模
            avg_ot,  # 1: 加班
            self_recruit_rate,  # 2: 自招占比
            high_edu_rate,  # 3: 学历
            avg_stability_months  # 4: 稳定性
        ]

        # 存入列表，最后统一生成 series
        temp_series_data.append({
            "name": group.group_title,
            "value": current_values
        })

        # 更新最大值 (如果不更新，max保持为当前最大)
        for i in range(5):
            if current_values[i] > max_values[i]:
                max_values[i] = current_values[i]

    def get_safe_max(val, default=10):
        return math.ceil(val * 1.1) if val > 0 else default

    radar_indicator = [
        {"name": "在职规模(人)", "max": get_safe_max(max_values[0])},
        {"name": "人均加班(h)", "max": get_safe_max(max_values[1])},
        {"name": "自招占比(%)", "max": 100},
        {"name": "硕博占比(%)", "max": 100},
        {"name": "平均司龄(月)", "max": get_safe_max(max_values[4])},
    ]

    radar_data = {
        "indicator": radar_indicator,
        "series": temp_series_data
    }

    # ==========================================
    # 7. 考勤热力 - 日历热力图 (Calendar Heatmap)
    # ==========================================
    # 获取过去一年的数据
    year_ago = today - timedelta(days=365)
    calendar_qs = WorkRecord.objects.filter(
        create_time__gte=year_ago  # 假设用 created_at 或者自行拼装 date
    ).values('year', 'month', 'day').annotate(
        value=Sum('leave_reason2_hours_worked')
    ).order_by('year', 'month', 'day')

    calendar_data = []
    for item in calendar_qs:
        try:
            date_str = f"{item['year']}-{item['month']:02d}-{item['day']:02d}"
            val = item['value'] if item['value'] else 0
            if val > 0:  # 只记录有数据的天
                calendar_data.append([date_str, round(val, 1)])
        except:
            continue
    print(calendar_data)


    # 3. 拆分数据给 ECharts
    all_mentor_names = [x['name'] for x in mentor_data_list]
    all_mentor_counts = [x['count'] for x in mentor_data_list]
    all_mentor_days = [x['avg_days'] for x in mentor_data_list]

    context = {
        "kpi_list": kpi_data,
        "mentor_names": json.dumps(mentor_names, ensure_ascii=False),
        "mentor_req": json.dumps(mentor_req, ensure_ascii=False),
        "mentor_act": json.dumps(mentor_act, ensure_ascii=False),
        "edu_data": json.dumps(edu_data, ensure_ascii=False),
        "grade_x": json.dumps(grade_x, ensure_ascii=False),
        "grade_y": json.dumps(grade_y, ensure_ascii=False),
        "source_data": json.dumps(source_data, ensure_ascii=False),
        "map_data": json.dumps(map_data, ensure_ascii=False),
        "trend_dates": json.dumps(trend_dates, ensure_ascii=False),
        "entry_vals": json.dumps(entry_vals, ensure_ascii=False),
        "exit_vals": json.dumps(exit_vals, ensure_ascii=False),
        "ot_groups": json.dumps(ot_groups, ensure_ascii=False),
        "ot_hours": json.dumps(ot_hours, ensure_ascii=False),
        "req_status_data": json.dumps(req_status_data, ensure_ascii=False),
        "all_mentor_names": json.dumps(all_mentor_names, ensure_ascii=False),
        "all_mentor_counts": json.dumps(all_mentor_counts, ensure_ascii=False),
        "all_mentor_days": json.dumps(all_mentor_days, ensure_ascii=False),

        # === 新增的高级图表数据 ===
        "sankey_data": json.dumps(sankey_data, ensure_ascii=False),  # 桑基图
        "tree_data": json.dumps(tree_data, ensure_ascii=False),  # 矩形树图
        "radar_data": json.dumps(radar_data, ensure_ascii=False),  # 雷达图
        "calendar_data": json.dumps(calendar_data, ensure_ascii=False)  # 日历热力图
    }

    return render(request, 'dashboard/data_screen.html', context)
    # return JsonResponse(context)

def clean_school_name(name):
    if not name:
        return ""
    cleaned = re.sub(r'[(（].*?[)）]', '', str(name))
    return cleaned.strip()

def clean_area_name(name):
    # 去掉 省、市、自治区、自治州、地区 等后缀
    return re.sub(r'省|市|自治区|特别行政区|壮族|回族|维吾尔|蒙古族|朝鲜族', '', name)