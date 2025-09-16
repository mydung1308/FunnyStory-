
from openpyxl.styles import Font
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from lecturers.models import ResearchTopic
from .models import Student, StudentRegistration
from django.contrib import messages
from lecturers.models import Evaluation # type: ignore
from .forms import ReportSubmissionForm
from django.utils import timezone
import openpyxl



@login_required
def students(request):
    return render(request, 'students/students.html')

@login_required
def register_topic_list(request):
    topics = ResearchTopic.objects.all()  # Lấy tất cả đề tài nghiên cứu
    return render(request, 'students/register_topic_list.html', {'topics': topics})

@login_required 
def topic_detail(request, topic_code):
    topic = get_object_or_404(ResearchTopic, topic_code=topic_code)
    return render(request, 'students/topic_detail.html', {'topic': topic})

@login_required
def register_for_topic(request, topic_code):
    topic = get_object_or_404(ResearchTopic, topic_code=topic_code)
    # Lấy sinh viên đăng nhập
    try:
        student = Student.objects.get(user=request.user)
    except Student.DoesNotExist:
        messages.error(request, 'Sinh viên không tồn tại!')
        return redirect('students:register_topic_list')
     
     # Kiểm tra nếu đề tài đã đạt số lượng sinh viên tối đa
    registered_students_count = StudentRegistration.objects.filter(topic_code=topic).count()

    if registered_students_count >= topic.student_limit:
        messages.warning(request, 'Đề tài này đã đủ số lượng sinh viên!')
        return redirect('students:register_topic_list')

    # Kiểm tra nếu sinh viên đã đăng ký đề tài này
    if not StudentRegistration.objects.filter(student_code=student, topic_code=topic).exists():
        StudentRegistration.objects.create(student_code=student, topic_code=topic)
        messages.success(request, 'Đăng ký đề tài thành công!')
    else:
        messages.warning(request, 'Bạn đã đăng ký đề tài này rồi!')
    
    return redirect('students:register_topic_list')

def registered_topics(request):
    student = request.user.student  # Get the student object from the logged-in user
    registrations = StudentRegistration.objects.filter(student_code=student)  # lây tất cả  mã sinh viên đã đăng ký

    topics_with_students = {}
    
    for registration in registrations:
        topic = registration.topic_code  # Get the topic related to the student's registration
        other_students = StudentRegistration.objects.filter(topic_code=topic).select_related('student_code') # Get all students who registered for the same topic
        topics_with_students[topic] = other_students # Add the topic and its students to the dictionary
    return render(request, 'students/registered_topics.html', {'registrations': registrations}) # type: ignore


@login_required
def submit_report(request):
    student = request.user.student  # Giả sử người dùng là sinh viên
    if request.method == 'POST':
        form = ReportSubmissionForm(request.POST, request.FILES)
        if form.is_valid():
            evaluation = form.save(commit=False)
            # Check if the student has already submitted a report for this topic
            if Evaluation.objects.filter(topic_code=evaluation.topic_code, student_submission_date__isnull=False).exists():
                messages.error(request, 'Bạn đã nộp báo cáo cho đề tài này rồi.')
            else:
                # Retrieve the specific ResearchTopic instance
                research_topic = ResearchTopic.objects.get(pk=evaluation.topic_code.pk)

                # Check if the current date exceeds the research topic's end date
                if timezone.now().date() > research_topic.end_date:
                    messages.error(request, 'Ngày nộp báo cáo đã vượt quá hạn nộp (ngày kết thúc đề tài).')
                else:
                    evaluation.student_submission_date = timezone.now()  # Lưu ngày nộp
                    evaluation.save()
                    messages.success(request, 'Báo cáo của bạn đã được nộp thành công.')
                    return redirect('students:students')  # Quay lại trang chủ
    else:
        form = ReportSubmissionForm()

    return render(request, 'students/submit_report.html', {'form': form})


@login_required
def view_report(request):
    student = request.user.student  # Assuming user is a student
    evaluations = Evaluation.objects.filter(topic_code__studentregistration__student_code=student)

    return render(request, 'students/view_report.html', {'evaluations': evaluations})



@login_required
def view_report_results(request):
    student = request.user.student  # Lấy thông tin người dùng hiện tại (sinh viên)
    
    # Lấy tất cả các đánh giá của sinh viên hiện tại
    evaluations = Evaluation.objects.filter(
        topic_code__studentregistration__student_code=student).select_related('topic_code') # Lọc theo sinh viên, # Tối ưu hóa truy vấn với ForeignKey

    return render(request, 'students/view_report_results.html', {'evaluations': evaluations})

@login_required
def export_student_info_to_excel(request):
    # Tạo workbook và worksheet
    workbook = openpyxl.Workbook()
    worksheet = workbook.active
    worksheet.title = "Thông tin sinh viên"

    # Thêm tiêu đề vào các cột
    headers = ["Mã sinh viên", "Tên sinh viên", "Số điện thoại", "Email", "Lớp", "Niên khóa","Mã Nhóm","Ngày sinh"]
    worksheet.append(headers)

    # Tạo font màu xanh cho liên kết
    link_font = Font(color="0000FF", underline="single")

    # Lấy dữ liệu từ model Student
    students = Student.objects.all()

    # Thêm dữ liệu vào worksheet
    for student in students:
        # Tạo liên kết cho email
        email_link = f"mailto:{student.student_email}"

        row = [
            student.student_code,
            student.student_name,
            student.student_phone_number,
            student.student_email,
            student.class_code,
            student.academic_year,
            student.group_code,
            student.student_dob.strftime("%Y-%m-%d") if student.student_dob else "",  # Định dạng ngày sinh
            
        ]

        worksheet.append(row)

        # Gán liên kết vào ô email và định dạng font màu xanh
        email_cell = worksheet.cell(row=worksheet.max_row, column=4)  # Cột 4 là cột email
        email_cell.value = student.student_email
        email_cell.hyperlink = email_link
        email_cell.font = link_font

    # Tạo HTTP response để gửi file Excel
    response = HttpResponse(content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    response["Content-Disposition"] = 'attachment; filename="student_info.xlsx"'
    workbook.save(response)
    return response
