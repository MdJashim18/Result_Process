from django.urls import path
from . import views

urlpatterns = [
    # Authentication
    path('', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Dashboards
    path('dashboard/admin/', views.admin_dashboard, name='admin_dashboard'),
    path('dashboard/committee/', views.committee_dashboard, name='committee_dashboard'),
    path('dashboard/student/', views.student_dashboard, name='student_dashboard'),
    
    # Student Management
    path('admin/students/', views.manage_students, name='manage_students'),
    path('admin/students/add/', views.add_student, name='add_student'),
    path('admin/students/edit/<int:student_id>/', views.edit_student, name='edit_student'),
    path('admin/students/delete/<int:student_id>/', views.delete_student, name='delete_student'),
    
    # Teacher Management
    path('admin/teachers/', views.manage_teachers, name='manage_teachers'),
    path('admin/teachers/add/', views.add_teacher, name='add_teacher'),
    path('admin/teachers/edit/<int:teacher_id>/', views.edit_teacher, name='edit_teacher'),
    path('admin/teachers/delete/<int:teacher_id>/', views.delete_teacher, name='delete_teacher'),
    
    # Department Management
    path('admin/departments/', views.manage_departments, name='manage_departments'),
    path('admin/departments/add/', views.add_department, name='add_department'),
    path('admin/departments/edit/<int:dept_id>/', views.edit_department, name='edit_department'),
    path('admin/departments/delete/<int:dept_id>/', views.delete_department, name='delete_department'),
    
    # Course Management
    path('admin/courses/', views.manage_courses, name='manage_courses'),
    path('admin/courses/add/', views.add_course, name='add_course'),
    path('admin/courses/edit/<int:course_id>/', views.edit_course, name='edit_course'),
    path('admin/courses/delete/<int:course_id>/', views.delete_course, name='delete_course'),
    
    # Job Category Management
    path('admin/job-categories/', views.manage_job_categories, name='manage_job_categories'),
    path('admin/job-categories/add/', views.add_job_category, name='add_job_category'),
    path('admin/job-categories/edit/<int:category_id>/', views.edit_job_category, name='edit_job_category'),
    path('admin/job-categories/delete/<int:category_id>/', views.delete_job_category, name='delete_job_category'),
    
    # Faculty Management
    path('admin/faculties/', views.manage_faculties, name='manage_faculties'),
    path('admin/faculties/add/', views.add_faculty, name='add_faculty'),
    path('admin/faculties/edit/<int:faculty_id>/', views.edit_faculty, name='edit_faculty'),
    path('admin/faculties/delete/<int:faculty_id>/', views.delete_faculty, name='delete_faculty'),
    
    # Exam Committee Management
    path('admin/exam-committees/', views.manage_exam_committees, name='manage_exam_committees'),
    path('admin/exam-committees/add/', views.add_exam_committee, name='add_exam_committee'),
    path('admin/exam-committees/edit/<int:committee_id>/', views.edit_exam_committee, name='edit_exam_committee'),
    path('admin/exam-committees/delete/<int:committee_id>/', views.delete_exam_committee, name='delete_exam_committee'),
    
    # Class Room Management
    path('admin/classrooms/', views.manage_classrooms, name='manage_classrooms'),
    path('admin/classrooms/add/', views.add_classroom, name='add_classroom'),
    path('admin/classrooms/edit/<int:room_id>/', views.edit_classroom, name='edit_classroom'),
    path('admin/classrooms/delete/<int:room_id>/', views.delete_classroom, name='delete_classroom'),
    
    # Exam Management
    path('admin/exams/', views.manage_exams, name='manage_exams'),
    path('admin/exams/add/', views.add_exam, name='add_exam'),
    path('admin/exams/edit/<int:exam_id>/', views.edit_exam, name='edit_exam'),
    path('admin/exams/delete/<int:exam_id>/', views.delete_exam, name='delete_exam'),
    
    # Exam Schedule Management
    path('admin/exam-schedules/', views.manage_exam_schedules, name='manage_exam_schedules'),
    path('admin/exam-schedules/add/', views.add_exam_schedule, name='add_exam_schedule'),
    path('admin/exam-schedules/edit/<int:schedule_id>/', views.edit_exam_schedule, name='edit_exam_schedule'),
    path('admin/exam-schedules/delete/<int:schedule_id>/', views.delete_exam_schedule, name='delete_exam_schedule'),
    
    # Grade Scale Management
    path('admin/grade-scales/', views.manage_grade_scales, name='manage_grade_scales'),
    path('admin/grade-scales/add/', views.add_grade_scale, name='add_grade_scale'),
    path('admin/grade-scales/edit/<int:scale_id>/', views.edit_grade_scale, name='edit_grade_scale'),
    path('admin/grade-scales/delete/<int:scale_id>/', views.delete_grade_scale, name='delete_grade_scale'),
    
    # Marks Management
    path('committee/marks/', views.manage_marks, name='manage_marks'),
    path('committee/marks/enter/<int:course_id>/', views.enter_marks, name='enter_marks'),
    
    # Results
    path('student/results/', views.view_results, name='view_results'),
    
    # API Endpoints
    path('api/students/<int:dept_id>/', views.get_students_by_dept, name='get_students_by_dept'),
    path('api/courses/<int:dept_id>/', views.get_courses_by_dept, name='get_courses_by_dept'),
    
    # Additional views
    path('admin/student/<int:student_id>/', views.student_detail, name='student_detail'),
    path('admin/course/<int:course_id>/', views.course_detail, name='course_detail'),

    # Result Management URLs (consistent pattern)
    path('admin/student-results/', views.manage_student_results, name='manage_student_results'),
    path('admin/student-results/student/<int:student_id>/', views.manage_student_results_view, name='manage_student_results_view'),
    path('admin/student-results/student/<int:student_id>/add/', views.add_student_result, name='add_student_result'),
    path('admin/student-results/student/<int:student_id>/semester/<int:semester>/year/<int:year>/', 
         views.semester_results, name='semester_results'),
    path('admin/student-results/student/<int:student_id>/course/<int:course_id>/semester/<int:semester>/year/<int:year>/', 
         views.course_marks_detail, name='course_marks_detail'),
    path('admin/student-results/student/<int:student_id>/course/<int:course_id>/semester/<int:semester>/year/<int:year>/update/', 
         views.update_course_marks, name='update_course_marks'),
    path('admin/student-results/edit/<int:result_id>/', views.edit_student_result, name='edit_student_result'),
    path('admin/student-results/delete/<int:result_id>/', views.delete_student_result, name='delete_student_result'),
    path('admin/student-results/pdf/<int:student_id>/', views.generate_result_pdf, name='generate_result_pdf'),
    path('admin/student-results/pdf/<int:student_id>/<int:semester>/<int:year>/', 
         views.generate_result_pdf, name='generate_semester_result_pdf'),
]