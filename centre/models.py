from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class User(AbstractUser):
    class Roles(models.TextChoices):
        ADMIN = 'ADMIN', 'Administrateur'
        STAFF = 'STAFF', 'Personnel'
        PARENT = 'PARENT', 'Parent'
        SPONSOR = 'SPONSOR', 'Parrain'

    role = models.CharField(max_length=20, choices=Roles.choices, default=Roles.STAFF)
    is_suspended = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"


class Student(models.Model):
    first_name = models.CharField(max_length=120)
    last_name = models.CharField(max_length=120)
    date_of_birth = models.DateField()
    level = models.CharField(max_length=50)
    rfid_uid = models.CharField(max_length=128, unique=True)
    is_active = models.BooleanField(default=True)
    parent = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name='children', limit_choices_to={'role': User.Roles.PARENT}
    )
    sponsor = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name='sponsored_students', limit_choices_to={'role': User.Roles.SPONSOR}
    )

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class AttendanceRecord(models.Model):
    class Source(models.TextChoices):
        MANUAL = 'MANUAL', 'Manuel'
        RFID = 'RFID', 'Badge RFID'

    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='attendance_records')
    check_in = models.DateTimeField(default=timezone.now)
    source = models.CharField(max_length=10, choices=Source.choices, default=Source.MANUAL)
    recorded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        ordering = ['-check_in']


class Book(models.Model):
    title = models.CharField(max_length=255)
    author = models.CharField(max_length=255)
    isbn = models.CharField(max_length=30, unique=True)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return self.title


class BorrowRecord(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='borrow_records')
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='borrow_records')
    borrowed_at = models.DateField(default=timezone.now)
    due_date = models.DateField()
    returned_at = models.DateField(null=True, blank=True)

    @property
    def is_late(self):
        return self.returned_at is None and timezone.now().date() > self.due_date


class Grade(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='grades')
    subject = models.CharField(max_length=120)
    score = models.DecimalField(max_digits=5, decimal_places=2)
    exam_date = models.DateField()
    teacher = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='published_grades')


class SponsorMessage(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='sponsor_messages')
    sponsor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='messages')
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']


class Subsidy(models.Model):
    source_name = models.CharField(max_length=255)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    date_received = models.DateField(default=timezone.now)
    note = models.TextField(blank=True)


class CityReport(models.Model):
    report_month = models.DateField(help_text='Premier jour du mois concerné')
    generated_at = models.DateTimeField(auto_now_add=True)
    generated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    attendance_total = models.PositiveIntegerField(default=0)
    active_students = models.PositiveIntegerField(default=0)
    books_borrowed = models.PositiveIntegerField(default=0)
    subsidy_total = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    notes = models.TextField(blank=True)
