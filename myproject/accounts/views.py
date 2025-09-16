from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.http import HttpResponse
from .forms import CustomAuthenticationForm
from django.views import View

class LoginUser(View):
    def get(self, request):
        form = CustomAuthenticationForm()
        return render(request, 'accounts/login.html', {'cf': form})

    def post(self, request):
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')

            user = authenticate(request, username=username, password=password)

            if user is not None:
                login(request, user)
                # Kiểm tra role để chuyển hướng
                if user.role == 'Lecturer':
                    return redirect('lecturers:lecturers')  # URL cho giảng viên
                elif user.role == 'Student':
                    return redirect('students:students')  # URL cho sinh viên
            else:
                return HttpResponse('Login Fail')
        else: 
            return render(request, 'accounts/login.html', {'cf': form})
