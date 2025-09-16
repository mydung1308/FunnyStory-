
from msilib.schema import Font
from django.contrib import messages
from django.shortcuts import render, redirect,get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from .models import Lecturer, ResearchTopic, Evaluation
from .forms import ResearchTopicForm
from django.utils import timezone
from .forms import GradeReportForm
from django.db.models import Q
from django.template.loader import get_template
from xhtml2pdf import pisa
from io import BytesIO
from django.urls import reverse
import openpyxl
from openpyxl.styles import Font
import uuid 
from django.utils.text import slugify
from datetime import datetime
from django.conf import settings
from django.utils.http import urlencode
from openpyxl import Workbook



@login_required
def lecturers(request):
    return render(request, 'lecturers/lecturers.html')

@login_required
def create_research_topic(request):
    if request.method == 'POST':
        form = ResearchTopicForm(request.POST, request.FILES)
        if form.is_valid():
            topic = form.save(commit=False)
            lecturer = Lecturer.objects.get(user=request.user)  # Lấy giảng viên từ tài khoản đăng nhập
            topic.lecturer_code = lecturer.user.lecturer  # Gán mã giảng viên
            topic.created_date = timezone.now()  # type: ignore # Gán ngày tạo

            # Chuyển ngày bắt đầu và kết thúc từ chuỗi trong settings sang đối tượng date
            topic.start_date = datetime.strptime(settings.DEFAULT_START_DATE, "%Y-%m-%d").date()
            topic.end_date = datetime.strptime(settings.DEFAULT_END_DATE, "%Y-%m-%d").date()

            topic.save()
            return redirect('lecturers:lecturers')  # Quay về trang chủ giảng viên sau khi lưu
    else:
        form = ResearchTopicForm()
    return render(request, 'lecturers/create_topic.html', {'form': form})

def view_created_topics(request):
    lecturer = request.user.lecturer  # Lấy thông tin giảng viên đang đăng nhập
    topics = ResearchTopic.objects.filter(lecturer_code=lecturer)  # Lấy tất cả các đề tài giảng viên đã tạo
    return render(request, 'lecturers/view_created_topics.html', {'topics': topics})


@login_required
def grade_report_list(request):
    lecturer = request.user  # Lấy giảng viên hiện tại
    # Lọc các đề tài do giảng viên hiện tại tạo và đã có báo cáo từ sinh viên
    topics = ResearchTopic.objects.filter(
        lecturer_code__user=lecturer,
        evaluation__isnull=False  # Chỉ lấy các đề tài đã có báo cáo trong Evaluation
    ).distinct()  # Đảm bảo không lấy
      
    #topics = ResearchTopic.objects.all()  # Or filter by lecturer if needed
    return render(request, 'lecturers/grade_report_list.html', {'topics': topics})

@login_required
def grade_report_detail(request, topic_code):
    lecturer = request.user 
    # Lấy đề tài nghiên cứu theo mã
    topic = get_object_or_404(ResearchTopic, lecturer_code__user=lecturer, topic_code=topic_code) #lecturer=request.user
    
    # Lấy thông tin Evaluation dựa trên mã đề tài và mã sinh viên
    evaluation = get_object_or_404(Evaluation, topic_code=topic)
   

    # Kiểm tra xem giảng viên đã chấm điểm hay chưa
    if request.method == 'POST':
        form = GradeReportForm(request.POST)  # Lấy dữ liệu từ form
        if form.is_valid():  # Kiểm tra tính hợp lệ của form
            grade = form.cleaned_data['grade']
            comments = form.cleaned_data['comments']
            
            # Cập nhật điểm và bình luận
            evaluation.grade = grade
            evaluation.comments = comments
            evaluation.lecturer_grade_submission = timezone.now()  # Cập nhật ngày chấm điểm
            evaluation.save()
            
            messages.success(request, 'Chấm điểm thành công!')
            return redirect('lecturers:lecturers')  # Quay lại danh sách chấm điểm
    else:
        form = GradeReportForm()

    return render(request, 'lecturers/grade_report_detail.html', {
        'topic': topic,
        'evaluation': evaluation,  # Chuyển evaluation vào context
        'form': form,
    })

@login_required
def view_evaluation_results(request):
    # Kiểm tra nếu user hiện tại có liên kết với model Lecturer

    lecturer = Lecturer.objects.filter(user=request.user).first()
    if not lecturer:
        messages.error(request, "Không tìm thấy thông tin giảng viên.")
        return redirect('lecturers:lecturers')  # Điều chỉnh nếu cần

    #lecturer = request.user  # Lấy giảng viên hiện tại từ tài khoản đã đăng nhập

    # Lấy tất cả các báo cáo đã được giảng viên chấm điểm
    evaluations = Evaluation.objects.filter(topic_code__lecturer_code=lecturer,lecturer_grade_submission__isnull=False).select_related('topic_code').prefetch_related('topic_code__studentregistration_set')

    return render(request, 'lecturers/view_evaluation_results.html', {'evaluations': evaluations})


       
def search_topics(request):
    query = request.GET.get('q')
    if query:
        topics = ResearchTopic.objects.filter(
            Q(topic_name__icontains=query) |
            Q(topic_code__icontains=query) |
            Q(lecturer_code__lecturer_name__icontains=query) 
            
        )
    else:
        topics = ResearchTopic.objects.all()

    return render(request, 'lecturers/search_results.html', {'topics': topics})


def render_to_pdf(template_src, context_dict={}):
    template = get_template(template_src)
    html = template.render(context_dict)
    result = BytesIO()
    pdf = pisa.pisaDocument(BytesIO(html.encode("UTF-8")), result)
    if not pdf.err:
        return HttpResponse(result.getvalue(), content_type='application/pdf')
    return None

def generate_pdf(request):
    lecturer = Lecturer.objects.filter(user=request.user).first()
    if not lecturer:
        messages.error(request, "Không tìm thấy thông tin giảng viên.")
        return redirect('lecturers:lecturers')  # Điều chỉnh nếu cần

   
    # Lấy thông tin cần thiết, ví dụ về các Evaluation
    evaluations = Evaluation.objects.filter(topic_code__lecturer_code=lecturer,lecturer_grade_submission__isnull=False)

    context = {
        'evaluations': evaluations
    }

    # Sử dụng hàm render_to_pdf
    pdf = render_to_pdf('lecturers/report_template.html', context)
    return HttpResponse(pdf, content_type='application/pdf')


@login_required
def export_lecturer_info_to_excel(request):
    # Tạo workbook và worksheet
    workbook = openpyxl.Workbook()
    worksheet = workbook.active
    worksheet.title = "Thông tin giảng viên"

    # Thêm tiêu đề vào các cột
    headers = ["Mã giảng viên", "Tên giảng viên", "Email","Tên ngành" ,"Tên khoa", "Mã khoa", "Ngày sinh"]
    worksheet.append(headers)

    # Tạo font màu xanh cho liên kết
    link_font = Font(color="0000FF", underline="single")

    # Lấy dữ liệu từ model Lecturer
    lecturers = Lecturer.objects.all()

    # Thêm dữ liệu vào worksheet
    for lecturer in lecturers:
         # Tạo liên kết cho email
        email_link = f"mailto:{lecturer.lecturer_email}" # type: ignore


        row = [
            lecturer.lecturer_code,
            lecturer.lecturer_name,
            lecturer.lecturer_email,
            lecturer.major_name,
            lecturer.department_name,  # Giả sử có trường department_name trong model Lecturer
             lecturer.department_code, # Giả sử có trường department_code trong model Lecturer
            lecturer.lecturer_dob.strftime("%Y-%m-%d") if lecturer.lecturer_dob else "",  # Định dạng ngày tháng
        ]
        worksheet.append(row)

        # Gán liên kết vào ô email và định dạng font màu xanh
        email_cell = worksheet.cell(row=worksheet.max_row, column=3)
        email_cell.value = lecturer.lecturer_email # type: ignore
        email_cell.hyperlink = email_link
        email_cell.font = link_font

    # Tạo HTTP response để gửi file Excel
    response = HttpResponse(content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    response["Content-Disposition"] = 'attachment; filename="lecturer_info.xlsx"'
    workbook.save(response)
    return response


@login_required
def export_research_topic_info_to_excel(request):
    # Tạo workbook và worksheet
    workbook = openpyxl.Workbook()
    worksheet = workbook.active
    worksheet.title = "Thông tin đề tài nghiên cứu"

    # Thêm tiêu đề vào các cột
    headers = [
        "Mã đề tài", "Tên đề tài", "Mã giảng viên", "Ngày tạo",
        "Ngày bắt đầu", "Ngày kết thúc", "Số lượng sinh viên", "File đề cương"
    ]
    worksheet.append(headers)

    # Lấy dữ liệu từ model ResearchTopic
    research_topics = ResearchTopic.objects.all()

    # Thêm dữ liệu vào worksheet
    for topic in research_topics:
        # Tạo URL đầy đủ cho file outline nếu nó tồn tại
        outline_link = ""
        if topic.outline_file:
            # Đảm bảo rằng link sẽ chứa đầy đủ domain của server
            outline_link = request.build_absolute_uri(topic.outline_file.url)
            print(outline_link)  # Dòng này sẽ in ra URL đầy đủ để bạn kiểm tra


        # Tạo hàng dữ liệu
        row = [
            str(topic.topic_code),
            topic.topic_name,
            str(topic.lecturer_code),
            topic.created_date.strftime("%Y-%m-%d") if topic.created_date else "",
            topic.start_date.strftime("%Y-%m-%d") if topic.start_date else "",
            topic.end_date.strftime("%Y-%m-%d") if topic.end_date else "",
            topic.student_limit,
            outline_link,
        ]
        worksheet.append(row)

    # Định dạng cột file outline_file dưới dạng link (màu xanh và có thể nhấn vào)
    for row in worksheet.iter_rows(min_row=2, max_row=worksheet.max_row, min_col=8, max_col=8):
        for cell in row:
            if cell.value:  # Kiểm tra nếu có giá trị trong ô (đường dẫn)
                cell.font = Font(color="0000FF", underline="single")  # Font màu xanh và gạch chân
                cell.hyperlink = cell.value  # Đặt link cho ô

    # Tạo HTTP response để gửi file Excel
    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = 'attachment; filename="research_topic_info.xlsx"'
    workbook.save(response)
    return response