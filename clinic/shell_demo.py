"""Run with: python manage.py shell, then `from clinic.shell_demo import run_demo; run_demo()`."""

from datetime import date, time, timedelta
from decimal import Decimal
from uuid import uuid4

from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction

from .models import Appointment, Doctor, MedicalService, Patient


def run_demo():
    """Create sample clinic records and show the scheduled-slot constraint."""
    User = get_user_model()
    suffix = uuid4().hex[:8]

    doctors = []
    for index, specialty in enumerate((Doctor.Specialty.CARDIOLOGY, Doctor.Specialty.PEDIATRICS), start=1):
        user = User.objects.create_user(
            username=f"clinic_doctor_{index}_{suffix}",
            first_name=f"Doctor{index}",
            last_name="Example",
            password=uuid4().hex,
        )
        doctors.append(Doctor.objects.create(
            user=user,
            license_number=f"LIC-{suffix}-{index}",
            specialty=specialty,
            consultation_fee=Decimal("50.00"),
        ))

    patients = [
        Patient.objects.create(
            full_name=f"Patient {index} {suffix}",
            email=f"patient{index}.{suffix}@example.com",
            phone_number=f"+25470000000{index}",
            date_of_birth=date(1990 + index, 1, 1),
        )
        for index in (1, 2)
    ]

    services = [
        MedicalService.objects.create(name=f"{name} {suffix}", service_cost=Decimal(cost))
        for name, cost in (("Blood Test", "20.00"), ("X-Ray", "45.00"), ("Vaccination", "30.00"))
    ]
    services[0].doctors.add(*doctors)
    services[1].doctors.add(doctors[0])
    services[2].doctors.add(doctors[1])

    appointment_date = date.today() + timedelta(days=1)
    first = Appointment.objects.create(
        doctor=doctors[0], patient=patients[0], appointment_date=appointment_date,
        start_time=time(9), end_time=time(9, 30),
    )
    second = Appointment.objects.create(
        doctor=doctors[1], patient=patients[1], appointment_date=appointment_date,
        start_time=time(10), end_time=time(10, 30),
    )

    try:
        with transaction.atomic():
            Appointment.objects.create(
                doctor=doctors[0], patient=patients[1], appointment_date=appointment_date,
                start_time=first.start_time, end_time=time(10),
            )
    except IntegrityError as exc:
        print(f"Expected duplicate scheduled-slot IntegrityError: {exc}")

    print(f"Created {len(doctors)} doctors, {len(patients)} patients, {len(services)} services, and 2 appointments.")
    return doctors, patients, services, [first, second]
