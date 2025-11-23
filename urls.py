from django.contrib import admin
from cerebro import settings
from cerebro1 import views
from django.urls import path  # for URL patterns
import os  # for file paths
from django.conf.urls.static import static

# from cerebro1.models import AppointmentReportPDF

urlpatterns = [
    path('admin/', admin.site.urls),
    # First page displayed
    path('', views.Signupage, name='signup_page'),  
                                  # Path for Doctor 
    path('doctor-signup/', views.Doctor_SignUp, name='doctorsignup'),  # Path for Doctor signup  
    path('doctoreHome/', views.HomePage, name='dochome'),
    path('view-report/', views.ViewReport, name='viewreport'),
    # path('doctoreHome/submitreport/', views.submit_report, name='submitreport'),
    path('doctoreHome/submitreport/<int:appointment_id>/', views.submit_report, name='submitreport'),
    # path('complaint/', views.Complaint, name='complaint'),
    path('edit_profile/', views.Doctor_EditProfile, name='editprofile'),
    path('Doctor_complain/', views.Doctor_complaint_view, name='complaint'),
    path('feedback/', views.feedback_view, name='feedback'),
    path('diet/', views.diet_suggestion_view, name='diet'),
    path('Doctor-signin/', views.doctor_login_view, name='doctorlogin'), 
    path('Doctor-signin/', views.Doctor_login, name='doctorslogin'),  
    path('delete_report/<int:appointment_id>/', views.delete_report, name='delete_report'),
    path('download_report_pdf/', views.download_report_pdf, name='download_report_pdf'),
    path('doctor/delete/<int:doctor_id>/', views.doctor_delete_current, name='doctor_delete_profile'),  # Delete profile path
    path('logout/', views.doctor_logout, name='doctor_logout'),

    # User dashboard URL
    path('user-signup/',views.User_Signup, name='usersignup'),
    path('user-login/', views.User_Login_view, name='userlogin'),
    path('userHome/', views.UserHomePage, name='home'),
    path('user/upload-report/', views.upload_image, name='user_upload_report'),
    # path('user/view-report/', views.User_ViewReport, name='user_view_report'),
    path('user/health-report/', views.User_HealthReport, name='user_health_report'),
    path('user/history-report/', views.User_HistoryReport, name='user_history_report'),
    path('user/feedback/', views.Users_Feedback, name='user_feedback'),
    path('complaints/', views.User_Compalins, name='user_complaints'),
    path('user/EditProfile/', views.User_EditProfile, name='user_edit_profile'), 
    path('user/delete_user/<int:user_id>/', views.user_delete_current, name='user_delete_current'),
    path('user/upload-report/list_doctors/', views.doctor_list_view, name='list_doctors'),
    path('submit-user-report/<int:id>/', views.user_report_view, name='User_report'),
    path('view-diet/', views.view_diet, name='view_diet'),
    path('delete_suggestion/<int:suggestion_id>/', views.delete_suggestion, name='delete_suggestion'),
    path('user/view-report/', views.view_patient_reports, name='user_view_report'),
    path('reports/download/', views.download_patient_reports_pdf, name='download_patient_reports_pdf'),
    path('report/<int:report_id>/', views.view_single_report, name='view_single_report'),
    path('user/delete_report/<int:report_id>/', views.delete_patient_report, name='delete_patient_report'),
    path('logout/', views.user_logout, name='user_logout'),

    # other paths...
    # path('doctor/edit_profile/', views.Doctor_edit_profile_view, name='doctor_edit_profile'),
    # path('doctor/update_profile/', views.Doctor_EditProfile, name='doctor_update_profile'),
    # Admin dashboard URL
    path('Admin-login/', views.admin_login_view, name='administrationlogin'),
    path('admin-dashboard/', views.admin_dashboard_view, name='adminHome'),  
    path('dashboard/doctors/', views.Manage_doctors, name='manage_doctors'),
    path('dashboard/users/', views.Manage_users, name='manage_users'),
    path('dashboard/reports/', views.Manage_reports, name='manage_reports'),
    path('dashboard/complains/', views.Manage_complains, name='manage_complains'),
    path('dashboard/feedback/', views.Manage_feedback, name='manage_feedback'),
    path('delete_complaint/<str:complaint_type>/<int:complaint_id>/', views.delete_complaint, name='delete_complaint'),
    path('review_user_complaint/<int:complaint_id>/', views.review_user_complaint, name='review_user_complaint'),
    path('review_doctor_complaint/<int:complaint_id>/', views.review_doctor_complaint, name='review_doctor_complaint'),
    path('update_doctor/', views.update_doctor, name='update_doctor'),  
    path('delete_doctor/', views.delete_doctor, name='delete_doctor'),
    path('update_user/', views.update_user, name='update_user'),
    path('delete_user/', views.delete_user, name='delete_user'),
    path('submit_review/<int:complaint_id>/<str:user_type>/', views.submit_review_view, name='submit_review'),
    # path('view_review/<int:complaint_id>/<str:user_type>/', views.complaint_view, name='view_review'),
    path('doctor/reviews/', views.doctor_complaint_review_view, name='doctor_reviews'),
    path('user/reviews/', views.user_complaint_review_view, name='user_reviews'),
    path('delete_complaint/<str:complaint_type>/<int:complaint_id>/', views.delete_complaint, name='delete_complaint'),
    # path('download_report_pdf/<int:pk>/', AppointmentReportPDF.as_view(), name='download_report_pdf'),
    path('view_appointment/<int:appointment_id>/', views.view_appointment, name='view_appointment'),
    path('delete_appointment/<int:appointment_id>/', views.delete_appointment, name='delete_appointment'),
    path('logout/', views.admin_logout, name='admin_logout'),
    # AI Function URL
    # path('upload/', views.upload_image, name='upload_image'),
    # path('manage_users/', views.manage_users, name='manage_users'),  # URL for manage_users

] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)