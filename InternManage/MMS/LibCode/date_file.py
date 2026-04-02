from datetime import datetime  # 获取当前时间


def create_date_file():
    now = datetime.now()

    # 获取当前时间的年月日时分秒
    year = now.year
    month = now.month
    day = now.day
    hour = now.hour
    minute = now.minute
    second = now.second

    formatted_time = f"当前时间是：{year}-{month}-{day}-{hour}-{minute}-{second}"
    return formatted_time
