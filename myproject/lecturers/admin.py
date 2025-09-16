from django.contrib import admin
from .models import Lecturer, ResearchTopic, Evaluation

# Admin cho model Lecturer
class LecturerAdmin(admin.ModelAdmin):
    list_display = ('lecturer_code', 'lecturer_name', 'department_name', 'lecturer_email', 'lecturer_phone_number')
    search_fields = ('lecturer_code', 'lecturer_name', 'department_name')
    list_filter = ('department_name', 'lecturer_gender')
    ordering = ('lecturer_code',)

admin.site.register(Lecturer, LecturerAdmin)


# Admin cho model ResearchTopic
class ResearchTopicAdmin(admin.ModelAdmin):
    list_display = ('topic_code', 'topic_name', 'lecturer_code', 'start_date', 'end_date','created_date')
    search_fields = ('topic_code', 'topic_name', 'lecturer_code','lecturer_name')
    list_filter = ('start_date', 'end_date')
    ordering = ('topic_code',)

admin.site.register(ResearchTopic, ResearchTopicAdmin)


# Admin cho model Evaluation
class EvaluationAdmin(admin.ModelAdmin):
    list_display = ('topic_code', 'grade', 'student_submission_date', 'lecturer_grade_submission')
    search_fields = ('topic_code','topic_name')
    list_filter = ('grade',)
    ordering = ('topic_code',)

admin.site.register(Evaluation, EvaluationAdmin)
