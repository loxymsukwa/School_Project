from django.db import models
from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver


class Student(models.Model):
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    student_id = models.CharField(max_length=20, unique=True)
    
    # FORM CHOICES - Simplified to Form 1-4 only
    FORM_CHOICES = [
        ('F1', 'Form 1'),
        ('F2', 'Form 2'),
        ('F3', 'Form 3'),
        ('F4', 'Form 4'),
    ]
    form = models.CharField(max_length=2, choices=FORM_CHOICES, default='F1')
    
    user = models.OneToOneField(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    assigned_password = models.CharField(max_length=50, null=True, blank=True,
                                         help_text='Password assigned by form teacher for initial login (plaintext)')

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.student_id}) - {self.get_form_display()}"

    @property
    def is_senior(self):
        return self.form in ('F3', 'F4')

    @property
    def level(self):
        return 'Senior' if self.is_senior else 'Junior'
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)


class Subject(models.Model):
    name = models.CharField(max_length=100)
    
    # Add form level
    FORM_LEVEL_CHOICES = [
        ('ALL', 'All Forms'),
        ('F1', 'Form 1'),
        ('F2', 'Form 2'),
        ('F3', 'Form 3'),
        ('F4', 'Form 4'),
    ]
    form_level = models.CharField(max_length=3, choices=FORM_LEVEL_CHOICES, default='ALL')

    def __str__(self):
        form_info = f" ({self.get_form_level_display()})" if self.form_level != 'ALL' else ''
        return f"{self.name}{form_info}"


class Grade(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='grades')
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    score = models.DecimalField(max_digits=5, decimal_places=2)
    
    TERM_CHOICES = [
        ('T1', 'Term 1'),
        ('T2', 'Term 2'),
        ('T3', 'Term 3'),
    ]
    term = models.CharField(max_length=2, choices=TERM_CHOICES, default='T1')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.student} - {self.subject}: {self.score}"

    @property
    def letter(self):
        s = float(self.score)
        if s >= 80:
            return 'A'
        if s >= 70:
            return 'B'
        if s >= 60:
            return 'C'
        if s >= 40:
            return 'D'
        return 'F'

    def grade_label(self):
        s = float(self.score)
        if not self.student or not self.student.is_senior:
            if s >= 80:
                return 'A (EXCELLENT)'
            if s >= 70:
                return 'B (VERY GOOD)'
            if s >= 60:
                return 'C (GOOD)'
            if s >= 40:
                return 'D (PASS)'
            return 'F (FAIL)'

        # Senior classes
        if s >= 80:
            return '1 (DISTINCTION)'
        if s >= 70:
            return '2 (DISTINCTION)'
        if s >= 65:
            return '3 (STRONG CREDIT)'
        if s >= 60:
            return '4 (CREDIT)'
        if s >= 55:
            return '5 (CREDIT)'
        if s >= 50:
            return '6 (CREDIT)'
        if s >= 45:
            return '7 (PASS)'
        if s >= 40:
            return '8 (PASS)'
        return '9 (FAIL)'

    def senior_point(self):
        if not self.student or not self.student.is_senior:
            return None
        s = float(self.score)
        if s >= 80:
            return 1
        if s >= 70:
            return 2
        if s >= 65:
            return 3
        if s >= 60:
            return 4
        if s >= 55:
            return 5
        if s >= 50:
            return 6
        if s >= 45:
            return 7
        if s >= 40:
            return 8
        return 9

    def is_pass(self):
        if not self.student or not self.student.is_senior:
            return float(self.score) >= 40
        return self.senior_point() is not None and self.senior_point() <= 8


class UserProfile(models.Model):
    ROLE_CHOICES = [
        ('student', 'Student'),
        ('teacher', 'Form Teacher'),
        ('admin', 'Administrator'),
        ('parent', 'Parent/Guardian'),
    ]
    
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='student')
    forms_responsible = models.CharField(
        max_length=50,  # Increased length for more forms
        blank=True, 
        null=True,
        help_text='Forms this teacher is responsible for (e.g., "F3S,F4H" or "ALL")'
    )
    
    class Meta:
        verbose_name = 'User Profile'
        verbose_name_plural = 'User Profiles'
    
    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"
    
    @property
    def is_teacher(self):
        return self.role == 'teacher'
    
    @property
    def is_admin(self):
        return self.role == 'admin'
    
    @property
    def is_student(self):
        return self.role == 'student'
    
    @property
    def can_print_reports(self):
        return self.is_teacher or self.is_admin
    
    def get_responsible_forms(self):
        if self.forms_responsible == 'ALL':
            return ['F1', 'F2', 'F3', 'F4']
        elif self.forms_responsible:
            return [f.strip() for f in self.forms_responsible.split(',')]
        return []


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.get_or_create(user=instance)


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def save_user_profile(sender, instance, **kwargs):
    if hasattr(instance, 'profile'):
        instance.profile.save()