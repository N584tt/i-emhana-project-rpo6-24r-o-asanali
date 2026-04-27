from django.shortcuts import render, redirect
from django.http import HttpResponse, JsonResponse
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.core.paginator import Paginator
from django.db.models import Count
from django.db.models.functions import TruncDate
from django.utils import timezone
from datetime import timedelta
import json

from .models import Patient, Doctor, Appointment


def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('emhana:dashboard')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('emhana:login')


@login_required
def dashboard_view(request):
    seven_days_ago = timezone.now() - timedelta(days=7)

    daily_appointments = (
        Appointment.objects
        .filter(appointment_date__gte=seven_days_ago)
        .annotate(date=TruncDate('appointment_date'))
        .values('date')
        .annotate(count=Count('id'))
        .order_by('date')
    )

    dates  = [obj['date'].strftime('%d.%m.%Y') for obj in daily_appointments]
    counts = [obj['count'] for obj in daily_appointments]

    status_data = (
        Appointment.objects
        .values('status')
        .annotate(count=Count('id'))
    )
    STATUS_LABELS = {
        'pending':   'Ожидает',
        'completed': 'Завершён',
        'cancelled': 'Отменён',
    }
    doughnut_labels = [STATUS_LABELS.get(s['status'], s['status']) for s in status_data]
    doughnut_counts = [s['count'] for s in status_data]

    total_patients       = Patient.objects.count()
    pending_appointments = Appointment.objects.filter(status='pending').count()
    total_appointments   = Appointment.objects.count()

    context = {
        'dates_json':           json.dumps(dates),
        'counts_json':          json.dumps(counts),
        'doughnut_labels_json': json.dumps(doughnut_labels),
        'doughnut_counts_json': json.dumps(doughnut_counts),
        'total_patients':       total_patients,
        'pending_appointments': pending_appointments,
        'total_appointments':   total_appointments,
    }
    return render(request, 'dashboard.html', context)          # ✓ исправлено


@login_required
def appointment_list_view(request):
    appointments = Appointment.objects.select_related(
        'patient', 'doctor__user'
    ).order_by('-appointment_date')

    status_filter = request.GET.get('status', '')
    doctor_filter = request.GET.get('doctor_id', '')
    iin_filter    = request.GET.get('iin', '').strip()

    if status_filter:
        appointments = appointments.filter(status=status_filter)
    if doctor_filter:
        appointments = appointments.filter(doctor_id=doctor_filter)
    if iin_filter:
        appointments = appointments.filter(patient__iin__icontains=iin_filter)

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        data = []
        for appt in appointments[:50]:
            data.append({
                'id':               appt.id,
                'patient_iin':      appt.patient.iin,
                'patient_name':     appt.patient.full_name,
                'doctor_name':      appt.doctor.user.get_full_name(),
                'speciality':       appt.doctor.speciality,
                'appointment_date': appt.appointment_date.strftime('%d.%m.%Y %H:%M'),
                'status':           appt.get_status_display(),
                'status_key':       appt.status,
            })
        return JsonResponse({'appointments': data})

    paginator   = Paginator(appointments, 20)
    page_number = request.GET.get('page', 1)
    page_obj    = paginator.get_page(page_number)

    doctors = Doctor.objects.select_related('user').all()

    context = {
        'page_obj':      page_obj,
        'doctors':       doctors,
        'status_filter': status_filter,
        'doctor_filter': doctor_filter,
        'iin_filter':    iin_filter,
    }
    return render(request, 'appointment_list.html', context)   # ✓ исправлено


@login_required
def appointment_create_view(request):
    doctors = Doctor.objects.select_related('user').all()

    if request.method == 'POST':
        iin       = request.POST.get('iin', '').strip()
        full_name = request.POST.get('full_name', '').strip()
        phone     = request.POST.get('phone', '').strip()
        doctor_id = request.POST.get('doctor_id', '').strip()
        date_time = request.POST.get('date_time', '').strip()
        notes     = request.POST.get('notes', '')

        if not date_time or not doctor_id or not iin:
            return render(request, 'appointment_create.html', {
                'doctors': doctors,
                'error': 'Заполните все обязательные поля.',
            })

        try:
            from django.utils.dateparse import parse_datetime
            appointment_date = parse_datetime(date_time)
            if appointment_date is None:
                raise ValueError("Неверный формат даты")

            patient, _ = Patient.objects.get_or_create(
                iin=iin,
                defaults={
                    'full_name':     full_name,
                    'phone_number':  phone,
                    'date_of_birth': '2000-01-01',
                },
            )

            Appointment.objects.create(
                patient=patient,
                doctor_id=doctor_id,
                appointment_date=appointment_date,
                notes=notes,
            )
            return redirect('emhana:appointment_list')

        except Exception as e:
            return render(request, 'appointment_create.html', {
                'doctors': doctors,
                'error': f'Ошибка при сохранении: {e}',
            })

    return render(request, 'appointment_create.html', {'doctors': doctors})