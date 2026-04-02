from pyecharts.charts import Bar, Pie
from pyecharts import options as opts
from pyecharts.globals import ThemeType
from django.db.models import Count
# 引入你的模型
from ..models import Intern


# ================= 1. 导师带教人数统计图 (柱状图) =================
def get_mentor_bar_chart():
    # 1. 获取数据：分组统计每个导师名下的实习生数量
    # 过滤掉 mentor 为空的记录
    data = Intern.objects.exclude(mentor__isnull=True).values('mentor__username').annotate(
        total=Count('id')
    ).order_by('-total')[:10]  # 只取前10名，避免图表太长

    x_data = [item['mentor__username'] for item in data]
    y_data = [item['total'] for item in data]

    # 2. 生成图表
    c = (
        Bar(init_opts=opts.InitOpts(theme=ThemeType.LIGHT, height="400px"))
        .add_xaxis(x_data)
        .add_yaxis("实习生数量", y_data, color="#5470c6")
        .set_global_opts(
            title_opts=opts.TitleOpts(title="导师带教人数排行 (Top 10)"),
            xaxis_opts=opts.AxisOpts(axislabel_opts=opts.LabelOpts(rotate=-15)),  # 名字防重叠
            tooltip_opts=opts.TooltipOpts(trigger="axis"),
        )
    )
    return c.dump_options_with_quotes()


# ================= 2. 入职渠道分布图 (饼图) =================
def get_source_pie_chart():
    # 1. 获取数据
    data = Intern.objects.values('source').annotate(count=Count('id'))

    # 2. 数据清洗：将数据库的 '1' 转为 '业务自招-线上'
    source_mapping = dict(Intern.source_choices)

    pie_data = []
    for item in data:
        code = item['source']
        name = source_mapping.get(code, "未知")
        pie_data.append((name, item['count']))

    # 3. 生成图表
    c = (
        Pie(init_opts=opts.InitOpts(theme=ThemeType.MACARONS, height="400px"))
        .add(
            "",
            pie_data,
            radius=["40%", "70%"],  # 环形图
        )
        .set_global_opts(
            title_opts=opts.TitleOpts(title="入职渠道分布"),
            legend_opts=opts.LegendOpts(orient="vertical", pos_top="15%", pos_left="2%"),
        )
        .set_series_opts(label_opts=opts.LabelOpts(formatter="{b}: {c} ({d}%)"))
    )
    return c.dump_options_with_quotes()


# ================= 3. 各地区在职人数图 (柱状图) =================
def get_area_bar_chart():
    # 1. 获取数据：只统计“在职”状态 (状态码 '10')
    data = Intern.objects.filter(status='10').values('stu_area__area_title').annotate(
        count=Count('id')
    ).order_by('-count')

    x_data = [item['stu_area__area_title'] for item in data if item['stu_area__area_title']]
    y_data = [item['count'] for item in data if item['stu_area__area_title']]

    # 2. 生成图表
    c = (
        Bar(init_opts=opts.InitOpts(theme=ThemeType.CHALK, height="400px"))  # 使用深色主题区分
        .add_xaxis(x_data)
        .add_yaxis("在职人数", y_data)
        .set_global_opts(
            title_opts=opts.TitleOpts(title="各地区在职人数"),
            toolbox_opts=opts.ToolboxOpts(),  # 显示工具栏
        )
    )
    return c.dump_options_with_quotes()