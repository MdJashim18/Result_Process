from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from datetime import date

# Custom User model extending AbstractUser
class User(AbstractUser):
    ROLE_CHOICES = (
        ('Admin', 'Admin'),
        ('Exam_Committee', 'Exam Committee'),
        ('Student', 'Student'),
        ('Teacher', 'Teacher'),
    )
    
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Add these to resolve the reverse accessor clashes
    groups = models.ManyToManyField(
        'auth.Group',
        verbose_name='groups',
        blank=True,
        help_text='The groups this user belongs to.',
        related_name='custom_user_set',
        related_query_name='user',
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        verbose_name='user permissions',
        blank=True,
        help_text='Specific permissions for this user.',
        related_name='custom_user_set',
        related_query_name='user',
    )
    
    class Meta:
        db_table = 'Users'
    
    def __str__(self):
        return self.username
    


# JobCategory model
class JobCategory(models.Model):
    category_name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'JobCategory'
    
    def __str__(self):
        return self.category_name

# Department model
class Department(models.Model):
    dept_name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'Department'
    
    def __str__(self):
        return self.dept_name

# Faculty model
class Faculty(models.Model):
    fac_name = models.CharField(max_length=100)
    dept = models.ForeignKey(Department, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'Faculty'
    
    def __str__(self):
        return self.fac_name

# StudentDetails model
class StudentDetails(models.Model):
    MARITAL_STATUS_CHOICES = (
        ('Single', 'Single'),
        ('Married', 'Married'),
        ('Other', 'Other'),
    )
    
    GENDER_CHOICES = (
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Other', 'Other'),
    )
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    registration = models.CharField(max_length=50, unique=True)
    dob = models.DateField(blank=True, null=True)
    nationality = models.CharField(max_length=50, blank=True, null=True)
    religion = models.CharField(max_length=50, blank=True, null=True)
    marital_status = models.CharField(max_length=10, choices=MARITAL_STATUS_CHOICES, blank=True, null=True)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    father_name = models.CharField(max_length=100, blank=True, null=True)
    mother_name = models.CharField(max_length=100, blank=True, null=True)
    image = models.ImageField(upload_to='student_images/', blank=True, null=True)
    dept = models.ForeignKey(Department, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'StudentDetails'
    
    def __str__(self):
        return self.name
    
    def get_current_semester(self):
        """Get student's current semester based on admission year"""
        if self.created_at:
            years_passed = date.today().year - self.created_at.year
            return min(8, max(1, years_passed * 2))
        return 1

# TeacherDetails model
class TeacherDetails(models.Model):
    MARITAL_STATUS_CHOICES = (
        ('Single', 'Single'),
        ('Married', 'Married'),
        ('Other', 'Other'),
    )
    
    GENDER_CHOICES = (
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Other', 'Other'),
    )
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    registration = models.CharField(max_length=50, unique=True)
    dob = models.DateField(blank=True, null=True)
    nationality = models.CharField(max_length=50, blank=True, null=True)
    national_id = models.CharField(max_length=50, unique=True, blank=True, null=True)
    religion = models.CharField(max_length=50, blank=True, null=True)
    marital_status = models.CharField(max_length=10, choices=MARITAL_STATUS_CHOICES, blank=True, null=True)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    father_name = models.CharField(max_length=100, blank=True, null=True)
    mother_name = models.CharField(max_length=100, blank=True, null=True)
    image = models.ImageField(upload_to='teacher_images/', blank=True, null=True)
    job = models.ForeignKey(JobCategory, on_delete=models.CASCADE, blank=True, null=True)
    job_description = models.TextField(blank=True, null=True)
    dept = models.ForeignKey(Department, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'TeacherDetails'
    
    def __str__(self):
        return self.name

# Course model
class Course(models.Model):
    COURSE_TYPE_CHOICES = (
        ('Theory', 'Theory'),
        ('Lab', 'Lab'),
    )
    
    course_code = models.CharField(max_length=20, unique=True)
    course_name = models.CharField(max_length=100)
    credit = models.IntegerField()
    course_type = models.CharField(max_length=10, choices=COURSE_TYPE_CHOICES, default='Theory')
    dept = models.ForeignKey(Department, on_delete=models.CASCADE)
    teacher = models.ForeignKey(TeacherDetails, on_delete=models.CASCADE, blank=True, null=True)
    year = models.IntegerField(validators=[MinValueValidator(2000), MaxValueValidator(2100)])
    semester = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(8)])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'Course'
    
    def __str__(self):
        return f"{self.course_code} - {self.course_name}"

# ExamCommittee model
class ExamCommittee(models.Model):
    teacher = models.ForeignKey(TeacherDetails, on_delete=models.CASCADE)
    semester = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(8)])
    year = models.IntegerField(validators=[MinValueValidator(2000), MaxValueValidator(2100)])
    dept = models.ForeignKey(Department, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'ExamCommittee'
        unique_together = ('teacher', 'semester', 'year', 'dept')
    
    def __str__(self):
        return f"{self.teacher.name} - {self.semester}/{self.year}"

# TheoryMarks model
class TheoryMarks(models.Model):
    student = models.ForeignKey(StudentDetails, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    semester = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(8)])
    year = models.IntegerField(validators=[MinValueValidator(2000), MaxValueValidator(2100)])
    mid_1_marks = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    mid_2_marks = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    attendance_marks = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    viva_quiz_marks = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    first_evaluation = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    second_evaluation = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    third_evaluation = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    final_computed_total_marks = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    total_evaluation = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'TheoryMarks'
        unique_together = ('student', 'course', 'semester', 'year')
    
    def __str__(self):
        return f"{self.student.name} - {self.course.course_name}"
    
    def calculate_total_marks(self):
        """Calculate total theory marks with weightage"""
        total = (float(self.mid_1_marks) * 1 + 
                float(self.mid_2_marks) * 1 + 
                float(self.attendance_marks) * 1 + 
                float(self.viva_quiz_marks) * 1 + 
                float(self.first_evaluation) * 1 + 
                float(self.second_evaluation) * 1 + 
                float(self.third_evaluation) * 1)
        return round(total, 2)
    
    def calculate_grade_point(self):
        total_marks = self.calculate_total_marks()
        return self.calculate_grade_from_marks(total_marks)
    
    def calculate_grade_from_marks(self, marks):
        if marks >= 80:
            return 4.0
        elif marks >= 75:
            return 3.75
        elif marks >= 70:
            return 3.5
        elif marks >= 65:
            return 3.25
        elif marks >= 60:
            return 3.0
        elif marks >= 55:
            return 2.75
        elif marks >= 50:
            return 2.5
        elif marks >= 45:
            return 2.25
        elif marks >= 40:
            return 2.0
        else:
            return 0.0  # F grade


# LabMarks model
class LabMarks(models.Model):
    student = models.ForeignKey(StudentDetails, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    semester = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(8)])
    year = models.IntegerField(validators=[MinValueValidator(2000), MaxValueValidator(2100)])
    attendance_marks = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    viva_quiz_marks = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    reports_marks = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    final_computed_total_marks = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    total_evaluation = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'LabMarks'
        unique_together = ('student', 'course', 'semester', 'year')
    
    def __str__(self):
        return f"{self.student.name} - {self.course.course_name}"
    
    def calculate_total_marks(self):
        """Calculate total lab marks with weightage"""
        total = (float(self.attendance_marks) * 1 + 
                float(self.viva_quiz_marks) * 1 + 
                float(self.reports_marks) * 1)
        return round(total, 2)
    
    def calculate_grade_point(self):
        total_marks = self.calculate_total_marks()
        return self.calculate_grade_from_marks(total_marks)
    
    def calculate_grade_from_marks(self, marks):
        if marks >= 80:
            return 4.0
        elif marks >= 75:
            return 3.75
        elif marks >= 70:
            return 3.5
        elif marks >= 65:
            return 3.25
        elif marks >= 60:
            return 3.0
        elif marks >= 55:
            return 2.75
        elif marks >= 50:
            return 2.5
        elif marks >= 45:
            return 2.25
        elif marks >= 40:
            return 2.0
        else:
            return 0.0  # F grade

# StudentSemesterHistory model
class StudentSemesterHistory(models.Model):
    student = models.ForeignKey(StudentDetails, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    semester = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(8)])
    year = models.IntegerField(validators=[MinValueValidator(2000), MaxValueValidator(2100)])
    course_grade = models.CharField(max_length=5, blank=True, null=True)
    grade_point = models.DecimalField(max_digits=3, decimal_places=2, blank=True, null=True)
    instructor = models.ForeignKey(TeacherDetails, on_delete=models.CASCADE, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'StudentSemesterHistory'
        unique_together = ('student', 'course', 'semester', 'year')
    
    def __str__(self):
        return f"{self.student.name} - {self.course.course_name}"
    
    def save(self, *args, **kwargs):
        # যদি grade_point manually set না করা থাকে, তবে marks থেকে calculate করুন
        if not self.grade_point:
            try:
                # Theory marks থেকে grade point calculate করার চেষ্টা করুন
                theory_marks = TheoryMarks.objects.get(
                    student=self.student,
                    course=self.course,
                    semester=self.semester,
                    year=self.year
                )
                self.grade_point = theory_marks.calculate_grade_point()
            except TheoryMarks.DoesNotExist:
                try:
                    # Lab marks থেকে grade point calculate করার চেষ্টা করুন
                    lab_marks = LabMarks.objects.get(
                        student=self.student,
                        course=self.course,
                        semester=self.semester,
                        year=self.year
                    )
                    self.grade_point = lab_marks.calculate_grade_point()
                except LabMarks.DoesNotExist:
                    pass
        
        super().save(*args, **kwargs)
    
    # models.py - StudentSemesterHistory model এ
def calculate_grade(self):
    """Calculate grade based on grade point"""
    if self.grade_point is None:
        return 'F'
    
    # Try to get from GradeScale table
    try:
        grade_scales = GradeScale.objects.all().order_by('-grade_point')
        for scale in grade_scales:
            if float(self.grade_point) >= float(scale.grade_point):
                return scale.letter_grade
    except Exception as e:
        print(f"Error getting grade from GradeScale: {e}")
        # Fallback to hardcoded grades
        pass
    
    # Hardcoded fallback
    gp = float(self.grade_point)
    if gp >= 4.0:
        return 'A+'
    elif gp >= 3.75:
        return 'A'
    elif gp >= 3.50:
        return 'A-'
    elif gp >= 3.25:
        return 'B+'
    elif gp >= 3.00:
        return 'B'
    elif gp >= 2.75:
        return 'B-'
    elif gp >= 2.50:
        return 'C+'
    elif gp >= 2.25:
        return 'C'
    elif gp >= 2.00:
        return 'D'
    else:
        return 'F'

# ClassRoom model
class ClassRoom(models.Model):
    room_id = models.IntegerField(primary_key=True)
    building_name = models.CharField(max_length=100, blank=True, null=True)
    capacity = models.IntegerField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'ClassRoom'
    
    def __str__(self):
        return f"Room {self.room_id} - {self.building_name}"

# Exam model
class Exam(models.Model):
    EXAM_TYPE_CHOICES = (
        ('Mid', 'Mid'),
        ('Final', 'Final'),
    )
    
    exam_name = models.CharField(max_length=100)
    exam_type = models.CharField(max_length=10, choices=EXAM_TYPE_CHOICES)
    semester = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(8)])
    year = models.IntegerField(validators=[MinValueValidator(2000), MaxValueValidator(2100)])
    exam_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'Exam'
    
    def __str__(self):
        return self.exam_name

# ExamSchedule model
class ExamSchedule(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE)
    room = models.ForeignKey(ClassRoom, on_delete=models.CASCADE)
    start_time = models.TimeField()
    end_time = models.TimeField()
    exam_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'ExamSchedule'
    
    def __str__(self):
        return f"{self.course.course_name} - {self.exam.exam_name}"

# Attendance model
class Attendance(models.Model):
    STATUS_CHOICES = (
        ('Present', 'Present'),
        ('Absent', 'Absent'),
        ('Late', 'Late'),
    )
    
    student = models.ForeignKey(StudentDetails, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    attendance_date = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)
    percentage = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'Attendance'
    
    def __str__(self):
        return f"{self.student.name} - {self.course.course_name}"

# GradeScale model
class GradeScale(models.Model):
    minimum_mark = models.DecimalField(max_digits=5, decimal_places=2)
    maximum_mark = models.DecimalField(max_digits=5, decimal_places=2)
    letter_grade = models.CharField(max_length=2)
    grade_point = models.DecimalField(max_digits=3, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'GradeScale'
    
    def __str__(self):
        return f"{self.letter_grade} ({self.minimum_mark}-{self.maximum_mark})"

# AuditLog model
class AuditLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    action = models.CharField(max_length=100)
    table_name = models.CharField(max_length=50)
    record_id = models.IntegerField()
    old_values = models.TextField(blank=True, null=True)
    new_values = models.TextField(blank=True, null=True)
    changed_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'AuditLog'
    
    def __str__(self):
        return f"{self.user.username} - {self.action} - {self.table_name}"
    
