from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Lecturer, Student

class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'role', 'is_staff', 'is_active')  # Hiển thị trường role
    list_filter = ('role', 'is_staff', 'is_active')  # Lọc người dùng theo role (giảng viên/sinh viên)
    search_fields = ('username', 'email')  # Tìm kiếm theo tên hoặc email

    fieldsets = (
        (None, {'fields': ('username', 'email', 'password')}),
        ('Personal info', {'fields': ('role',)}),  # Hiển thị trường role trong form chỉnh sửa
        ('Permissions', {'fields': ('is_staff', 'is_active')}),
    )
admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(Lecturer)
admin.site.register(Student)

