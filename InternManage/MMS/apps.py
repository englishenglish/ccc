# from django.apps import AppConfig
# import threading
# from .backup_scheduler import start_backup_scheduler

# class MMSConfig(AppConfig):
#     default_auto_field = 'django.db.agent_models.BigAutoField'
#     name = 'MMS'

#     def ready(self):
#         # 启动一个新线程来运行备份调度器，避免阻塞主程序
#         backup_thread = threading.Thread(target=start_backup_scheduler)
#         backup_thread.daemon = True
#         backup_thread.start()