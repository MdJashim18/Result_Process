from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import *

# Custom User Admin
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'role', 'is_staff', 'created_at')
    list_filter = ('role', 'is_staff', 'is_superuser', 'is_active')
    fieldsets = UserAdmin.fieldsets + (
        ('Custom Fields', {'fields': ('role',)}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Custom Fields', {'fields': ('role',)}),
    )

# Register the custom User model
admin.site.register(User, CustomUserAdmin)

# Custom admin classes
class StudentDetailsAdmin(admin.ModelAdmin):
    list_display = ('name', 'registration', 'email', 'dept', 'created_at')
    list_filter = ('dept', 'gender', 'marital_status')
    search_fields = ('name', 'registration', 'email')
    ordering = ('name',)

class TeacherDetailsAdmin(admin.ModelAdmin):
    list_display = ('name', 'registration', 'email', 'dept', 'job')
    list_filter = ('dept', 'job', 'gender')
    search_fields = ('name', 'registration', 'email')
    ordering = ('name',)

class CourseAdmin(admin.ModelAdmin):
    list_display = ('course_name', 'course_type', 'credit', 'dept', 'teacher', 'year', 'semester')
    list_filter = ('course_type', 'dept', 'year', 'semester')
    search_fields = ('course_name',)
    ordering = ('course_name',)

class TheoryMarksAdmin(admin.ModelAdmin):
    list_display = ('student', 'course', 'semester', 'year', 'final_computed_total_marks')
    list_filter = ('course', 'semester', 'year')
    search_fields = ('student__name', 'course__course_name')
    ordering = ('-year', '-semester')

class ExamCommitteeAdmin(admin.ModelAdmin):
    list_display = ('teacher', 'dept', 'semester', 'year')
    list_filter = ('dept', 'semester', 'year')
    search_fields = ('teacher__name', 'dept__dept_name')
    ordering = ('-year', '-semester')

# Register all models with their custom admin classes
admin.site.register(JobCategory)
admin.site.register(Department)
admin.site.register(Faculty)
admin.site.register(StudentDetails, StudentDetailsAdmin)  # Use this instead of decorator
admin.site.register(TeacherDetails, TeacherDetailsAdmin)  # Use this instead of decorator
admin.site.register(Course, CourseAdmin)  # Use this instead of decorator
admin.site.register(ExamCommittee, ExamCommitteeAdmin)  # Use this instead of decorator
admin.site.register(TheoryMarks, TheoryMarksAdmin)  # Use this instead of decorator
admin.site.register(LabMarks)
admin.site.register(StudentSemesterHistory)
admin.site.register(ClassRoom)
admin.site.register(Exam)
admin.site.register(ExamSchedule)
admin.site.register(Attendance)
admin.site.register(GradeScale)
admin.site.register(AuditLog)