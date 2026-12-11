from django.contrib import admin

from .models import Appointment, Doctor, MedicalService, Patient


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ("user", "license_number", "specialty", "consultation_fee", "is_available")
    list_filter = ("specialty", "is_available")
    search_fields = ("user__first_name", "user__last_name", "license_number")


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ("full_name", "email", "phone_number", "date_of_birth")
    search_fields = ("full_name", "email", "phone_number")


@admin.register(MedicalService)
class MedicalServiceAdmin(admin.ModelAdmin):
    list_display = ("name", "service_cost")
    search_fields = ("name",)


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ("patient", "doctor", "appointment_date", "start_time", "end_time", "status", "total_paid")
    list_filter = ("status", "appointment_date")
    search_fields = ("patient__full_name", "doctor__user__first_name", "doctor__user__last_name")
