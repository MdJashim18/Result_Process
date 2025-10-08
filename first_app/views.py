from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import JsonResponse, HttpResponse
from django.db.models import Q, Avg, Sum, Count
from .models import *
from .forms import *
import json
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
from django.template.loader import render_to_string
from xhtml2pdf import pisa
import io

# Helper functions - এগুলো সবচেয়ে উপরে রাখুন
def is_admin(user):
    return user.role == 'Admin'

def is_exam_committee(user):
    return user.role == 'Exam_Committee' or user.role == 'Admin'

def is_student(user):
    return user.role == 'Student' or user.role == 'Admin'

def is_teacher(user):
    return user.role == 'Teacher' or user.role == 'Admin'

# Authentication Views
@csrf_exempt
def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            # Redirect based on user role
            if user.role == 'Admin':
                return redirect('admin_dashboard')
            elif user.role == 'Exam_Committee':
                return redirect('committee_dashboard')
            elif user.role == 'Student':
                return redirect('student_dashboard')
            elif user.role == 'Teacher':
                return redirect('committee_dashboard')
        else:
            return render(request, 'login.html', {'error': 'Invalid username or password'})
    
    return render(request, 'login.html')

def logout_view(request):
    logout(request)
    return redirect('login')

# Dashboard Views
@login_required
def admin_dashboard(request):
    # Admin dashboard statistics
    total_students = StudentDetails.objects.count()
    total_teachers = TeacherDetails.objects.count()
    total_courses = Course.objects.count()
    total_departments = Department.objects.count()
    
    # Recent activities
    recent_students = StudentDetails.objects.order_by('-created_at')[:5]
    recent_courses = Course.objects.order_by('-created_at')[:5]
    
    context = {
        'total_students': total_students,
        'total_teachers': total_teachers,
        'total_courses': total_courses,
        'total_departments': total_departments,
        'recent_students': recent_students,
        'recent_courses': recent_courses,
    }
    return render(request, 'admin_dashboard.html', context)

@login_required
@user_passes_test(lambda user: user.role in ['Admin', 'Exam_Committee', 'Teacher'])
def committee_dashboard(request):
    # Get current user
    if request.user.role == 'Admin':
        # Admin এর জন্য সব committee assignments show করুন
        committees = ExamCommittee.objects.all()
        courses = Course.objects.all()
        teacher = None
    else:
        # Committee member/Teacher এর জন্য তাদের自己的 assignments
        teacher = get_object_or_404(TeacherDetails, user=request.user)
        committees = ExamCommittee.objects.filter(teacher=teacher)
        courses = Course.objects.filter(teacher=teacher)
    
    context = {
        'teacher': teacher,
        'committees': committees,
        'courses': courses,
        'is_admin': request.user.role == 'Admin'
    }
    return render(request, 'committee_dashboard.html', context)

@login_required
@user_passes_test(lambda user: user.role in ['Admin', 'Student'])
def student_dashboard(request):
    student = None
    results = None
    cgpa = 0
    
    if request.user.role == 'Admin':
        # Admin এর জন্য overall statistics show করুন
        total_students = StudentDetails.objects.count()
        total_courses = Course.objects.count()
        recent_results = StudentSemesterHistory.objects.select_related('student', 'course').order_by('-created_at')[:10]
        
        context = {
            'is_admin': True,
            'total_students': total_students,
            'total_courses': total_courses,
            'recent_results': recent_results,
            'student': None,  # Explicitly set to None for admin
            'cgpa': 0,
            'results': None
        }
    else:
        # Student এর জন্য তাদের自己的 data - handle case where StudentDetails doesn't exist
        try:
            student = StudentDetails.objects.get(user=request.user)
            results = StudentSemesterHistory.objects.filter(student=student).select_related('course')
            
            # Calculate CGPA
            total_credits = 0
            total_grade_points = 0
            
            for result in results:
                if result.grade_point and result.course.credit:
                    total_grade_points += result.grade_point * result.course.credit
                    total_credits += result.course.credit
            
            cgpa = total_grade_points / total_credits if total_credits > 0 else 0
            
            context = {
                'is_admin': False,
                'student': student,
                'results': results,
                'cgpa': round(cgpa, 2),
            }
        except StudentDetails.DoesNotExist:
            # Handle the case where StudentDetails doesn't exist
            messages.error(request, 'Student profile not found. Please contact administrator.')
            context = {
                'is_admin': False,
                'student': None,
                'results': None,
                'cgpa': 0
            }
        except Exception as e:
            messages.error(request, f'Error loading dashboard: {str(e)}')
            context = {
                'is_admin': False,
                'student': None,
                'results': None,
                'cgpa': 0
            }
    
    return render(request, 'student_dashboard.html', context)

# Student CRUD Operations
@login_required
@user_passes_test(lambda user: user.role in ['Admin', 'Exam_Committee'])
def manage_students(request):
    students = StudentDetails.objects.select_related('dept', 'user').all()
    return render(request, 'manage_students.html', {'students': students})

@login_required
@user_passes_test(lambda user: user.role in ['Admin', 'Exam_Committee'])
def add_student(request):
    if request.method == 'POST':
        form = StudentForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                username = form.cleaned_data['registration']
                email = form.cleaned_data['email']
                
                if User.objects.filter(username=username).exists():
                    form.add_error('registration', 'A user with this registration already exists')
                    return render(request, 'add_edit_student.html', {'form': form})
                
                if User.objects.filter(email=email).exists():
                    form.add_error('email', 'A user with this email already exists')
                    return render(request, 'add_edit_student.html', {'form': form})
                
                new_user = User.objects.create_user(
                    username=username,
                    password='defaultpassword123',
                    email=email,
                    role='Student'
                )
                
                student = form.save(commit=False)
                student.user = new_user
                student.save()
                
                messages.success(request, 'Student created successfully!')
                return redirect('manage_students')
                
            except Exception as e:
                messages.error(request, f'Error creating student: {str(e)}')
    else:
        form = StudentForm()
    
    return render(request, 'add_edit_student.html', {'form': form, 'title': 'Add Student'})

@login_required
@user_passes_test(lambda user: user.role in ['Admin', 'Exam_Committee'])
def edit_student(request, student_id):
    student = get_object_or_404(StudentDetails, id=student_id)
    
    if request.method == 'POST':
        form = StudentForm(request.POST, request.FILES, instance=student)
        if form.is_valid():
            try:
                form.save()
                messages.success(request, 'Student updated successfully!')
                return redirect('manage_students')
            except Exception as e:
                messages.error(request, f'Error updating student: {str(e)}')
    else:
        form = StudentForm(instance=student)
    
    return render(request, 'add_edit_student.html', {'form': form, 'title': 'Edit Student'})

@login_required
@user_passes_test(lambda user: user.role in ['Admin', 'Exam_Committee'])
def delete_student(request, student_id):
    student = get_object_or_404(StudentDetails, id=student_id)
    
    if request.method == 'POST':
        try:
            # Delete associated user
            user = student.user
            student.delete()
            user.delete()
            
            messages.success(request, 'Student deleted successfully!')
            return redirect('manage_students')
        except Exception as e:
            messages.error(request, f'Error deleting student: {str(e)}')
    
    return render(request, 'confirm_delete.html', {
        'object': student,
        'object_type': 'Student'
    })

# Teacher CRUD Operations
@login_required
@user_passes_test(is_admin)
def manage_teachers(request):
    teachers = TeacherDetails.objects.select_related('dept', 'user', 'job').all()
    return render(request, 'manage_teachers.html', {'teachers': teachers})

@login_required
@user_passes_test(is_admin)
def add_teacher(request):
    if request.method == 'POST':
        form = TeacherForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                username = form.cleaned_data['registration']
                email = form.cleaned_data['email']
                
                if User.objects.filter(username=username).exists():
                    form.add_error('registration', 'A user with this registration already exists')
                    return render(request, 'add_edit_teacher.html', {'form': form})
                
                if User.objects.filter(email=email).exists():
                    form.add_error('email', 'A user with this email already exists')
                    return render(request, 'add_edit_teacher.html', {'form': form})
                
                new_user = User.objects.create_user(
                    username=username,
                    password='defaultpassword123',
                    email=email,
                    role='Teacher'
                )
                
                teacher = form.save(commit=False)
                teacher.user = new_user
                teacher.save()
                
                messages.success(request, 'Teacher created successfully!')
                return redirect('manage_teachers')
                
            except Exception as e:
                messages.error(request, f'Error creating teacher: {str(e)}')
    else:
        form = TeacherForm()
    
    return render(request, 'add_edit_teacher.html', {'form': form, 'title': 'Add Teacher'})

@login_required
@user_passes_test(is_admin)
def edit_teacher(request, teacher_id):
    teacher = get_object_or_404(TeacherDetails, id=teacher_id)
    
    if request.method == 'POST':
        form = TeacherForm(request.POST, request.FILES, instance=teacher)
        if form.is_valid():
            try:
                form.save()
                messages.success(request, 'Teacher updated successfully!')
                return redirect('manage_teachers')
            except Exception as e:
                messages.error(request, f'Error updating teacher: {str(e)}')
    else:
        form = TeacherForm(instance=teacher)
    
    return render(request, 'add_edit_teacher.html', {'form': form, 'title': 'Edit Teacher'})

@login_required
@user_passes_test(is_admin)
def delete_teacher(request, teacher_id):
    teacher = get_object_or_404(TeacherDetails, id=teacher_id)
    
    if request.method == 'POST':
        try:
            user = teacher.user
            teacher.delete()
            user.delete()
            
            messages.success(request, 'Teacher deleted successfully!')
            return redirect('manage_teachers')
        except Exception as e:
            messages.error(request, f'Error deleting teacher: {str(e)}')
    
    return render(request, 'confirm_delete.html', {
        'object': teacher,
        'object_type': 'Teacher'
    })

# Department CRUD Operations
@login_required
@user_passes_test(is_admin)
def manage_departments(request):
    departments = Department.objects.all()
    return render(request, 'manage_departments.html', {'departments': departments})

@login_required
@user_passes_test(is_admin)
def add_department(request):
    if request.method == 'POST':
        form = DepartmentForm(request.POST)
        if form.is_valid():
            try:
                form.save()
                messages.success(request, 'Department created successfully!')
                return redirect('manage_departments')
            except Exception as e:
                messages.error(request, f'Error creating department: {str(e)}')
    else:
        form = DepartmentForm()
    
    return render(request, 'add_edit_department.html', {'form': form, 'title': 'Add Department'})

@login_required
@user_passes_test(is_admin)
def edit_department(request, dept_id):
    department = get_object_or_404(Department, id=dept_id)
    
    if request.method == 'POST':
        form = DepartmentForm(request.POST, instance=department)
        if form.is_valid():
            try:
                form.save()
                messages.success(request, 'Department updated successfully!')
                return redirect('manage_departments')
            except Exception as e:
                messages.error(request, f'Error updating department: {str(e)}')
    else:
        form = DepartmentForm(instance=department)
    
    return render(request, 'add_edit_department.html', {'form': form, 'title': 'Edit Department'})

@login_required
@user_passes_test(is_admin)
def delete_department(request, dept_id):
    department = get_object_or_404(Department, id=dept_id)
    
    if request.method == 'POST':
        try:
            department.delete()
            messages.success(request, 'Department deleted successfully!')
            return redirect('manage_departments')
        except Exception as e:
            messages.error(request, f'Error deleting department: {str(e)}')
    
    return render(request, 'confirm_delete.html', {
        'object': department,
        'object_type': 'Department'
    })

# Course CRUD Operations
@login_required
@user_passes_test(lambda user: user.role in ['Admin', 'Exam_Committee'])
def manage_courses(request):
    courses = Course.objects.select_related('dept', 'teacher').all()
    return render(request, 'manage_courses.html', {'courses': courses})

@login_required
@user_passes_test(lambda user: user.role in ['Admin', 'Exam_Committee'])
def add_course(request):
    if request.method == 'POST':
        form = CourseForm(request.POST)
        if form.is_valid():
            try:
                form.save()
                messages.success(request, 'Course created successfully!')
                return redirect('manage_courses')
            except Exception as e:
                messages.error(request, f'Error creating course: {str(e)}')
    else:
        form = CourseForm()
    
    return render(request, 'add_edit_course.html', {'form': form, 'title': 'Add Course'})

@login_required
@user_passes_test(lambda user: user.role in ['Admin', 'Exam_Committee'])
def edit_course(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    
    if request.method == 'POST':
        form = CourseForm(request.POST, instance=course)
        if form.is_valid():
            try:
                form.save()
                messages.success(request, 'Course updated successfully!')
                return redirect('manage_courses')
            except Exception as e:
                messages.error(request, f'Error updating course: {str(e)}')
    else:
        form = CourseForm(instance=course)
    
    return render(request, 'add_edit_course.html', {'form': form, 'title': 'Edit Course'})

@login_required
@user_passes_test(lambda user: user.role in ['Admin', 'Exam_Committee'])
def delete_course(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    
    if request.method == 'POST':
        try:
            course.delete()
            messages.success(request, 'Course deleted successfully!')
            return redirect('manage_courses')
        except Exception as e:
            messages.error(request, f'Error deleting course: {str(e)}')
    
    return render(request, 'confirm_delete.html', {
        'object': course,
        'object_type': 'Course'
    })

# Job Category CRUD Operations
@login_required
@user_passes_test(is_admin)
def manage_job_categories(request):
    categories = JobCategory.objects.all()
    return render(request, 'manage_job_categories.html', {'categories': categories})

@login_required
@user_passes_test(is_admin)
def add_job_category(request):
    if request.method == 'POST':
        form = JobCategoryForm(request.POST)
        if form.is_valid():
            try:
                form.save()
                messages.success(request, 'Job Category created successfully!')
                return redirect('manage_job_categories')
            except Exception as e:
                messages.error(request, f'Error creating job category: {str(e)}')
    else:
        form = JobCategoryForm()
    
    return render(request, 'add_edit_job_category.html', {'form': form, 'title': 'Add Job Category'})

@login_required
@user_passes_test(is_admin)
def edit_job_category(request, category_id):
    category = get_object_or_404(JobCategory, id=category_id)
    
    if request.method == 'POST':
        form = JobCategoryForm(request.POST, instance=category)
        if form.is_valid():
            try:
                form.save()
                messages.success(request, 'Job Category updated successfully!')
                return redirect('manage_job_categories')
            except Exception as e:
                messages.error(request, f'Error updating job category: {str(e)}')
    else:
        form = JobCategoryForm(instance=category)
    
    return render(request, 'add_edit_job_category.html', {'form': form, 'title': 'Edit Job Category'})

@login_required
@user_passes_test(is_admin)
def delete_job_category(request, category_id):
    category = get_object_or_404(JobCategory, id=category_id)
    
    if request.method == 'POST':
        try:
            category.delete()
            messages.success(request, 'Job Category deleted successfully!')
            return redirect('manage_job_categories')
        except Exception as e:
            messages.error(request, f'Error deleting job category: {str(e)}')
    
    return render(request, 'confirm_delete.html', {
        'object': category,
        'object_type': 'Job Category'
    })

# Faculty CRUD Operations
@login_required
@user_passes_test(is_admin)
def manage_faculties(request):
    faculties = Faculty.objects.select_related('dept').all()
    return render(request, 'manage_faculties.html', {'faculties': faculties})

@login_required
@user_passes_test(is_admin)
def add_faculty(request):
    if request.method == 'POST':
        form = FacultyForm(request.POST)
        if form.is_valid():
            try:
                form.save()
                messages.success(request, 'Faculty created successfully!')
                return redirect('manage_faculties')
            except Exception as e:
                messages.error(request, f'Error creating faculty: {str(e)}')
    else:
        form = FacultyForm()
    
    return render(request, 'add_edit_faculty.html', {'form': form, 'title': 'Add Faculty'})

@login_required
@user_passes_test(is_admin)
def edit_faculty(request, faculty_id):
    faculty = get_object_or_404(Faculty, id=faculty_id)
    
    if request.method == 'POST':
        form = FacultyForm(request.POST, instance=faculty)
        if form.is_valid():
            try:
                form.save()
                messages.success(request, 'Faculty updated successfully!')
                return redirect('manage_faculties')
            except Exception as e:
                messages.error(request, f'Error updating faculty: {str(e)}')
    else:
        form = FacultyForm(instance=faculty)
    
    return render(request, 'add_edit_faculty.html', {'form': form, 'title': 'Edit Faculty'})

@login_required
@user_passes_test(is_admin)
def delete_faculty(request, faculty_id):
    faculty = get_object_or_404(Faculty, id=faculty_id)
    
    if request.method == 'POST':
        try:
            faculty.delete()
            messages.success(request, 'Faculty deleted successfully!')
            return redirect('manage_faculties')
        except Exception as e:
            messages.error(request, f'Error deleting faculty: {str(e)}')
    
    return render(request, 'confirm_delete.html', {
        'object': faculty,
        'object_type': 'Faculty'
    })

# Exam Committee CRUD Operations
@login_required
@user_passes_test(is_admin)
def manage_exam_committees(request):
    committees = ExamCommittee.objects.select_related('teacher', 'dept').all()
    return render(request, 'manage_exam_committees.html', {'committees': committees})

@login_required
@user_passes_test(is_admin)
def add_exam_committee(request):
    if request.method == 'POST':
        form = ExamCommitteeForm(request.POST)
        if form.is_valid():
            try:
                form.save()
                messages.success(request, 'Exam Committee created successfully!')
                return redirect('manage_exam_committees')
            except Exception as e:
                messages.error(request, f'Error creating exam committee: {str(e)}')
    else:
        form = ExamCommitteeForm()
    
    return render(request, 'add_edit_exam_committee.html', {'form': form, 'title': 'Add Exam Committee'})

@login_required
@user_passes_test(is_admin)
def edit_exam_committee(request, committee_id):
    committee = get_object_or_404(ExamCommittee, id=committee_id)
    
    if request.method == 'POST':
        form = ExamCommitteeForm(request.POST, instance=committee)
        if form.is_valid():
            try:
                form.save()
                messages.success(request, 'Exam Committee updated successfully!')
                return redirect('manage_exam_committees')
            except Exception as e:
                messages.error(request, f'Error updating exam committee: {str(e)}')
    else:
        form = ExamCommitteeForm(instance=committee)
    
    return render(request, 'add_edit_exam_committee.html', {'form': form, 'title': 'Edit Exam Committee'})

@login_required
@user_passes_test(is_admin)
def delete_exam_committee(request, committee_id):
    committee = get_object_or_404(ExamCommittee, id=committee_id)
    
    if request.method == 'POST':
        try:
            committee.delete()
            messages.success(request, 'Exam Committee deleted successfully!')
            return redirect('manage_exam_committees')
        except Exception as e:
            messages.error(request, f'Error deleting exam committee: {str(e)}')
    
    return render(request, 'confirm_delete.html', {
        'object': committee,
        'object_type': 'Exam Committee'
    })

# Class Room CRUD Operations
@login_required
@user_passes_test(is_admin)
def manage_classrooms(request):
    classrooms = ClassRoom.objects.all()
    return render(request, 'manage_classrooms.html', {'classrooms': classrooms})

@login_required
@user_passes_test(is_admin)
def add_classroom(request):
    if request.method == 'POST':
        form = ClassRoomForm(request.POST)
        if form.is_valid():
            try:
                form.save()
                messages.success(request, 'Class Room created successfully!')
                return redirect('manage_classrooms')
            except Exception as e:
                messages.error(request, f'Error creating class room: {str(e)}')
    else:
        form = ClassRoomForm()
    
    return render(request, 'add_edit_classroom.html', {'form': form, 'title': 'Add Class Room'})

@login_required
@user_passes_test(is_admin)
def edit_classroom(request, room_id):
    classroom = get_object_or_404(ClassRoom, room_id=room_id)
    
    if request.method == 'POST':
        form = ClassRoomForm(request.POST, instance=classroom)
        if form.is_valid():
            try:
                form.save()
                messages.success(request, 'Class Room updated successfully!')
                return redirect('manage_classrooms')
            except Exception as e:
                messages.error(request, f'Error updating class room: {str(e)}')
    else:
        form = ClassRoomForm(instance=classroom)
    
    return render(request, 'add_edit_classroom.html', {'form': form, 'title': 'Edit Class Room'})

@login_required
@user_passes_test(is_admin)
def delete_classroom(request, room_id):
    classroom = get_object_or_404(ClassRoom, room_id=room_id)
    
    if request.method == 'POST':
        try:
            classroom.delete()
            messages.success(request, 'Class Room deleted successfully!')
            return redirect('manage_classrooms')
        except Exception as e:
            messages.error(request, f'Error deleting class room: {str(e)}')
    
    return render(request, 'confirm_delete.html', {
        'object': classroom,
        'object_type': 'Class Room'
    })

# Exam CRUD Operations
@login_required
@user_passes_test(is_admin)
def manage_exams(request):
    exams = Exam.objects.all()
    return render(request, 'manage_exams.html', {'exams': exams})

@login_required
@user_passes_test(is_admin)
def add_exam(request):
    if request.method == 'POST':
        form = ExamForm(request.POST)
        if form.is_valid():
            try:
                form.save()
                messages.success(request, 'Exam created successfully!')
                return redirect('manage_exams')
            except Exception as e:
                messages.error(request, f'Error creating exam: {str(e)}')
    else:
        form = ExamForm()
    
    return render(request, 'add_edit_exam.html', {'form': form, 'title': 'Add Exam'})

@login_required
@user_passes_test(is_admin)
def edit_exam(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id)
    
    if request.method == 'POST':
        form = ExamForm(request.POST, instance=exam)
        if form.is_valid():
            try:
                form.save()
                messages.success(request, 'Exam updated successfully!')
                return redirect('manage_exams')
            except Exception as e:
                messages.error(request, f'Error updating exam: {str(e)}')
    else:
        form = ExamForm(instance=exam)
    
    return render(request, 'add_edit_exam.html', {'form': form, 'title': 'Edit Exam'})

@login_required
@user_passes_test(is_admin)
def delete_exam(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id)
    
    if request.method == 'POST':
        try:
            exam.delete()
            messages.success(request, 'Exam deleted successfully!')
            return redirect('manage_exams')
        except Exception as e:
            messages.error(request, f'Error deleting exam: {str(e)}')
    
    return render(request, 'confirm_delete.html', {
        'object': exam,
        'object_type': 'Exam'
    })

# Exam Schedule CRUD Operations
@login_required
@user_passes_test(is_admin)
def manage_exam_schedules(request):
    schedules = ExamSchedule.objects.select_related('course', 'exam', 'room').all()
    return render(request, 'manage_exam_schedules.html', {'schedules': schedules})

@login_required
@user_passes_test(is_admin)
def add_exam_schedule(request):
    if request.method == 'POST':
        form = ExamScheduleForm(request.POST)
        if form.is_valid():
            try:
                form.save()
                messages.success(request, 'Exam Schedule created successfully!')
                return redirect('manage_exam_schedules')
            except Exception as e:
                messages.error(request, f'Error creating exam schedule: {str(e)}')
    else:
        form = ExamScheduleForm()
    
    return render(request, 'add_edit_exam_schedule.html', {'form': form, 'title': 'Add Exam Schedule'})

@login_required
@user_passes_test(is_admin)
def edit_exam_schedule(request, schedule_id):
    schedule = get_object_or_404(ExamSchedule, id=schedule_id)
    
    if request.method == 'POST':
        form = ExamScheduleForm(request.POST, instance=schedule)
        if form.is_valid():
            try:
                form.save()
                messages.success(request, 'Exam Schedule updated successfully!')
                return redirect('manage_exam_schedules')
            except Exception as e:
                messages.error(request, f'Error updating exam schedule: {str(e)}')
    else:
        form = ExamScheduleForm(instance=schedule)
    
    return render(request, 'add_edit_exam_schedule.html', {'form': form, 'title': 'Edit Exam Schedule'})

@login_required
@user_passes_test(is_admin)
def delete_exam_schedule(request, schedule_id):
    schedule = get_object_or_404(ExamSchedule, id=schedule_id)
    
    if request.method == 'POST':
        try:
            schedule.delete()
            messages.success(request, 'Exam Schedule deleted successfully!')
            return redirect('manage_exam_schedules')
        except Exception as e:
            messages.error(request, f'Error deleting exam schedule: {str(e)}')
    
    return render(request, 'confirm_delete.html', {
        'object': schedule,
        'object_type': 'Exam Schedule'
    })

# Grade Scale CRUD Operations
@login_required
@user_passes_test(is_admin)
def manage_grade_scales(request):
    grade_scales = GradeScale.objects.all()
    return render(request, 'manage_grade_scales.html', {'grade_scales': grade_scales})

@login_required
@user_passes_test(is_admin)
def add_grade_scale(request):
    if request.method == 'POST':
        form = GradeScaleForm(request.POST)
        if form.is_valid():
            try:
                form.save()
                messages.success(request, 'Grade Scale created successfully!')
                return redirect('manage_grade_scales')
            except Exception as e:
                messages.error(request, f'Error creating grade scale: {str(e)}')
    else:
        form = GradeScaleForm()
    
    return render(request, 'add_edit_grade_scale.html', {'form': form, 'title': 'Add Grade Scale'})

@login_required
@user_passes_test(is_admin)
def edit_grade_scale(request, scale_id):
    grade_scale = get_object_or_404(GradeScale, id=scale_id)
    
    if request.method == 'POST':
        form = GradeScaleForm(request.POST, instance=grade_scale)
        if form.is_valid():
            try:
                form.save()
                messages.success(request, 'Grade Scale updated successfully!')
                return redirect('manage_grade_scales')
            except Exception as e:
                messages.error(request, f'Error updating grade scale: {str(e)}')
    else:
        form = GradeScaleForm(instance=grade_scale)
    
    return render(request, 'add_edit_grade_scale.html', {'form': form, 'title': 'Edit Grade Scale'})

@login_required
@user_passes_test(is_admin)
def delete_grade_scale(request, scale_id):
    grade_scale = get_object_or_404(GradeScale, id=scale_id)
    
    if request.method == 'POST':
        try:
            grade_scale.delete()
            messages.success(request, 'Grade Scale deleted successfully!')
            return redirect('manage_grade_scales')
        except Exception as e:
            messages.error(request, f'Error deleting grade scale: {str(e)}')
    
    return render(request, 'confirm_delete.html', {
        'object': grade_scale,
        'object_type': 'Grade Scale'
    })

# Marks Management Views
@login_required
@user_passes_test(lambda user: user.role in ['Admin', 'Exam_Committee', 'Teacher'])
def manage_marks(request):
    if request.user.role == 'Admin':
        # Admin এর জন্য সব courses show করুন
        courses = Course.objects.select_related('dept', 'teacher').all()
    else:
        # Committee/Teacher এর জন্য তাদের自己的 courses
        teacher = get_object_or_404(TeacherDetails, user=request.user)
        courses = Course.objects.filter(teacher=teacher).select_related('dept')
    
    context = {
        'courses': courses,
        'is_admin': request.user.role == 'Admin'
    }
    return render(request, 'manage_marks.html', context)

@login_required
@user_passes_test(lambda user: user.role in ['Admin', 'Exam_Committee', 'Teacher'])
def enter_marks(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    
    if request.method == 'POST':
        try:
            students = StudentDetails.objects.filter(dept=course.dept)
            
            for student in students:
                if course.course_type == 'Theory':
                    theory_marks, created = TheoryMarks.objects.get_or_create(
                        student=student,
                        course=course,
                        semester=course.semester,
                        year=course.year
                    )
                    
                    # Update marks from form data
                    theory_marks.mid_1_marks = request.POST.get(f'mid1_{student.id}', 0) or 0
                    theory_marks.mid_2_marks = request.POST.get(f'mid2_{student.id}', 0) or 0
                    theory_marks.attendance_marks = request.POST.get(f'attendance_{student.id}', 0) or 0
                    theory_marks.viva_quiz_marks = request.POST.get(f'viva_{student.id}', 0) or 0
                    theory_marks.first_evaluation = request.POST.get(f'eval1_{student.id}', 0) or 0
                    theory_marks.second_evaluation = request.POST.get(f'eval2_{student.id}', 0) or 0
                    theory_marks.third_evaluation = request.POST.get(f'eval3_{student.id}', 0) or 0
                    
                    theory_marks.save()
                    
                else:  # Lab course
                    lab_marks, created = LabMarks.objects.get_or_create(
                        student=student,
                        course=course,
                        semester=course.semester,
                        year=course.year
                    )
                    
                    # Update marks from form data
                    lab_marks.attendance_marks = request.POST.get(f'attendance_{student.id}', 0) or 0
                    lab_marks.viva_quiz_marks = request.POST.get(f'viva_{student.id}', 0) or 0
                    lab_marks.reports_marks = request.POST.get(f'reports_{student.id}', 0) or 0
                    
                    lab_marks.save()
            
            messages.success(request, 'Marks saved successfully!')
            return redirect('manage_marks')
            
        except Exception as e:
            messages.error(request, f'Error saving marks: {str(e)}')
    
    else:
        # Get students for this course's department
        students = StudentDetails.objects.filter(dept=course.dept).select_related('user')
        
        # Prepare marks data
        marks_data = []
        for student in students:
            if course.course_type == 'Theory':
                marks, created = TheoryMarks.objects.get_or_create(
                    student=student,
                    course=course,
                    defaults={
                        'semester': course.semester,
                        'year': course.year
                    }
                )
            else:
                marks, created = LabMarks.objects.get_or_create(
                    student=student,
                    course=course,
                    defaults={
                        'semester': course.semester,
                        'year': course.year
                    }
                )
            
            marks_data.append({
                'student': student,
                'marks': marks
            })
        
        context = {
            'course': course,
            'marks_data': marks_data,
        }
        return render(request, 'enter_marks.html', context)

# Result Views
@login_required
@user_passes_test(lambda user: user.role in ['Admin', 'Student'])
def view_results(request):
    # Check if admin is viewing specific student's results
    student_id = request.GET.get('student_id')
    
    if request.user.role == 'Admin' and student_id:
        # Admin viewing specific student's results
        student = get_object_or_404(StudentDetails, id=student_id)
        results = StudentSemesterHistory.objects.filter(student=student).select_related('course')
        is_admin_view = True
    elif request.user.role == 'Admin':
        # Admin viewing all students list
        students = StudentDetails.objects.select_related('dept', 'user').all()
        return render(request, 'admin_view_results.html', {'students': students})
    else:
        # Student viewing their own results
        student = get_object_or_404(StudentDetails, user=request.user)
        results = StudentSemesterHistory.objects.filter(student=student).select_related('course')
        is_admin_view = False
    
    # Group results by semester
    semesters = {}
    for result in results:
        semester_key = f"{result.semester}-{result.year}"
        if semester_key not in semesters:
            semesters[semester_key] = {
                'semester': result.semester,
                'year': result.year,
                'results': [],
                'total_credits': 0,
                'total_grade_points': 0
            }
        
        semesters[semester_key]['results'].append(result)
        if result.grade_point and result.course.credit:
            semesters[semester_key]['total_grade_points'] += result.grade_point * result.course.credit
            semesters[semester_key]['total_credits'] += result.course.credit
    
    # Calculate SGPA for each semester
    for semester_key in semesters:
        if semesters[semester_key]['total_credits'] > 0:
            semesters[semester_key]['sgpa'] = semesters[semester_key]['total_grade_points'] / semesters[semester_key]['total_credits']
        else:
            semesters[semester_key]['sgpa'] = 0
    
    context = {
        'student': student,
        'semesters': semesters,
        'is_admin_view': is_admin_view
    }
    return render(request, 'view_results.html', context)

# API Views
@login_required
def get_students_by_dept(request, dept_id):
    students = StudentDetails.objects.filter(dept_id=dept_id)
    data = [{'id': s.id, 'name': s.name, 'registration': s.registration} for s in students]
    return JsonResponse(data, safe=False)

@login_required
def get_courses_by_dept(request, dept_id):
    courses = Course.objects.filter(dept_id=dept_id)
    data = [{'id': c.id, 'name': c.course_name} for c in courses]
    return JsonResponse(data, safe=False)

# Home page
def home(request):
    if request.user.is_authenticated:
        if request.user.role == 'Admin':
            return redirect('admin_dashboard')
        elif request.user.role == 'Exam_Committee':
            return redirect('committee_dashboard')
        elif request.user.role == 'Student':
            return redirect('student_dashboard')
        elif request.user.role == 'Teacher':
            return redirect('committee_dashboard')
    
    return redirect('login')

# Additional utility views
@login_required
@user_passes_test(is_admin)
def student_detail(request, student_id):
    student = get_object_or_404(StudentDetails, id=student_id)
    results = StudentSemesterHistory.objects.filter(student=student).select_related('course')
    
    context = {
        'student': student,
        'results': results
    }
    return render(request, 'student_detail.html', context)

@login_required
@user_passes_test(is_admin)
def course_detail(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    students = StudentDetails.objects.filter(dept=course.dept)
    
    context = {
        'course': course,
        'students': students
    }
    return render(request, 'course_detail.html', context)




# views.py - Result Management Views

@login_required
@user_passes_test(is_admin)
def manage_student_results(request):
    # শুধুমাত্র student list দেখাবে
    students = StudentDetails.objects.all()
    return render(request, 'select_student_results.html', {'students': students})

@login_required
@user_passes_test(is_admin)
def manage_student_results_view(request, student_id):
    # নির্দিষ্ট student এর results দেখাবে
    student = get_object_or_404(StudentDetails, id=student_id)
    results = StudentSemesterHistory.objects.filter(student=student)
    
    # Group results by semester
    semesters = {}
    total_credits_all = 0
    total_grade_points_all = 0
    
    for result in results:
        semester_key = f"Semester {result.semester} - {result.year}"
        if semester_key not in semesters:
            semesters[semester_key] = {
                'semester': result.semester,
                'year': result.year,
                'results': [],
                'total_credits': 0,
                'total_grade_points': 0
            }
        semesters[semester_key]['results'].append(result)
        if result.grade_point and result.course.credit:
            semesters[semester_key]['total_grade_points'] += result.grade_point * result.course.credit
            semesters[semester_key]['total_credits'] += result.course.credit
            
            # For overall CGPA
            total_grade_points_all += result.grade_point * result.course.credit
            total_credits_all += result.course.credit
    
    # Calculate SGPA for each semester
    for semester_key, semester_data in semesters.items():
        if semester_data['total_credits'] > 0:
            semester_data['sgpa'] = semester_data['total_grade_points'] / semester_data['total_credits']
        else:
            semester_data['sgpa'] = 0
    
    # Calculate overall CGPA
    cgpa = total_grade_points_all / total_credits_all if total_credits_all > 0 else 0
    
    # Debug information
    from first_app.models import GradeScale
    grade_scale_count = GradeScale.objects.count()
    
    context = {
        'student': student,
        'semesters': semesters,
        'cgpa': round(cgpa, 2),
        'total_credits': total_credits_all,
        'total_results': results.count(),
        'grade_scale_count': grade_scale_count,
        'debug': True  # Set to False in production
    }
    return render(request, 'manage_student_results.html', context)

@login_required
@user_passes_test(is_admin)
def add_student_result(request, student_id):
    student = get_object_or_404(StudentDetails, id=student_id)
    
    if request.method == 'POST':
        course_id = request.POST.get('course')
        semester = request.POST.get('semester')
        year = request.POST.get('year')
        grade_point = request.POST.get('grade_point')
        
        course = get_object_or_404(Course, id=course_id)
        
        # Create or update result
        result, created = StudentSemesterHistory.objects.get_or_create(
            student=student,
            course=course,
            semester=semester,
            year=year,
            defaults={'grade_point': grade_point}
        )
        
        if not created:
            result.grade_point = grade_point
            result.save()
        
        messages.success(request, 'Result added successfully!')
        return redirect('manage_student_results_view', student_id=student_id)
    
    # Get available courses for student's department
    courses = Course.objects.filter(dept=student.dept)
    current_year = timezone.now().year
    
    context = {
        'student': student,
        'courses': courses,
        'current_year': current_year
    }
    return render(request, 'add_student_result.html', context)

@login_required
@user_passes_test(is_admin)
def edit_student_result(request, result_id):
    result = get_object_or_404(StudentSemesterHistory, id=result_id)
    
    if request.method == 'POST':
        result.grade_point = request.POST.get('grade_point')
        result.save()
        
        messages.success(request, 'Result updated successfully!')
        # এখানে manage_student_results_view এ redirect করুন
        return redirect('manage_student_results_view', student_id=result.student.id)
    
    context = {
        'result': result
    }
    return render(request, 'edit_student_result.html', context)

@login_required
@user_passes_test(is_admin)
def delete_student_result(request, result_id):
    result = get_object_or_404(StudentSemesterHistory, id=result_id)
    student_id = result.student.id
    
    if request.method == 'POST':
        result.delete()
        messages.success(request, 'Result deleted successfully!')
        # এখানে manage_student_results_view এ redirect করুন
        return redirect('manage_student_results_view', student_id=student_id)
    
    return render(request, 'confirm_delete.html', {
        'object': result,
        'object_type': 'Result'
    })



@login_required
@user_passes_test(is_admin)
def generate_result_pdf(request, student_id, semester=None, year=None):
    student = get_object_or_404(StudentDetails, id=student_id)
    
    if semester and year:
        results = StudentSemesterHistory.objects.filter(
            student=student, semester=semester, year=year
        ).select_related('course')
        
        # Calculate semester GPA
        total_credits = 0
        total_grade_points = 0
        
        for result in results:
            if result.grade_point and result.course.credit:
                total_grade_points += result.grade_point * result.course.credit
                total_credits += result.course.credit
        
        sgpa = total_grade_points / total_credits if total_credits > 0 else 0
        
        context = {
            'student': student,
            'results': results,
            'semester': semester,
            'year': year,
            'sgpa': round(sgpa, 2),
            'total_credits': total_credits
        }
        filename = f"result_semester_{semester}_{year}.pdf"
    else:
        results = StudentSemesterHistory.objects.filter(student=student).select_related('course')
        
        # Calculate CGPA
        total_credits = 0
        total_grade_points = 0
        
        for result in results:
            if result.grade_point and result.course.credit:
                total_grade_points += result.grade_point * result.course.credit
                total_credits += result.course.credit
        
        cgpa = total_grade_points / total_credits if total_credits > 0 else 0
        
        context = {
            'student': student,
            'results': results,
            'cgpa': round(cgpa, 2),
            'total_credits': total_credits
        }
        filename = f"complete_transcript.pdf"
    
    # Render HTML template
    html_string = render_to_string('result_pdf_template.html', context)
    
    # Create PDF
    result = io.BytesIO()
    pdf = pisa.pisaDocument(io.BytesIO(html_string.encode("UTF-8")), result)
    
    if not pdf.err:
        response = HttpResponse(result.getvalue(), content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response
    
    return HttpResponse('Error generating PDF', status=400)


# Semester-wise Result View
@login_required
@user_passes_test(is_admin)
def semester_results(request, student_id, semester, year):
    student = get_object_or_404(StudentDetails, id=student_id)
    results = StudentSemesterHistory.objects.filter(
        student=student, 
        semester=semester, 
        year=year
    ).select_related('course')
    
    # Calculate semester GPA
    total_credits = 0
    total_grade_points = 0
    
    for result in results:
        if result.grade_point and result.course.credit:
            total_grade_points += result.grade_point * result.course.credit
            total_credits += result.course.credit
    
    sgpa = total_grade_points / total_credits if total_credits > 0 else 0
    
    context = {
        'student': student,
        'results': results,
        'semester': semester,
        'year': year,
        'sgpa': round(sgpa, 2),
        'total_credits': total_credits
    }
    return render(request, 'semester_results.html', context)

# Course-wise Marks Detail View
@login_required
@user_passes_test(is_admin)
def course_marks_detail(request, student_id, course_id, semester, year):
    student = get_object_or_404(StudentDetails, id=student_id)
    course = get_object_or_404(Course, id=course_id)
    
    try:
        # Get marks based on course type
        if course.course_type == 'Theory':
            marks = TheoryMarks.objects.get(
                student=student, 
                course=course, 
                semester=semester, 
                year=year
            )
        else:
            marks = LabMarks.objects.get(
                student=student,
                course=course,
                semester=semester,
                year=year
            )
    except (TheoryMarks.DoesNotExist, LabMarks.DoesNotExist):
        # If marks don't exist, show the template with the "not found" message
        context = {
            'student': student,
            'course': course,
            'marks': None,
            'semester': semester,
            'year': year
        }
        return render(request, 'course_marks_detail.html', context)
    
    context = {
        'student': student,
        'course': course,
        'marks': marks,
        'semester': semester,
        'year': year
    }
    return render(request, 'course_marks_detail.html', context)

# Update Course Marks
@login_required
@user_passes_test(is_admin)
def update_course_marks(request, student_id, course_id, semester, year):
    student = get_object_or_404(StudentDetails, id=student_id)
    course = get_object_or_404(Course, id=course_id)
    
    # Get or create marks based on course type
    if course.course_type == 'Theory':
        marks, created = TheoryMarks.objects.get_or_create(
            student=student,
            course=course,
            semester=semester,
            year=year,
            defaults={
                'mid_1_marks': 0,
                'mid_2_marks': 0,
                'attendance_marks': 0,
                'viva_quiz_marks': 0,
                'first_evaluation': 0,
                'second_evaluation': 0,
                'third_evaluation': 0
            }
        )
    else:
        marks, created = LabMarks.objects.get_or_create(
            student=student,
            course=course,
            semester=semester,
            year=year,
            defaults={
                'attendance_marks': 0,
                'viva_quiz_marks': 0,
                'reports_marks': 0
            }
        )
    
    if request.method == 'POST':
        try:
            if course.course_type == 'Theory':
                marks.mid_1_marks = float(request.POST.get('mid_1_marks', 0)) or 0
                marks.mid_2_marks = float(request.POST.get('mid_2_marks', 0)) or 0
                marks.attendance_marks = float(request.POST.get('attendance_marks', 0)) or 0
                marks.viva_quiz_marks = float(request.POST.get('viva_quiz_marks', 0)) or 0
                marks.first_evaluation = float(request.POST.get('first_evaluation', 0)) or 0
                marks.second_evaluation = float(request.POST.get('second_evaluation', 0)) or 0
                marks.third_evaluation = float(request.POST.get('third_evaluation', 0)) or 0
            else:
                marks.attendance_marks = float(request.POST.get('attendance_marks', 0)) or 0
                marks.viva_quiz_marks = float(request.POST.get('viva_quiz_marks', 0)) or 0
                marks.reports_marks = float(request.POST.get('reports_marks', 0)) or 0
            
            marks.save()
            
            # Update or create StudentSemesterHistory with calculated grade point
            grade_point = marks.calculate_grade_point()
            student_history, created = StudentSemesterHistory.objects.get_or_create(
                student=student,
                course=course,
                semester=semester,
                year=year,
                defaults={'grade_point': grade_point}
            )
            
            if not created:
                student_history.grade_point = grade_point
                student_history.save()
            
            messages.success(request, 'Marks updated successfully!')
            return redirect('course_marks_detail', student_id=student_id, course_id=course_id, semester=semester, year=year)
            
        except Exception as e:
            messages.error(request, f'Error updating marks: {str(e)}')
    
    context = {
        'student': student,
        'course': course,
        'marks': marks,
        'semester': semester,
        'year': year,
        'created': created
    }
    return render(request, 'update_course_marks.html', context)