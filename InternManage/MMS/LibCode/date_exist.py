import datetime
from dateutil.relativedelta import relativedelta
from datetime import timedelta

def is_within_days(date_str, days):
    # 将输入的日期字符串转换为datetime对象
    date = datetime.datetime.strptime(date_str, '%Y-%m-%d')
    
    # 获取当前日期
    current_date = datetime.datetime.now()
    
    # 计算未来指定天数的日期
    future_date = current_date + timedelta(days=days)
    
    # 判断给定日期是否在未来指定天数内
    return current_date <= date <= future_date


def is_date_within_next_month(given_date):
    # 获取当前日期
    today = datetime.date.today()

    # 计算一个月后的日期
    one_month_later = today + relativedelta(months=1)

    # 如果给定的日期在今天和一个月后的日期之间（包括边界），则返回True
    return today <= given_date < one_month_later

def is_date_today():
    # 获取当前日期
    today = datetime.date.today()

    # 如果给定的日期在今天和一个月后的日期之间（包括边界），则返回True
    return str(today).replace("-","")

def month_to_year():
    current_date = datetime.datetime.now()
    # 提取当前年份和月份
    current_year = current_date.year
    current_month = current_date.month

    # 计算次月的年份和月份
    if current_month == 12:
        next_year = current_year + 1
        next_month = 1
    else:
        next_year = current_year
        next_month = current_month + 1

    return current_year, current_month, next_year, next_month


def months_ahead():
    # 提取当前年份和月份
    current_date = datetime.datetime.now()
    current_year = current_date.year
    current_month = current_date.month

    # 计算次月的年份和月份
    if current_month == 12:
        next_year = current_year + 1
        next_month = 1
    else:
        next_year = current_year
        next_month = current_month + 1

    # 计算次次月的年份和月份
    if next_month == 12:
        next_next_year = next_year + 1
        next_next_month = 1
    else:
        next_next_year = next_year
        next_next_month = next_month + 1

    return (current_year, current_month), (next_year, next_month), (next_next_year, next_next_month)