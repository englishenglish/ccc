import schedule
import time
import os
import datetime
from django.conf import settings
from subprocess import call
from django.core.management.base import OutputWrapper
from django.utils.encoding import force_str
import sys

def backup_database():
    """执行数据库备份的函数（适配Docker中的MySQL）"""
    stdout = OutputWrapper(sys.stdout)
    stdout.style_func = lambda x: x

    try:
        # 获取数据库配置
        db_config = settings.DATABASES['default']
        
        # 创建备份目录（如果不存在）
        backup_dir = os.path.join(settings.BASE_DIR, 'db')
        os.makedirs(backup_dir, exist_ok=True)
        
        # 生成带时间戳的文件名
        timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"backup_{timestamp}.sql"
        backup_path = os.path.join(backup_dir, filename)
        
        # 根据数据库引擎选择不同的备份命令
        if db_config['ENGINE'] == 'django.db.backends.mysql':
            # Docker中的MySQL备份命令
            # 请将下面的 "mysql-container-name" 替换为你的MySQL容器实际名称或ID
            container_name = "1Panel-mysql-6eqz"  # 关键：替换为你的容器名
            
            # 构造在容器内执行的mysqldump命令
            # 注意：容器内的mysqldump路径通常是/usr/bin/mysqldump（可进入容器用which mysqldump确认）
            cmd = [
                'docker', 'exec', container_name,  # 通过docker exec在容器内执行命令
                '/usr/bin/mysqldump',  # 容器内mysqldump的实际路径
                f"--user={db_config['USER']}",
                f"--password={db_config['PASSWORD']}",
                f"--host={db_config['HOST'] or 'localhost'}",
                f"--port={db_config['PORT'] or '3306'}",
                db_config['NAME']
            ]
            
            # 将容器内mysqldump的输出重定向到宿主机的备份文件
            with open(backup_path, 'w') as f:
                call(cmd, stdout=f)
                
        # 其他数据库引擎的配置（保持不变）
        elif db_config['ENGINE'] == 'django.db.backends.postgresql':
            # PostgreSQL备份命令（如果也是Docker部署，需要类似调整）
            pg_dump_path = "/usr/bin/pg_dump"  # 或Docker容器内的路径
            cmd = [
                pg_dump_path,
                f"--username={db_config['USER']}",
                f"--host={db_config['HOST'] or 'localhost'}",
                f"--port={db_config['PORT'] or '5432'}",
                f"--dbname={db_config['NAME']}",
                f"--file={backup_path}"
            ]
            os.environ['PGPASSWORD'] = db_config['PASSWORD']
            call(cmd)
            
        elif db_config['ENGINE'] == 'django.db.backends.sqlite3':
            # SQLite备份命令
            sqlite3_path = "/usr/bin/sqlite3"
            cmd = [
                sqlite3_path,
                db_config['NAME'],
                f".dump > {backup_path}"
            ]
            call(cmd)
            
        else:
            stdout.write(f"不支持的数据库引擎: {db_config['ENGINE']}")
            return
        
        # 检查备份文件是否生成
        if os.path.exists(backup_path) and os.path.getsize(backup_path) > 0:
            stdout.write(f"数据库备份成功: {backup_path}")
        else:
            stdout.write("数据库备份失败，未生成有效备份文件")
            
    except Exception as e:
        stdout.write(f"备份过程出错: {str(e)}")

def start_backup_scheduler():
    """启动定时任务调度器"""
    backup_database()  # 项目启动后立即执行一次备份
    schedule.every().day.at("02:00").do(backup_database)  # 每天凌晨2点备份
    
    while True:
        schedule.run_pending()
        time.sleep(60)
    