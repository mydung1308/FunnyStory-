from django.urls import path
from . import views
#from .views import submit_report
app_name = 'students'

urlpatterns = [
    path('', views.students, name='students'),
    path('register-topic/', views.register_topic_list, name='register_topic_list'),  # Hiển thị danh sách đề tài
    path('topic/<str:topic_code>/', views.topic_detail, name='topic_detail'),  # Hiển thị chi tiết của đề tài cụ thể
    path('register/<str:topic_code>/', views.register_for_topic, name='register_for_topic'),  # Đăng ký đề tài
    path('registered-topics/', views.registered_topics, name='registered_topics'),
    path('submit-report/', views.submit_report, name='submit_report'),
    path('view-report/', views.view_report, name='view_report'),
    path('view_report_results/', views.view_report_results, name='view_report_results'),
    path('export-student-info-to-excel/', views.export_student_info_to_excel, name='export_student_info_to_excel'),
]


