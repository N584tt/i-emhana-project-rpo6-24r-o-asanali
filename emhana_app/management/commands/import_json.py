import json, os
from django.core.management.base import BaseCommand
from emhana_app.models import Patient, Doctor, Appointment
from django.contrib.auth.models import User
from django.utils.dateparse import parse_datetime

class Command(BaseCommand):
    help = 'Импортирует тестовые данные из JSON'
    
    def add_arguments(self, parser):
        parser.add_argument('json_file', type=str, help='Путь к файлу JSON')
        
    def handle(self, *args, **kwargs):
        json_file = kwargs['json_file']
        
        if not os.path.exists(json_file):
            self.stdout.write(self.style.ERROR(f'Файл {json_file} не найден'))    
            return
        
        with open(json_file, 'r', encoding='utf-8') as file:
            data = json.load(file)
            
            
        for p_data in data.get('patients', []):
            Patient.objects.get_or_create(
                iin=p_data['iin'],
                full_name=p_data["full_name"],
                phone_number=p_data["phone"],
                date_of_birth=p_data.get("date_of_birth"),
            )
            
        
        for d_data in data.get('doctors', []):
            user, created = User.objects.get_or_create(username=d_data['username'])
            if created:
                user.set_password(d_data['password'])
                user.first_name = d_data['first_name']
                user.last_name = d_data['last_name']
                user.save()
            Doctor.objects.get_or_create(user=user, defaults={'speciality': d_data['specialty']}) 
            
            
        for a_data in data.get('appointments', []):
            try:
                patient = Patient.objects.get(iin=a_data['patient_iin'])
                doctor = Doctor.objects.get(user__username=a_data['doctor_username'])
                Appointment.objects.get_or_create(
                    patient=patient,
                    doctor=doctor,
                    appointment_date=parse_datetime(a_data['date_time']),  # исправлено
                    defaults={
                        'status': a_data['status'],
                        'notes': a_data['notes'],
            }
        )
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'Ошибка при импорте приема: {e}'))
                
        self.stdout.write(self.style.SUCCESS('Данные успешно импортированы'))             