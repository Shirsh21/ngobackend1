from django.db import models
from account.models import User
from django.core.validators import RegexValidator


class Teacher(models.Model):
    DEPT_CHOICES = [("primary", "Primary Section"), ("secondary", "Secondary Section")]

    user = models.OneToOneField(User, on_delete=models.CASCADE, primary_key=True)
    teacher_id = models.CharField(max_length=20, unique=True)

    # ---- Shared fields aligned with Application ----
    first_name = models.CharField(max_length=80, blank=True)
    middle_name = models.CharField(max_length=80, blank=True)
    last_name = models.CharField(max_length=80, blank=True)

    aadhaar = models.CharField(
        max_length=12, blank=True,
        validators=[RegexValidator(r"^\d{12}$", "Aadhaar must be 12 digits")]
    )
    gender = models.CharField(max_length=16, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)

    # Address (optional for teachers, but kept for parity)
    street_name = models.CharField(max_length=120, blank=True)
    area_name = models.CharField(max_length=120, blank=True)
    city = models.CharField(max_length=80, blank=True)
    pincode = models.CharField(
        max_length=6, blank=True,
        validators=[RegexValidator(r"^\d{6}$", "Pincode must be 6 digits")]
    )

    # ---- Existing repo fields kept for compatibility ----
    address = models.TextField(null=True, blank=True)     # legacy
    phone_number = models.CharField(max_length=15, null=True, blank=True)  # legacy
    hire_date = models.DateField(auto_now_add=True)
    department = models.CharField(max_length=100, choices=DEPT_CHOICES)

    def __str__(self):
        return f"{self.user.name} ({self.teacher_id})"


class Course(models.Model):
    
    course_code = models.CharField(max_length=10, unique=True)
    course_name = models.CharField(max_length=100)  
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    teachers = models.ManyToManyField(Teacher, through='CourseTeaching', related_name='courses_taught')
    
    def __str__(self):
        return f"{self.course_name}"

class CourseTeaching(models.Model):
    
    STANDARD_CHOICES = [
        ('1', 'Class 1'),
        ('2', 'Class 2'),
        ('3', 'Class 3'),
        ('4', 'Class 4'),
        ('5', 'Class 5'),
        ('6', 'Class 6'),
        ('7', 'Class 7'),
        ('8', 'Class 8'),
        ('9', 'Class 9'),
        ('10', 'Class 10'),
    ]
    
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    
    standard = models.CharField(max_length=2, choices=STANDARD_CHOICES)
    
    academic_year = models.CharField(max_length=9, default='2024-2025')
    is_class_teacher = models.BooleanField(default=False)
    
    class Meta:
        unique_together = ('teacher', 'course', 'standard', 'academic_year')
    
    def __str__(self):
        return f"{self.teacher.user.name} teaches {self.course.course_name} to Class {self.standard}"