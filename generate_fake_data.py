"""
Скрипт генерации тестовых данных с библиотекой Faker.
Создаёт 1000+ случайных записей (пациенты, врачи, приёмы).

Запуск:
    pip install faker
    python generate_fake_data.py
"""

import os
import sys
import django
import random
from datetime import timedelta

# Инициализация Django
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'emhana.settings')
django.setup()

from faker import Faker
from django.contrib.auth.models import User
from django.utils import timezone
from emhana_app.models import Patient, Doctor, Appointment

fake = Faker('ru_RU')

# ─── Конфигурация ────────────────────────────────────────────────────────────
NUM_PATIENTS    = 500   # количество пациентов
NUM_DOCTORS     = 10    # количество врачей
NUM_APPOINTMENTS = 1000 # количество приёмов
# ─────────────────────────────────────────────────────────────────────────────

SPECIALITIES = [
    'Терапевт', 'Кардиолог', 'Невролог', 'Хирург',
    'Педиатр', 'Офтальмолог', 'Дерматолог', 'Эндокринолог',
    'Гастроэнтеролог', 'Ортопед',
]

STATUS_CHOICES = ['pending', 'completed', 'cancelled']
STATUS_WEIGHTS = [0.25, 0.55, 0.20]   # вероятности статусов


def generate_iin():
    """Генерирует случайный 12-значный ИИН."""
    return ''.join([str(random.randint(0, 9)) for _ in range(12)])


def create_doctors():
    print(f"Создание {NUM_DOCTORS} врачей...")
    doctors = []
    for i, speciality in enumerate(SPECIALITIES[:NUM_DOCTORS], start=1):
        username = f'doctor_{i}'
        if not User.objects.filter(username=username).exists():
            user = User.objects.create_user(
                username=username,
                password='password123',
                first_name=fake.first_name_male(),
                last_name=fake.last_name_male(),
            )
        else:
            user = User.objects.get(username=username)

        doctor, _ = Doctor.objects.get_or_create(
            user=user,
            defaults={'speciality': speciality},
        )
        doctors.append(doctor)
    print(f"  ✓ Врачей в БД: {Doctor.objects.count()}")
    return doctors


def create_patients():
    print(f"Создание {NUM_PATIENTS} пациентов...")
    patients = []
    existing_iins = set(Patient.objects.values_list('iin', flat=True))

    while len(patients) < NUM_PATIENTS:
        iin = generate_iin()
        if iin in existing_iins:
            continue
        existing_iins.add(iin)

        dob = fake.date_of_birth(minimum_age=1, maximum_age=90)
        patient = Patient(
            iin=iin,
            full_name=fake.name(),
            date_of_birth=dob,
            phone_number=fake.numerify('+7 (###) ###-##-##'),
        )
        patients.append(patient)

    Patient.objects.bulk_create(patients, ignore_conflicts=True)
    all_patients = list(Patient.objects.all())
    print(f"  ✓ Пациентов в БД: {len(all_patients)}")
    return all_patients


def create_appointments(patients, doctors):
    print(f"Создание {NUM_APPOINTMENTS} приёмов...")
    now = timezone.now()
    appointments = []

    for _ in range(NUM_APPOINTMENTS):
        # случайная дата в диапазоне ±60 дней от сегодня
        delta_days = random.randint(-60, 30)
        delta_hours = random.randint(8, 17)
        delta_minutes = random.choice([0, 15, 30, 45])
        appt_date = now + timedelta(
            days=delta_days,
            hours=delta_hours - now.hour,
            minutes=delta_minutes - now.minute,
            seconds=-now.second,
        )

        status = random.choices(STATUS_CHOICES, weights=STATUS_WEIGHTS, k=1)[0]

        appointments.append(Appointment(
            patient=random.choice(patients),
            doctor=random.choice(doctors),
            appointment_date=appt_date,
            status=status,
            notes=fake.sentence(nb_words=10) if random.random() > 0.4 else '',
        ))

    Appointment.objects.bulk_create(appointments)
    print(f"  ✓ Приёмов в БД: {Appointment.objects.count()}")


def main():
    print("=" * 50)
    print("  Генератор тестовых данных — I-emhana.kz")
    print("=" * 50)

    doctors  = create_doctors()
    patients = create_patients()
    create_appointments(patients, doctors)

    print()
    print("=" * 50)
    print("  Итог:")
    print(f"    Пациентов : {Patient.objects.count()}")
    print(f"    Врачей    : {Doctor.objects.count()}")
    print(f"    Приёмов   : {Appointment.objects.count()}")
    print("  Готово! ✓")
    print("=" * 50)


if __name__ == '__main__':
    main()
