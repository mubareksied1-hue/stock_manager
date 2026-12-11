from django.conf import settings
from django.db import models
from django.db.models import Q


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Doctor(TimeStampedModel):
    class Specialty(models.TextChoices):
        GENERAL_PRACTICE = "general_practice", "General Practice"
        PEDIATRICS = "pediatrics", "Pediatrics"
        CARDIOLOGY = "cardiology", "Cardiology"
        DERMATOLOGY = "dermatology", "Dermatology"

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="doctor_profile",
    )
    license_number = models.CharField(max_length=30, unique=True)
    specialty = models.CharField(max_length=32, choices=Specialty.choices)
    consultation_fee = models.DecimalField(max_digits=8, decimal_places=2)
    is_available = models.BooleanField(default=True)

    class Meta:
        ordering = ["user__last_name", "user__first_name"]
        constraints = [
            models.CheckConstraint(
                condition=Q(consultation_fee__gte=0),
                name="doctor_consultation_fee_nonnegative",
            ),
        ]

    def __str__(self):
        return f"Dr. {self.user.get_full_name() or self.user.get_username()} ({self.license_number})"


class Patient(TimeStampedModel):
    full_name = models.CharField(max_length=200)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=30)
    date_of_birth = models.DateField()
    medical_notes = models.TextField(blank=True)

    class Meta:
        ordering = ["full_name"]

    def __str__(self):
        return self.full_name


class MedicalService(TimeStampedModel):
    name = models.CharField(max_length=150, unique=True)
    service_cost = models.DecimalField(max_digits=8, decimal_places=2)
    doctors = models.ManyToManyField(Doctor, related_name="services", blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Appointment(TimeStampedModel):
    class Status(models.TextChoices):
        SCHEDULED = "scheduled", "Scheduled"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"
        NO_SHOW = "no_show", "No-Show"

    doctor = models.ForeignKey(Doctor, on_delete=models.PROTECT, related_name="appointments")
    patient = models.ForeignKey(Patient, on_delete=models.PROTECT, related_name="appointments")
    appointment_date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.SCHEDULED)
    total_paid = models.DecimalField(max_digits=8, decimal_places=2, default=0.00)

    class Meta:
        ordering = ["appointment_date", "start_time"]
        constraints = [
            models.CheckConstraint(
                condition=Q(end_time__gt=models.F("start_time")),
                name="appointment_end_after_start",
            ),
            models.CheckConstraint(
                condition=Q(total_paid__gte=0),
                name="appointment_total_paid_nonnegative",
            ),
            models.UniqueConstraint(
                fields=["doctor", "appointment_date", "start_time"],
                condition=Q(status="scheduled"),
                name="unique_scheduled_doctor_slot",
            ),
        ]

    def __str__(self):
        return f"{self.patient} with {self.doctor} on {self.appointment_date} at {self.start_time}"
