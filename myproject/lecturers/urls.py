from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static


app_name = 'lecturers'

urlpatterns = [
    path('',views.lecturers,name='lecturers'),
    path('create-topic/',views.create_research_topic , name='create_research_topic'),
    path('view-created-topics/', views.view_created_topics, name='view_created_topics'),
    path('grade-reports/', views.grade_report_list, name='grade_report_list'),
    path('grade-reports/<str:topic_code>/', views.grade_report_detail, name='grade_report_detail'),
    path('grade-report-results/', views.view_evaluation_results, name='view_evaluation_results'),
    path('search/', views.search_topics, name='search_topics'),
    path('generate_pdf/', views.generate_pdf, name='generate_pdf'),
    path('export-lecturer-info-to-excel/', views.export_lecturer_info_to_excel, name='export_lecturer_info_to_excel'),
    path('export-research-topic-info-to-excel/', views.export_research_topic_info_to_excel, name='export_research_topic_info_to_excel'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
