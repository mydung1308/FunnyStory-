
from django import forms
from .models import ResearchTopic
from .models import Evaluation
from django.conf import settings

#from students.models import StudentRegistration  


class ResearchTopicForm(forms.ModelForm):
    class Meta:
        model = ResearchTopic
        fields = ['topic_name', 'student_limit', 'outline_file']  # Loại bỏ 'topic_code', 'start_date', 'end_date'
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
        }

    start_date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date'}),
        initial=settings.DEFAULT_START_DATE,
        required=False
    )
    end_date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date'}),
        initial=settings.DEFAULT_END_DATE,
        required=False
    )





class GradeReportForm(forms.Form):
    grade = forms.DecimalField(max_digits=4, decimal_places=2, required=True, widget=forms.NumberInput(attrs={'class': 'form-control'}))
    comments = forms.CharField(widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 4}), required=True)