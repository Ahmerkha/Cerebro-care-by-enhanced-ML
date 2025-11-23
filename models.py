
from datetime import timezone
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
# from django_weasyprint import WeasyTemplateResponseMixin
# from django.views.generic import DetailView
from django.core.validators import EmailValidator
from .validators import validate_unique_username
from django.core.exceptions import ValidationError



class Doctor(models.Model):
    doctor_name = models.CharField(max_length=255, validators=[validate_unique_username])
    doctor_email = models.EmailField(max_length=254)
    doctor_password = models.CharField(max_length=128)  # Passwords will be hashed
    # doctor_licenseNumber = models.CharField(max_length=50, blank=True, null=True)
    doctor_specialization = models.CharField(max_length=100, blank=True, null=True)
    # doctor_hospitalAffliation = models.CharField(max_length=255, blank=True, null=True)
    doctor_contactinfo = models.CharField(max_length=20, blank=True, null=True)
    # doctor_experience = models.CharField(max_length=20,blank=True, null=True)
    # doctor_education = models.CharField(max_length=255, blank=True, null=True)
    doctor_researchPublications = models.TextField(blank=True, null=True)
    # doctor_availability = models.BooleanField(default=True)

    def __str__(self):
        return self.doctor_name


class User_customer(models.Model):
    username = models.CharField(max_length=255, unique=True ,validators=[validate_unique_username])
    email = models.EmailField(max_length=254)
    user_password = models.CharField(max_length=128)  # Password will be hashed using set_password

    def __str__(self):
        return self.username
    
class AdminUser(models.Model):
    admin_name = models.CharField(max_length=200)
    admin_password = models.CharField(max_length=100)

    def _str_(self):
        return self.admin_name
    
class PatientReport(models.Model):
    first_name = models.CharField(max_length=100)
    email = models.EmailField(null=True, blank=True)
    age = models.IntegerField()
    gender = models.CharField(max_length=10)
    phone_number = models.CharField(max_length=15, null=True, blank=True)
    address = models.CharField(max_length=100, null=True, blank=True)
    physician_last_name = models.CharField(max_length=100)
    physician_first_name = models.CharField(max_length=100)
    diagnosis_date = models.DateField()
    diagnosis_type = models.CharField(max_length=100)
    tumor_class = models.CharField(max_length=100)
    medication =  models.CharField(max_length=100)
    suggestions =  models.CharField(max_length=100)
    user = models.ForeignKey(User_customer, on_delete=models.CASCADE,null=True, blank=True)

    def _str_(self):
        return {self.first_name} 
    
class Doctor_Feedback(models.Model):
    name = models.CharField(max_length=100)
    message = models.TextField()
    rating = models.IntegerField(default=0)  # Field to store rating (1-5)
  
    def __str__(self):
        return self.name

class DietSuggestion(models.Model):
    tumor_class = models.CharField(max_length=100)
    diet_suggestion = models.TextField()
    patient = models.CharField(max_length=20, null=True, blank=True)  # Patient name
    doctor = models.CharField(max_length=20, null=True, blank=True)  # Doctor who suggested the diet

    def __str__(self):
        return f"{self.tumor_class} - {self.diet_suggestion[:20]}..."
    
    
class User_Feedback(models.Model):
    user_name = models.CharField(max_length=100)
    user_message = models.TextField()
    rating = models.IntegerField(default=0)  # Added for storing the rating

    def __str__(self):
        return self.user_name

class User_Complaint(models.Model):
    username = models.CharField(max_length=255)
    user_message = models.TextField()
    reviewed = models.BooleanField(default=False)  # Add this field

    def __str__(self):
        return self.username

class Doctor_Complaint(models.Model):
    name = models.CharField(max_length=255)
    message = models.TextField()
    reviewed = models.BooleanField(default=False)  # Add this field

    def __str__(self):
        return self.name


class ComplaintReview(models.Model):
    USER_TYPE_CHOICES = [
        ('doctor', 'Doctor'),
        ('user', 'User_customer'),
    ]
    
    user_complaint = models.ForeignKey(User_Complaint, on_delete=models.CASCADE, null=True, blank=True)
    doctor_complaint = models.ForeignKey(Doctor_Complaint, on_delete=models.CASCADE, null=True, blank=True)
    
    review = models.TextField()  # Stores the review text
    user_type = models.CharField(max_length=50, choices=USER_TYPE_CHOICES)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, null=True, blank=True)  # Link to doctor if applicable
    user = models.ForeignKey(User_customer, on_delete=models.CASCADE, null=True, blank=True)  # Link to user if applicable
    created_at = models.DateTimeField(default=timezone.now)
    user_name = models.CharField(max_length=255, blank=True, null=True)  # Field to store the username

    def __str__(self):
        return f'Review for Complaint by {self.user_name}: {self.review}'
    
class Appointment(models.Model):
    doctor_name = models.CharField(max_length=100)
    full_name = models.CharField(max_length=150)
    dob = models.DateField()
    gender = models.CharField(max_length=10)
    address = models.TextField()
    phone_number = models.CharField(max_length=15)
    email = models.EmailField()
    result = models.CharField(max_length=255)# New field for the result image
    mri_image = models.ImageField(upload_to='mri_images/', null=True, blank=True)

    def __str__(self):
        return f'Appointment with {self.doctor_name} for {self.full_name}'


# class AppointmentReportPDF(WeasyTemplateResponseMixin, DetailView):
#     model = Appointment
#     template_name = 'Doctor/Doctor_dashboard/pdf_report.html'
#     # The filename for the download PDF
#     pdf_filename = 'appointment_report.pdf'