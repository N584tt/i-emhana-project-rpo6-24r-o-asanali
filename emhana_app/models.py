from django.db import models
from django.contrib.auth.models import User

class Patient(models.Model):
    iin = models.CharField(max_length=12, unique=True, verbose_name='ИИН')
    full_name = models.CharField(max_length=255, verbose_name='ФИО')
    date_of_birth = models.DateField(verbose_name='Дата рождения')
    phone_number = models.CharField(max_length=20, verbose_name='Номер телефона')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата регистрации')
    
    def __str__(self):
        return f"{self.full_name} ({self.iin})"
    

class Doctor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name='Пользователь')
    speciality = models.CharField(max_length=255, verbose_name='Специализация')
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {self.speciality}"
    
    
class Appointment(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Ожидает'),
        ('completed', 'Завершено'),
        ('cancelled', 'Отменено'),
    )    
    
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, verbose_name='Пациент')
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, verbose_name='Врач')
    appointment_date = models.DateTimeField(verbose_name='Дата и время приема')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name='Статус')
    notes = models.TextField(blank=True, verbose_name='Примечания')
    
    def __str__(self):
        return f"Прием {self.patient.full_name} у {self.doctor.user.get_full_name()} - {self.appointment_date.strftime('%Y-%m-%d %H:%M')}"
