from django import forms
from .models import *
from django.contrib.auth.hashers import make_password

# Student Form
class StudentForm(forms.ModelForm):
    class Meta:
        model = StudentDetails
        fields = ['name', 'email', 'phone', 'registration', 'dob', 'nationality', 
                 'religion', 'marital_status', 'gender', 'father_name', 'mother_name', 
                 'image', 'dept']
        widgets = {
            'dob': forms.DateInput(attrs={'type': 'date'}),
        }
    
    def clean_registration(self):
        registration = self.cleaned_data.get('registration')
        if self.instance and self.instance.pk:
            # For update, exclude current instance
            if StudentDetails.objects.filter(registration=registration).exclude(pk=self.instance.pk).exists():
                raise forms.ValidationError('A student with this registration number already exists')
        else:
            # For create
            if StudentDetails.objects.filter(registration=registration).exists():
                raise forms.ValidationError('A student with this registration number already exists')
        return registration
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if self.instance and self.instance.pk:
            if StudentDetails.objects.filter(email=email).exclude(pk=self.instance.pk).exists():
                raise forms.ValidationError('A student with this email already exists')
        else:
            if StudentDetails.objects.filter(email=email).exists():
                raise forms.ValidationError('A student with this email already exists')
        return email

# Course Form
class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = '__all__'
        exclude = ['created_at', 'updated_at']
        widgets = {
            'year': forms.NumberInput(attrs={'min': 2000, 'max': 2100}),
            'semester': forms.NumberInput(attrs={'min': 1, 'max': 8}),
        }

# Teacher Form
class TeacherForm(forms.ModelForm):
    class Meta:
        model = TeacherDetails
        fields = ['name', 'email', 'phone', 'registration', 'dob', 'nationality', 
                 'national_id', 'religion', 'marital_status', 'gender', 'father_name', 
                 'mother_name', 'image', 'job', 'job_description', 'dept']
        widgets = {
            'dob': forms.DateInput(attrs={'type': 'date'}),
        }
    
    def clean_registration(self):
        registration = self.cleaned_data.get('registration')
        if self.instance and self.instance.pk:
            if TeacherDetails.objects.filter(registration=registration).exclude(pk=self.instance.pk).exists():
                raise forms.ValidationError('A teacher with this registration number already exists')
        else:
            if TeacherDetails.objects.filter(registration=registration).exists():
                raise forms.ValidationError('A teacher with this registration number already exists')
        return registration
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if self.instance and self.instance.pk:
            if TeacherDetails.objects.filter(email=email).exclude(pk=self.instance.pk).exists():
                raise forms.ValidationError('A teacher with this email already exists')
        else:
            if TeacherDetails.objects.filter(email=email).exists():
                raise forms.ValidationError('A teacher with this email already exists')
        return email
    
    def clean_national_id(self):
        national_id = self.cleaned_data.get('national_id')
        if national_id:
            if self.instance and self.instance.pk:
                if TeacherDetails.objects.filter(national_id=national_id).exclude(pk=self.instance.pk).exists():
                    raise forms.ValidationError('A teacher with this national ID already exists')
            else:
                if TeacherDetails.objects.filter(national_id=national_id).exists():
                    raise forms.ValidationError('A teacher with this national ID already exists')
        return national_id

# Department Form
class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ['dept_name']

# Job Category Form
class JobCategoryForm(forms.ModelForm):
    class Meta:
        model = JobCategory
        fields = ['category_name']

# Faculty Form
class FacultyForm(forms.ModelForm):
    class Meta:
        model = Faculty
        fields = ['fac_name', 'dept']

# Exam Committee Form
class ExamCommitteeForm(forms.ModelForm):
    class Meta:
        model = ExamCommittee
        fields = ['teacher', 'semester', 'year', 'dept']

# Class Room Form
class ClassRoomForm(forms.ModelForm):
    class Meta:
        model = ClassRoom
        fields = ['room_id', 'building_name', 'capacity']

# Exam Form
class ExamForm(forms.ModelForm):
    class Meta:
        model = Exam
        fields = ['exam_name', 'exam_type', 'semester', 'year', 'exam_date']
        widgets = {
            'exam_date': forms.DateInput(attrs={'type': 'date'}),
        }

# Exam Schedule Form
class ExamScheduleForm(forms.ModelForm):
    class Meta:
        model = ExamSchedule
        fields = ['course', 'exam', 'room', 'start_time', 'end_time', 'exam_date']
        widgets = {
            'start_time': forms.TimeInput(attrs={'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'type': 'time'}),
            'exam_date': forms.DateInput(attrs={'type': 'date'}),
        }

# Grade Scale Form
class GradeScaleForm(forms.ModelForm):
    class Meta:
        model = GradeScale
        fields = ['minimum_mark', 'maximum_mark', 'letter_grade', 'grade_point']