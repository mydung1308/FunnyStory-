from django.db import models
from accounts.models import CustomUser
from lecturers.models import ResearchTopic
#from .models import Evaluation # type: ignore

class Student(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, limit_choices_to={'role': 'Student'})
    student_code = models.CharField(max_length=20, primary_key=True)
    student_name = models.CharField(max_length=255)
    student_gender = models.CharField(max_length=10)
    student_hometown = models.CharField(max_length=255)
    student_dob = models.DateField()  # Date of birth
    student_id_card = models.CharField(max_length=20)
    class_code = models.CharField(max_length=20)
    major_code = models.CharField(max_length=20)
    major_name = models.CharField(max_length=255)
    student_email = models.EmailField(unique=True)
    student_phone_number = models.CharField(max_length=15)
    academic_year = models.CharField(max_length=9)
    group_code = models.CharField(max_length=20)

    def __str__(self):
        return f'{self.student_code} - {self.student_name}'
    

class StudentRegistration(models.Model):
    topic_code = models.ForeignKey(ResearchTopic, on_delete=models.CASCADE)  # type: ignore # Foreign key to ResearchTopic
    student_code = models.ForeignKey(Student, on_delete=models.CASCADE)  # Foreign key to Student
    registration_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.topic_code} - {self.student_code}'


