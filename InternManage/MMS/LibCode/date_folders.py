import os
from datetime import datetime


def create_date_folder_files(base_dir):
    # 获取当前时间
    now = datetime.now()

    # 获取当前时间的年月日
    year = now.year
    month = now.month
    day = now.day
    hour = now.hour
    minute = now.minute
    second = now.second

    # 构建文件夹路径
    folder_path = os.path.join(base_dir, str(year), str(month), str(day))
    formatted_file_time = f"{year}y-{month}m-{day}d-{hour}h-{minute}m-{second}s"
    # 创建文件夹
    os.makedirs(folder_path, exist_ok=True)  # exist_ok=True 表示如果文件夹已存在则不报错

    # 返回最后创建的文件夹地址
    return folder_path, formatted_file_time
