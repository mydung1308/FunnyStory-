
from django import forms
#from myproject.lecturers.models import Evaluation
#from .models import Evaluation
from lecturers.models import Evaluation
from .models import StudentRegistration   # type: ignore

class ReportSubmissionForm(forms.ModelForm):
    student_name = forms.CharField(max_length=255, required=True, widget=forms.TextInput(attrs={'class': 'form-control'}))
    student_code = forms.CharField(max_length=20, required=True, widget=forms.TextInput(attrs={'class': 'form-control'}))
    class_code = forms.CharField(max_length=20, required=True, widget=forms.TextInput(attrs={'class': 'form-control'}))
    student_email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'class': 'form-control'}))
    student_phone_number = forms.CharField(max_length=15, required=True, widget=forms.TextInput(attrs={'class': 'form-control'}))

    class Meta:
        model = Evaluation
        fields = ['topic_code', 'submission_file', 'cost', 'student_name', 'student_code', 'class_code', 'student_email', 'student_phone_number']
        widgets = {
            'topic_code': forms.Select(attrs={'class': 'form-control'}),
            'submission_file': forms.FileInput(attrs={'class': 'form-control'}),
            'cost': forms.NumberInput(attrs={'class': 'form-control'}),
        }


        
