from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import Patient, Doctor, Appointment

@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'iin', 'phone_number', 'date_of_birth', 'created_at')
    search_fields = ('full_name', 'iin', 'phone_number')
    ordering = ('-created_at',)

@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ('get_full_name', 'speciality')
    search_fields = ('user__first_name', 'user__last_name', 'speciality')

    def get_full_name(self, obj):
        return obj.user.get_full_name()
    get_full_name.short_description = 'ФИО'

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('patient', 'doctor', 'appointment_date', 'status')
    list_filter = ('status', 'doctor')
    search_fields = ('patient__full_name', 'patient__iin')
    ordering = ('-appointment_date',)