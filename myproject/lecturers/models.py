from datetime import datetime
from django.db import models
from accounts.models import CustomUser
#from django.conf import settings
#import uuid
#from django.utils import timezone
#from datetime import datetime
import uuid
from django.db import models
from django.db import models
import datetime



class Lecturer(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, limit_choices_to={'role': 'Lecturer'})
    lecturer_code = models.CharField(max_length=20, primary_key=True)
    lecturer_name = models.CharField(max_length=255)
    lecturer_gender = models.CharField(max_length=10)
    lecturer_hometown = models.CharField(max_length=255)
    lecturer_dob = models.DateField()  # Date of birth
    lecturer_id_card = models.CharField(max_length=20)
    department_code = models.CharField(max_length=20)
    department_name = models.CharField(max_length=255)
    qualification = models.CharField(max_length=100)
    lecturer_email = models.EmailField(unique=True)
    lecturer_phone_number = models.CharField(max_length=15)
    major_name = models.CharField(max_length=255, null=True, blank=True)

    def __str__(self):
        return f'{self.lecturer_code} - {self.lecturer_name}'
    
class ResearchTopic(models.Model):
    topic_code = models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True)  # Mã đề tài tự động, là khóa chính
    #topic_code = models.CharField(max_length=20, primary_key=True)
    topic_name = models.CharField(max_length=255)
    lecturer_code = models.ForeignKey(Lecturer, on_delete=models.CASCADE)  # type: ignore # Foreign key to Lecturer
    created_date = models.DateTimeField(auto_now_add=True)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    student_limit = models.IntegerField(default=5)  # Số lượng sinh viên tham gia nghiên cứu
    outline_file = models.FileField(upload_to='outlines/', null=True, blank=True)  # File đề cương
    #outline_link = models.URLField()

    def save(self, *args, **kwargs):
        # Đặt giá trị mặc định nếu trường chưa được cung cấp
        if not self.start_date:
            self.start_date = datetime.date(2024, 1, 1)  # Ngày mặc định
        if not self.end_date:
            self.end_date = datetime.date(2024, 12, 31)  # Ngày mặc định
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.topic_code} - {self.topic_name}'


class Evaluation(models.Model):
    topic_code = models.OneToOneField(ResearchTopic, on_delete=models.CASCADE, primary_key=True) # type: ignore
    student_submission_date = models.DateField(null=True, blank=True)
    lecturer_grade_submission = models.DateField(null=True, blank=True)
    grade = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True)
    comments = models.TextField(null=True, blank=True)
    submission_file = models.FileField(upload_to='submissions/', null=True, blank=True)
    cost = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)


    def __str__(self):
        return f'{self.topic_code}'

