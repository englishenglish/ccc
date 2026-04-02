from django.contrib import admin
from django.urls import path,re_path

from . import views_dashboard
from .views_resume_parse import parse_resume_api, resume_parse_view
from .views import index, mentor_list, my_login, my_logout, mentor_add, mentor_edit, mentor_password_edit
from .views_chat import chat_interface_view, chat_endpoint, export_excel, sync_chat_history
from .views_intern import intern_add, intern_list, intern_edit, download, upload_interns, download_template, \
    interns_written_examination, interns_written_examination_edit, interns_interview_examination_edit, \
    interns_interview_examination, interns_pending_employment, interns_pending_employment_edit, interns_on_job, \
    interns_on_job_edit, interns_resource_pool, download_intern_data, download_intern_data_on_job, intern_expire_warning
from .views_requirement import requirement_add, requirement_list, requirement_edit, requirement_refresh,requirement_delete,requirement_all_refresh,download_requirement_data,ajax_view
from .view_attendance import attendance_list,add_intern_workrecord,manage_work_records,manage_work_records_edit,manage_work_records_edit_reason,get_work_records,download_attendance_data
app_name = "MMS"

urlpatterns = [
    path('', index, name="index"),
    path('login/', my_login, name="login"),
    path('logout/', my_logout, name="logout"),
    path('mentor_list/', mentor_list, name="mentor_list"),
    path('mentor_list/mentor_add/', mentor_add, name="mentor_add"),
    path('mentor_list/edit/<int:pk>/', mentor_edit, name='mentor_edit'),
    path('mentor_list/mentor_password_edit/', mentor_password_edit, name='mentor_password_edit'),
    path('intern_list/intern_add/', intern_add, name='intern_add'),
    path('intern_list/', intern_list, name='intern_list'),
    path('intern_list/download_intern_data/', download_intern_data, name='download_intern_data'),
    path('intern_list/edit/<int:pk>/', intern_edit, name='intern_edit'),
    path('upload_interns/', upload_interns, name='upload_interns'),
    path('download/<int:pk>/', download, name='download'),
    path('download_template/', download_template, name='download_template'),
    path('requirement_list/requirement_add/', requirement_add, name='requirement_add'),
    path('requirement_list/', requirement_list, name='requirement_list'),
    path('requirement_list/edit/<int:pk>/', requirement_edit, name='requirement_edit'),
    path('requirement_list/requirement_refresh/<int:pk>/', requirement_refresh, name='requirement_refresh'),
    path('requirement_list/requirement_all_refresh/', requirement_all_refresh, name='requirement_all_refresh'),
    path('requirement_list/download_requirement_data/', download_requirement_data, name='download_requirement_data'),
    path('requirement_list/requirement_delete/<int:pk>/', requirement_delete, name='requirement_delete'),
    path('interns_written_examination', interns_written_examination, name='interns_written_examination'),
    path('interns_written_examination/edit/<int:pk>', interns_written_examination_edit,name='interns_written_examination_edit'),
    path('interns_interview_examination', interns_interview_examination,name='interns_interview_examination'),
    path('interns_interview_examination/edit/<int:pk>', interns_interview_examination_edit,name='interns_interview_examination_edit'),
    path('interns_pending_employment', interns_pending_employment, name='interns_pending_employment'),
    path('interns_pending_employment/edit/<int:pk>/', interns_pending_employment_edit,name='interns_pending_employment_edit'),
    path('interns_on_job/', interns_on_job,name='interns_on_job'),
    path('interns_on_job/download_intern_data_on_job/', download_intern_data_on_job,name='download_intern_data_on_job'),
    path('interns_on_job/edit/<int:pk>/', interns_on_job_edit,name='interns_on_job_edit'),
    path('interns_resource_pool', interns_resource_pool,name='interns_resource_pool'),
    #考勤模块
    path("attendance_list/",attendance_list,name='attendance_list'),
    #path('add_workrecord/', add_workrecord, name='add_workrecord'),
    path('attendance_list/add_intern_workrecord/', add_intern_workrecord, name='add_intern_workrecord'),
    path('download_attendance_data/', download_attendance_data, name='download_attendance_data'),
    path('manage-work-records/<int:year>/<int:month>/', manage_work_records, name='manage_work_records'),
    path('manage_work_records_edit/<int:pk>', manage_work_records_edit, name='manage_work_records_edit'),
    path('manage_work_records_edit_reason/<int:record_id>', manage_work_records_edit_reason, name='manage_work_records_edit_reason'),
    path('get_work_records/<int:intern_id>/<int:year>/<int:month>/<int:day>/', get_work_records, name='get_work_records'),
#     path('statistical_data',statistical_data,
#          name='statistical_data')

    path('data_screen/', views_dashboard.data_screen, name='data_screen'),
    path('agent/', chat_interface_view, name='agent_chat'),
    path('api/chat/', chat_endpoint, name='api_chat'),
    path('api/export-excel/', export_excel, name='api_export_excel'),
    path('api/chat/sync/', sync_chat_history, name='sync_chat_history'),

    path('api/resume/parse/', parse_resume_api, name='api_resume_parse'),
    path('resume_parse/', resume_parse_view, name='resume_parse'),
    path("intern_expire_warning/", intern_expire_warning, name='intern_expire_warning'),
]
