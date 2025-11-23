from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

def validate_unique_username(value):
    from .models import User_customer, Doctor

    # Check if the username exists in User_customer
    if User_customer.objects.filter(username=value).exists():
        raise ValidationError(_('This username is already in use by a patient.'))

    # Check if the doctor_name in Doctor already has this value
    if Doctor.objects.filter(doctor_name=value).exists():
        raise ValidationError(_('This username is already in use by a doctor.'))
