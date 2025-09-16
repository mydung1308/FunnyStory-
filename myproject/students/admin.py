from django.contrib import admin
from .models import Student, StudentRegistration

# Admin cho model Student
class StudentAdmin(admin.ModelAdmin):
    list_display = ('student_code', 'student_name', 'major_name', 'student_email', 'student_phone_number', 'academic_year')
    search_fields = ('student_code', 'student_name', 'major_name', 'student_email')
    list_filter = ('major_name', 'academic_year', 'student_gender')
    ordering = ('student_code',)

admin.site.register(Student, StudentAdmin)


# Admin cho model StudentRegistration
class StudentRegistrationAdmin(admin.ModelAdmin):
    list_display = ('topic_code', 'student_code', 'registration_date')
    search_fields = ('topic_code','topic_name','student_code','student_name')
    list_filter = ('registration_date',)
    ordering = ('topic_code', 'student_code')

admin.site.register(StudentRegistration, StudentRegistrationAdmin)
