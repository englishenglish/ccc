from datetime import datetime, timedelta

def get_date_range(year, month):
    # 获取当前月份的第一天
    current_month_start = datetime(year, month, 1)
    
    # 获取上个月的日期
    last_month_end = current_month_start - timedelta(days=1)
    last_month_start = datetime(last_month_end.year, last_month_end.month, 26)
    
    # 获取当前月份的25号
    current_month_25 = datetime(year, month, 25)
    
    # 生成日期范围
    date_range = []
    current_date = last_month_start
    while current_date <= current_month_25:
        date_range.append(current_date)
        current_date += timedelta(days=1)
    
    return date_range