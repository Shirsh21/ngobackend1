from django.db import models
from django.core.validators import RegexValidator, MinValueValidator, MaxValueValidator
from account.models import User
from teacher.models import Course


class Student(models.Model):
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

    user = models.OneToOneField(User, on_delete=models.CASCADE, primary_key=True)
    student_id = models.CharField(max_length=20, unique=True)

    # --- ORIGINAL FIELDS (kept) ---
    date_of_birth = models.DateField(null=True, blank=True)  # legacy primary DOB field
    address = models.TextField(null=True, blank=True)        # legacy address blob
    phone_number = models.CharField(max_length=15, null=True, blank=True)
    guardian_name = models.CharField(max_length=100, null=True, blank=True)
    guardian_phone = models.CharField(max_length=15, null=True, blank=True)
    enrollment_date = models.DateField(auto_now_add=True)
    standard = models.CharField(max_length=2, choices=STANDARD_CHOICES)  # required in your original model

    # --- NEW/EXTENDED FIELDS (to mirror Admissions form; all optional for compatibility) ---
    # Name split (optional; User.name is still canonical display)
    first_name = models.CharField(max_length=80, blank=True)
    middle_name = models.CharField(max_length=80, blank=True)
    last_name = models.CharField(max_length=80, blank=True)

    aadhaar = models.CharField(
        max_length=12, blank=True,
        validators=[RegexValidator(r"^\d{12}$", "Aadhaar must be 12 digits")]
    )
    gender = models.CharField(max_length=16, blank=True)
    # Secondary DOB mirror if you later decide to rename; keep null to avoid conflicts
    dob = models.DateField(null=True, blank=True, verbose_name="Date of Birth (alt)")
    age = models.PositiveSmallIntegerField(
        null=True, blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(40)]
    )
    blood_group = models.CharField(max_length=8, blank=True)

    # Academic (Admissions)
    admission_class = models.CharField(max_length=2, choices=STANDARD_CHOICES, blank=True)
    previous_school = models.CharField(max_length=200, blank=True)
    transfer_certificate_provided = models.BooleanField(default=False)

    # Granular address (Admissions)
    street_name = models.CharField(max_length=120, blank=True)
    area_name = models.CharField(max_length=120, blank=True)
    city = models.CharField(max_length=80, blank=True)
    pincode = models.CharField(
        max_length=6, blank=True,
        validators=[RegexValidator(r"^\d{6}$", "Pincode must be 6 digits")]
    )

    # Family / Parent information (Admissions)
    father_name = models.CharField(max_length=120, blank=True)
    father_aadhaar = models.CharField(
        max_length=12, blank=True,
        validators=[RegexValidator(r"^\d{12}$", "Aadhaar must be 12 digits")]
    )
    father_occupation = models.CharField(max_length=120, blank=True)
    mother_name = models.CharField(max_length=120, blank=True)
    mother_aadhaar = models.CharField(
        max_length=12, blank=True,
        validators=[RegexValidator(r"^\d{12}$", "Aadhaar must be 12 digits")]
    )
    mother_occupation = models.CharField(max_length=120, blank=True)
    family_income = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    # --- RELATIONS (original) ---
    courses = models.ManyToManyField(Course, through='Enrollment', related_name='students_enrolled')

    def __str__(self):
        # Keep original display (safe even if standard/admission_class not set)
        return f"{self.user.name} ({self.student_id}) - Class {self.standard}"


class Enrollment(models.Model):
    GRADE_CHOICES = [
        ('A1', 'A1 (91-100)'),
        ('A2', 'A2 (81-90)'),
        ('B1', 'B1 (71-80)'),
        ('B2', 'B2 (61-70)'),
        ('C1', 'C1 (51-60)'),
        ('C2', 'C2 (41-50)'),
        ('D', 'D (33-40)'),
        ('E', 'E (21-32)'),
        ('F', 'F (Below 21)'),
    ]

    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='enrollments')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')
    enrollment_date = models.DateField(auto_now_add=True)
    academic_year = models.CharField(max_length=9, default='2024-2025')
    grade = models.CharField(max_length=2, choices=GRADE_CHOICES, blank=True, null=True)
    marks_obtained = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)

    
    total_marks = models.DecimalField(max_digits=5, decimal_places=2, default=100.00)
    attendance_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=100.00)

    class Meta:
        unique_together = ('student', 'course', 'academic_year')

    def __str__(self):
        return f"{self.student.user.name} - {self.course.course_name} ({self.academic_year})"
