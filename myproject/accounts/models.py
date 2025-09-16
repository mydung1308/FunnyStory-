from django.db import models
#from django.db import models
from django.contrib.auth.models import AbstractUser

# Model người dùng chung (giảng viên và sinh viên)
class CustomUser(AbstractUser):
    ROLE_CHOICES = [
        ('Lecturer', 'Lecturer'),
        ('Student', 'Student'),
    ]
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)  # Phân loại giảng viên hoặc sinh viên
    create_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.username} ({self.role})'


# Model dành riêng cho giảng viên
class Lecturer(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, limit_choices_to={'role': 'Lecturer'},related_name='lecturer_profile')
    department = models.CharField(max_length=255)
    # Các trường khác dành cho giảng viên

    def __str__(self):
        return f'Lecturer: {self.user.username} - {self.department}'


# Model dành riêng cho sinh viên
class Student(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, limit_choices_to={'role': 'Student'},related_name='student_profile')
    major = models.CharField(max_length=255)
    # Các trường khác dành cho sinh viên

    def __str__(self):
        return f'Student: {self.user.username} - {self.major}'



