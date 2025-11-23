from django import forms
from django.contrib import admin
from cerebro1.models import AdminUser, Appointment, ComplaintReview, DietSuggestion, Doctor, Doctor_Complaint, Doctor_Feedback,PatientReport, User_Complaint, User_Feedback, User_customer
from cerebro1.models import User


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display=['id','doctor_name', 'doctor_email', 'doctor_specialization', 
            'doctor_contactinfo', 'doctor_researchPublications']
@admin.register(User_customer)
class UserAdmin(admin.ModelAdmin):
    list_display=['id','username','email','user_password']

@admin.register(AdminUser)
class AdminUserAdmin(admin.ModelAdmin):
    list_display=['id','admin_name','admin_password']
    
@admin.register(PatientReport)
class DoctorSubmitReport(admin.ModelAdmin):
    list_display=[ 'first_name', 'email', 'age', 'gender', 'phone_number', 'address', 
                  'physician_first_name', 'physician_last_name', 'diagnosis_date', 
                  'diagnosis_type', 'tumor_class', 'medication', 'suggestions']
    
@admin.register(Doctor_Complaint)
class Freelancer_ComplaintAdmin(admin.ModelAdmin):
    list_display = ['id','name',  'message']

@admin.register(Doctor_Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ['id','name',  'message','rating']
    search_fields = ['name', 'message']
    list_filter = ['rating']

class DietSuggestionAdmin(admin.ModelAdmin):
    list_display = ('tumor_class', 'diet_suggestion', 'patient' , 'doctor')  # Adjust this based on your model fields

admin.site.register(DietSuggestion, DietSuggestionAdmin)

@admin.register(User_Feedback)
class FeedbackUserAdmin(admin.ModelAdmin):
    list_display = ['id', 'user_name', 'user_message', 'rating']
    search_fields = ['user_name', 'user_message']
    list_filter = ['rating']
# @admin.register(User_Feedback)
# class FeedbackUser(admin.ModelAdmin):
#     list_display = ['id','user_name',  'user_message']
@admin.register(User_Complaint)
class UserComplain(admin.ModelAdmin):
    list_display = ['id','username',  'user_message']

admin.site.register(ComplaintReview)

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('doctor_name', 'full_name', 'dob', 'gender', 'phone_number', 'email')
    # search_fields = ('doctor_name', 'full_name')
