from datetime import date
import json
from django.http import HttpResponseBadRequest, JsonResponse
from django.shortcuts import get_object_or_404, render, HttpResponse, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
# from weasyprint import HTML
from .forms import AdminLoginForm, AppointmentForm, DietSuggestionForm, Doctor_ComplaintForm, Doctor_FeedbackForm, Doctor_Login_Form, Doctor_Signup_form, DoctorForm, PatientReportForm, User_ComplaintForm, User_FeedbackForm,User_Signup_Form, User_Login_Form, UserEditProfileForm
from .models import AdminUser, Appointment, ComplaintReview, DietSuggestion, Doctor, Doctor_Complaint, Doctor_Feedback, PatientReport , User_Complaint, User_Feedback, User_customer
from django.contrib.auth.hashers import check_password
from django.http import JsonResponse
from django.contrib.auth.hashers import make_password
from django.core.mail import send_mail
from cerebro1.models import User_customer  # Adjust as per your app structure
from django.template.loader import get_template
from xhtml2pdf import pisa
from reportlab.lib.pagesizes import letter
from django.http import HttpResponse
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from django.shortcuts import get_object_or_404
from django.http import FileResponse
from reportlab.pdfgen import canvas
from io import BytesIO
from .models import PatientReport, User_customer  # Import your models
from django.contrib.auth.decorators import login_required

from django.http import FileResponse
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from io import BytesIO
from reportlab.lib.units import inch
import os
import numpy as np
import tensorflow as tf
from django.shortcuts import render
from django.core.files.storage import default_storage
from tensorflow.keras.preprocessing import image
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.views.decorators.cache import cache_control






# -------------------------------Display Doctor Views-------------------------------------------------
def Signupage(request):
    return render(request, 'signupage.html')

def Doctor_login(request):
    if request.method == 'POST':
        doctor_name = request.POST.get('doctor_name')
        doctor_password = request.POST.get('doctor_password')
    
        DoctorUser = authenticate(request, doctor_name=doctor_name, doctor_password=doctor_password)
        if DoctorUser is not None:
            login(request, DoctorUser)
            return redirect('dochome')
        else:
            messages.error(request, 'Username or Password is Invalid!!!')
    return render(request, 'Doctor_login.html')

def doctor_login_view(request):
    print("Doctor login view accessed.")
    if request.method == 'POST':
        form = Doctor_Login_Form(request.POST)
        if form.is_valid():
            doctor_name = form.cleaned_data['doctor_name']
            doctor_password = form.cleaned_data['doctor_password']

            # Fetch the doctor from the database
            doctor = Doctor.objects.filter(doctor_name=doctor_name).first()
            if doctor:
                # Check if the password matches
                if check_password(doctor_password, doctor.doctor_password):
                    # Store doctor ID and name in session
                    request.session['doctor_id'] = doctor.id
                    request.session['doctor_name'] = doctor.doctor_name
                    # login(request, doctor) 
                    # messages.success(request, 'Login successful!')
                    return redirect('dochome')
                else:
                    messages.error(request, 'Invalid password.')
            else:
                messages.error(request, 'Invalid Email Or Password.')
    else:
        form = Doctor_Login_Form()

    return render(request, 'Doctor_login.html', {'form': form})

# @login_required
# @cache_control(no_cache=True, must_revalidate=True, no_store=True)  # Ensures no caching
def doctor_logout(request):
    request.session.flush() 
    return redirect('signup_page')

def Doctor_SignUp(request):
    if request.method == 'POST':
        form = Doctor_Signup_form(request.POST)
        if form.is_valid():
            doctor = form.save(commit=False)

            # Hash the password before saving to the database
            doctor.doctor_password = make_password(form.cleaned_data['doctor_password'])
            print(f"Hashed password: {doctor.doctor_password}") 
            doctor.save()

            messages.success(request, 'Doctor registered successfully. Please log in.')
            return redirect('doctorlogin')
        else:
            messages.error(request, 'Form is invalid. Please check the inputs.')
    else:
        form = Doctor_Signup_form()

    return render(request, 'Doctor_SignUp.html', {'form': form})

def calculate_age(dob):
    today = date.today()
    age = today.year - dob.year
    if (today.month, today.day) < (dob.month, dob.day):
        age -= 1
    return age


model = tf.keras.models.load_model('cerebro1/model/inceptionv3_model.h5')

def upload_image(request):
    if request.method == 'POST' and request.FILES['image']:
        # Save the uploaded image
        image_file = request.FILES['image']
        file_name = default_storage.save(os.path.join('user/upload-report/', image_file.name), image_file)

        # Construct full path of the image
        img_path = os.path.join(settings.MEDIA_ROOT, file_name)

        # Preprocess the image
        img = image.load_img(img_path, target_size=(299, 299))
        img_array = image.img_to_array(img)
        img_array = np.expand_dims(img_array, axis=0)
        img_array /= 255.0  # Rescale pixel values

        # Make the prediction
        predictions = model.predict(img_array)
        predicted_class = np.argmax(predictions, axis=1)[0]

        # Check for tumor presence and tumor type
        if predicted_class == 2:
            # No tumor detected
            predictionss = 'No Tumor Found'
            tumor_grade = 'No grade'
        else:
            # Tumor detected, now classify it
            predictionss = 'Tumor Found'

            # Determine the type of tumor
            if predicted_class == 0:
                tumor_grade = 'Glioma Tumor  found in the cerebrum'  # Gliomas are often aggressive

            elif predicted_class == 1:
                tumor_grade = 'Meningioma Tumor found in the meninges (cerebellum)'  # Most meningiomas are benign, some atypical ones may be Grade 2

            elif predicted_class == 3:
                tumor_grade = 'Pituitary Tumor found in the pituitary gland'  # Most pituitary tumors are benign adenomas (Grade 1)

        # Delete the image after prediction (optional)
        default_storage.delete(file_name)

        # Render the results on the frontend, displaying whether a tumor was found and its type
        return render(request, 'User/User_dashboard/Upload.html', {
            'predicted_class': predictionss,
            'tumor_grade': tumor_grade
        })

    return render(request, 'User/User_dashboard/Upload.html')


# def upload_image(request):
#     if request.method == 'POST' and request.FILES['image']:
#         # Save the uploaded image
#         image_file = request.FILES['image']
#         file_name = default_storage.save(os.path.join('user/upload-report/', image_file.name), image_file)

#         # Construct full path of the image
#         img_path = os.path.join(settings.MEDIA_ROOT, file_name)

#         # Preprocess the image
#         img = image.load_img(img_path, target_size=(299, 299))
#         img_array = image.img_to_array(img)
#         img_array = np.expand_dims(img_array, axis=0)
#         img_array /= 255.0  # Rescale pixel values

#         # Make the prediction
#         predictions = model.predict(img_array)
#         predicted_class = np.argmax(predictions, axis=1)[0]

#         # Assign tumor type and grade
#         if predicted_class == 0:
#             predictionss = 'Glioma Tumor found in the cerebrum'
#             tumor_grade = 'Grade 3 or 4'  # Gliomas are often aggressive

#         elif predicted_class == 1:
#             predictionss = 'Meningioma Tumor found in the meninges (cerebellum)'
#             tumor_grade = 'Grade 1 or 2'  # Most meningiomas are benign, some atypical ones may be Grade 2

#         elif predicted_class == 2:
#             predictionss = 'No Tumor Detected'
#             tumor_grade = 'No grade'

#         elif predicted_class == 3:
#             predictionss = 'Pituitary Tumor found in the pituitary gland'
#             tumor_grade = 'Grade 1'  # Most pituitary tumors are benign adenomas (Grade 1)

#         # Delete the image after prediction (optional)
#         default_storage.delete(file_name)

#         # Render the results on the frontend, displaying both tumor type and grade
#         return render(request, 'User/User_dashboard/Upload.html', {
#             'predicted_class': predictionss,
#             'tumor_grade': tumor_grade
#         })

#     return render(request, 'User/User_dashboard/Upload.html')

# def submit_report(request, appointment_id):
#     appointment = get_object_or_404(Appointment, id=appointment_id)
    
#     # Pre-fill form fields with appointment data
#     initial_data = {
#         'first_name': appointment.full_name,
#         'age': calculate_age(appointment.dob),
#         'gender': appointment.gender,
#         'address': appointment.address,
#         'phone_number': appointment.phone_number,
#         'email': appointment.email,
#     }

#     if request.method == 'POST':
#         form = PatientReportForm(request.POST)
#         if form.is_valid():
#             form.save()
#             messages.success(request, 'Report submitted successfully.')
#             return redirect('viewreport')
#     else:
#         form = PatientReportForm(initial=initial_data)

#     return render(request, 'Doctor/Doctor_dashboard/Repots.html', {
#         'form': form,
#         'initial_data': initial_data  # Make sure initial_data is passed to the template
#     })

def submit_report(request, appointment_id):
    # Retrieve the appointment instance
    appointment = get_object_or_404(Appointment, id=appointment_id)

    # Pre-fill form fields with appointment data
    initial_data = {
        'first_name': appointment.full_name,
        'age': calculate_age(appointment.dob),
        'gender': appointment.gender,
        'address': appointment.address,
        'phone_number': appointment.phone_number,
        'email': appointment.email,
    }

    if request.method == 'POST':
        form = PatientReportForm(request.POST)
        if form.is_valid():
            # Save the form but don't commit to the database yet
            report = form.save(commit=False)
            # Add the related user and other fields
            # report.user = appointment.full_name  # Ensure appointment.user is valid
            report.save()
            messages.success(request, 'Report submitted successfully.')
            return redirect('viewreport')
        else:
            # Show form errors for debugging
            messages.error(request, 'There was an error with your submission. Please check the form fields.')
    else:
        form = PatientReportForm(initial=initial_data)

    return render(request, 'Doctor/Doctor_dashboard/Repots.html', {
        'form': form,
        'initial_data': initial_data
    })
# def submit_report(request, appointment_id):
#     appointment = get_object_or_404(Appointment, id=appointment_id)
    
#     # Pre-fill form fields with appointment data
#     initial_data = {
#         'first_name': appointment.full_name,
#         'age': calculate_age(appointment.dob),
#         'gender': appointment.gender,
#         'address': appointment.address,
#         'phone_number': appointment.phone_number,
#         'email': appointment.email,
#     }

#     if request.method == 'POST':
#         form = PatientReportForm(request.POST)
#         if form.is_valid():
#             form.save()
#             # messages.success(request, 'Report submitted successfully.')
#             return redirect('viewreport')
#     else:
#         form = PatientReportForm(initial=initial_data)

#     return render(request, 'Doctor/Doctor_dashboard/Repots.html', {
#         'form': form,
#         'initial_data': initial_data  # Make sure initial_data is passed to the template
#     })

# def submit_report(request):
#     if request.method == 'POST':
#         form = PatientReportForm(request.POST)
#         if form.is_valid():
#             form.save()  # Save the form data to the database
#             messages.success(request, 'Report submitted successfully.')
#             return redirect('submitreport')  # Redirect to the same page after submission
#         else:
#             # Add debug information for form errors
#             print(form.errors)  # Check the form errors in the console or logs
#             messages.error(request, 'There was an error with your submission.')
#     else:
#         form = PatientReportForm()

#     # Fetch all patient reports to display them
#     reports = PatientReport.objects.all()

#     return render(request, 'Doctor/Doctor_dashboard/Repots.html', {'form': form, 'reports': reports})

def HomePage(request):
    return render(request, 'Doctor/Doctor_dashboard/dochome.html')

def UserHomePage(request):
    return render(request, 'User/User_dashboard/home.html')

# @login_required(login_url='/Doctor-signin/view-report/')

def ViewReport(request):
    # Fetch the logged-in doctor's name from the session
    doctor_name = request.session.get('doctor_name')

    if not doctor_name:
        return redirect('doctor_login')  # Redirect to login if no doctor_name in session

    # Get the appointments related to the logged-in doctor
    appointments = Appointment.objects.filter(doctor_name=doctor_name)

    context = {
        'appointments': appointments
    }
    
    return render(request, 'Doctor/Doctor_dashboard/viewreport.html', context)

@login_required
def download_report_pdf(request):
    # Fetch the logged-in doctor's name from the session
    doctor_name = request.session.get('doctor_name')

    if not doctor_name:
        return redirect('doctor_login')

    # Fetch the appointments related to the doctor
    appointments = Appointment.objects.filter(doctor_name=doctor_name)

    # Render the PDF
    template_path = 'Doctor/Doctor_dashboard/pdf_report_template.html'
    context = {'appointments': appointments}
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="appointment_report.pdf"'
    
    # Render the template into PDF
    template = get_template(template_path)
    html = template.render(context)
    pisa_status = pisa.CreatePDF(html, dest=response)

    if pisa_status.err:
        return HttpResponse('We had some errors with the report generation.')
    
    return response

def delete_report(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)
    if request.method == 'POST':
        appointment.delete()
        return redirect('viewreport')  # Redirec

def SubmitReport(request):
    return render(request, 'Doctor/Doctor_dashboard/Repots.html')

# @login_required
def Doctor_complaint_view(request):
    # Check if doctor is logged in by verifying the session
    doctor_id = request.session.get('doctor_id')

    if not doctor_id:
        messages.error(request, "Please log in to file a complaint.")
        return redirect('doctorslogin')

    # Get the current logged-in doctor's information
    doctor = Doctor.objects.get(id=doctor_id)

    if request.method == 'POST':
        form = Doctor_ComplaintForm(request.POST)

        if form.is_valid():
            # Create a new complaint and save it
            complaint = Doctor_Complaint()
            complaint.name = doctor.doctor_name  # Set the doctor's name
            complaint.message = form.cleaned_data['message']
            complaint.save()

            # Check if it's an AJAX request
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'success': True, 'message': 'Complaint submitted successfully!'})

            messages.success(request, "Complaint submitted successfully!")
            return redirect('complaint')
        else:
            # Log form errors if form is invalid
            errors = form.errors.as_json()
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'message': 'There was an error in your complaint.', 'errors': errors})
            messages.error(request, "There was an error in your complaint. Please correct the errors below.")
    
    else:
        form = Doctor_ComplaintForm()

    # Render the complaint form with the doctor's name
    return render(request, 'Doctor/Doctor_dashboard/complaint.html', {'form': form, 'doctor': doctor})

# @login_required
def feedback_view(request):
    if request.method == 'POST':
        form = Doctor_FeedbackForm(request.POST)
        if form.is_valid():
            feedback = form.save(commit=False)
            feedback.name = request.session.get('doctor_name', 'Anonymous')  # Autofill name from session
            feedback.rating = request.POST.get('rating')  # Get rating from POST request
            feedback.save()
            messages.success(request, 'Thank you for your feedback!')

            # Handle AJAX and non-AJAX requests
            # if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            #     return JsonResponse({'success': True, 'message': 'Thank you for your feedback!'})
            # else:
            #     messages.success(request, 'Thank you for your feedback!')
            return redirect('feedback')
        # else:
        #     if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        #         return JsonResponse({'success': False, 'message': form.errors.as_json()})
    else:
        # Autofill the name field from session if doctor is logged in
        initial_data = {'name': request.session.get('doctor_name', '')}
        form = Doctor_FeedbackForm(initial=initial_data)

    return render(request, 'Doctor/Doctor_dashboard/Feedback.html', {'form': form}) 

# def diet_suggestion_view(request):
#     # Retrieve the current doctor instance (assuming you have a way to get the logged-in doctor)
#     current_doctor = Doctor.objects.get(id=request.session.get('doctor_id'))

#     # Fetch patients who have appointments with the current doctor
#     appointments = []
#     if current_doctor:
#         # Use the doctor's name to filter appointments
#         appointments = Appointment.objects.filter(doctor_name=current_doctor.doctor_name)
    
#     # Handle the form submission
#     if request.method == 'POST':
#         form = DietSuggestionForm(request.POST, appointments=appointments)  # Pass appointments to the form
#         if form.is_valid():
#             # Save the diet suggestion but don't commit to the database yet
#             diet_suggestion = form.save(commit=False)
#             diet_suggestion.doctor = current_doctor.doctor_name  # Set the doctor name from the logged-in doctor
#             diet_suggestion.save()  # Now save the instance to the database
#             messages.success(request, 'Diet submitted successfully.')
#             return redirect('diet')
#         else:
#             print("Form errors:", form.errors)  # Debug statement to print form errors
#             messages.error(request, 'There was an error with your submission.')
#     else:
#         form = DietSuggestionForm(appointments=appointments)  # Pass the list of appointments to the form

#     return render(request, 'Doctor/Doctor_dashboard/Diet.html', {'form': form, 'patients': appointments})  # Pass the appointments directly for rendering

# def diet_suggestion_view(request):
#     # Retrieve the doctor ID from the session
#     doctor_id = request.session.get('doctor_id')

#     # Get the current doctor instance
#     if doctor_id:
#         current_doctor = Doctor.objects.get(id=doctor_id)
#     else:
#         current_doctor = None

#     # Fetch patients who have appointments with the current doctor
#     appointments = []
#     if current_doctor:
#         # Use the doctor's name to filter appointments
#         appointments = Appointment.objects.filter(doctor_name=current_doctor.doctor_name)
    
#     patients = [appointment.full_name for appointment in appointments]

#     # Handle the form submission
#     if request.method == 'POST':
#         form = DietSuggestionForm(request.POST, appointments=appointments)  # Pass appointments to the form
#         if form.is_valid():
#             # Save the patient name from the form
#             diet_suggestion = form.save(commit=False)  # Create the instance but don't save it yet
            
#             # Get the selected patient from the form
#             selected_patient = request.POST.get('patient')  
#             print(f"Selected Patient: {selected_patient}")  # Debug statement
            
#             # Save the selected patient to the diet suggestion instance
#             diet_suggestion.patient = selected_patient
#             diet_suggestion.doctor = current_doctor.doctor_name  # Set the doctor name before saving
#             diet_suggestion.save()  # Now save the instance to the database
#             messages.success(request, 'Diet submitted successfully.')
#             return redirect('diet') 
#         else:
#             print("Form errors:", form.errors)  # Debug statement to print form errors
#             messages.error(request, 'There was an error with your submission.')
#     else:
#         form = DietSuggestionForm(appointments=appointments)  # Pass the list of appointments to the form

#     return render(request, 'Doctor/Doctor_dashboard/Diet.html', {'form': form, 'patients': patients, 'current_doctor': current_doctor})  # Pass current_doctor to the template

def diet_suggestion_view(request):
    # Retrieve the doctor ID from the session
    doctor_id = request.session.get('doctor_id')

    # Get the current doctor instance
    if doctor_id:
        current_doctor = Doctor.objects.get(id=doctor_id)
    else:
        current_doctor = None

    # Fetch patients who have appointments with the current doctor
    appointments = []
    if current_doctor:
        appointments = Appointment.objects.filter(doctor_name=current_doctor.doctor_name)

    # Collect patient names from appointments
    patients = [appointment.full_name for appointment in appointments]
    
    # Handle the form submission
    if request.method == 'POST':
        form = DietSuggestionForm(request.POST, appointments=appointments)  # Pass appointments to the form
        print(f"Form submitted with patient: {request.POST.get('patient')}")
        print(f"Available patient choices: {form.fields['patient'].choices}")
        if form.is_valid():
            # Save the patient name from the form
            diet_suggestion = form.save(commit=False)  # Create the instance but don't save it yet
            
            # Get the selected patient from the form
            selected_patient = request.POST.get('patient')  
            print(f"Selected Patient: {selected_patient}")  # Debug statement
            
            # Save the selected patient to the diet suggestion instance
            diet_suggestion.patient = selected_patient
            diet_suggestion.doctor = current_doctor.doctor_name  # Set the doctor name before saving
            diet_suggestion.save()  # Now save the instance to the database
            messages.success(request, 'Diet submitted successfully.')
            return redirect('diet') 
        else:
            print("Form errors:", form.errors)  # Debug statement to print form errors
            messages.error(request, 'There was an error with your submission.')
    else:
        form = DietSuggestionForm(appointments=appointments)  # Pass the list of appointments to the form

    return render(request, 'Doctor/Doctor_dashboard/Diet.html', {'form': form, 'patients': patients, 'current_doctor': current_doctor})  # Pass current_doctor to the template

# @login_required
# def Doctor_EditProfile(request):
    # Fetch the doctor using the ID stored in the session
    doctor_id = request.session.get('doctor_id')
    doctor = get_object_or_404(Doctor, id=doctor_id)

    if request.method == 'POST':
        form = DoctorForm(request.POST, instance=doctor)
        if form.is_valid():
            form.save()
            return JsonResponse({'success': True, 'message': 'Profile updated successfully.'})
        else:
            return JsonResponse({'success': False, 'message': 'Error updating profile.', 'errors': form.errors})
    else:
        form = DoctorForm(instance=doctor)  # Pre-fill the form with existing data

    return render(request, 'Doctor/Doctor_dashboard/editprofile.html', {'form': form})

def Doctor_EditProfile(request):
    doctor_id = request.session.get('doctor_id')  # Get doctor ID from session
    doctor = get_object_or_404(Doctor, id=doctor_id)  # Fetch doctor object

    if request.method == 'POST':
        form = DoctorForm(request.POST, instance=doctor)  # Bind form with doctor instance
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('editprofile')  # Redirect after successful edit
    else:
        form = DoctorForm(instance=doctor)  # Pre-fill form with doctor's data

    return render(request, 'Doctor/Doctor_dashboard/editprofile.html', {'doctor': doctor, 'form': form})  # Pass doctor to template

# @login_required
def doctor_delete_current(request, doctor_id):
    if request.method == 'POST':
        doctor = get_object_or_404(Doctor, id=doctor_id)  # Fetch doctor to delete
        doctor.delete()
        messages.success(request, 'Your profile has been deleted successfully.')
        return redirect('signup_page')  # Redirect to signup or login page
    else:
        messages.error(request, 'Invalid request method.')
        return redirect('dochome')  # Redirect to a safe page if not POST


#---------------------------------------User Views-------------------------------------

def User_Signup(request):
    if request.method == 'POST':
        form = User_Signup_Form(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.user_password = form.cleaned_data['user_password']  # Hash the password using set_password
            user.save()
            print(user)
            messages.success(request, 'User registered successfully. Please log in.')
            return redirect('userlogin')
        else:
            print(form.errors)
            # messages.error(request, 'Form is invalid. Please check the inputs.')
    else:
        form = User_Signup_Form()

    return render(request, 'User_Signup.html', {'form': form})

def User_Login_view(request):
    if request.method == 'POST':
        form = User_Login_Form(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            user_password = form.cleaned_data['user_password']

            # Authenticate user (custom since we're not using Django's built-in user system)
            user_customer = User_customer.objects.filter(username=username).first()

            if user_customer and user_customer.user_password == user_password:
                # Set the session with the user's ID
                request.session['user_id'] = user_customer.id
                request.session['username'] = user_customer.username
                request.session['email'] = user_customer.email
                # messages.success(request, 'Login Successfully.')
                return redirect('home')  # Redirect to complaints page after login
            else:
                messages.error(request, 'Invalid username or password.')
        else:
            print(form.errors)
            messages.error(request, 'Form is invalid. Please check the inputs.')
    else:
        form = User_Login_Form()

    return render(request, 'user_login.html', {'form': form})


def user_logout(request):
    request.session.flush() 
    return redirect('signup_page')


# def User_UploadReport(request):

#     return render(request, 'User/User_dashboard/Upload.html')

def user_report_view(request, id):
    # Check if user_id exists in session
    if 'user_id' not in request.session:
        print("No user in session. Redirecting to login.")
        return redirect('userlogin')  # Redirect to login if session is invalid

    # Get the logged-in user
    try:
        custom_user = User_customer.objects.get(id=request.session['user_id'])
        print(f"Logged-in user: {custom_user.username}")
    except User_customer.DoesNotExist:
        print("User does not exist. Redirecting to login.")
        return redirect('login')  # Redirect if the user is not found

    # Get the doctor using the id from the URL
    try:
        doctor = Doctor.objects.get(id=id)
    except Doctor.DoesNotExist:
        print("Doctor not found. Redirecting to list doctors.")
        return redirect('list_doctors')  # Redirect if the doctor is not found

    if request.method == 'POST':
        print("POST Data Received:", request.POST)
        print("FILES Data Received:", request.FILES)
        
        form = AppointmentForm(request.POST, request.FILES)  # Handle POST data and files
        if form.is_valid():
            print("Form is valid. Saving appointment.")
            appointment = form.save(commit=False)  # Create an Appointment object but don't save it yet
            appointment.doctor_name = doctor.doctor_name  # Set doctor's name
            appointment.full_name = custom_user.username  # Set full name from logged-in user
            appointment.save()  # Save the appointment to the database
            messages.success(request, 'Diagnosis Report Submitted Successfully.!')
            return redirect('User_report', id)  # Change this to your success URL
        else:
            print("Form is not valid. Errors:", form.errors)  # Log form errors for debugging
    else:
        form = AppointmentForm(initial={'full_name': custom_user.username})  # Pre-fill full_name with username

    # Prepare the context with user, doctor, and form data
    context = {
        'form': form,
        'username': custom_user.username,
        'email': custom_user.email,
        'doctor_name': doctor.doctor_name,  # Pass doctor's name to the template
        'id': id  # Pass doctor ID to the template for the form action
    }

    return render(request, 'User/User_dashboard/Userreport.html', context)

def delete_patient_report(request, report_id):
    if request.method == "POST":
        try:
            # Fetch the report to delete, or raise a 404 if not found
            report = get_object_or_404(PatientReport, id=report_id)
            
            # Debugging print statements
            print(f"Attempting to delete report: ID {report_id}")
            print(f"Report found for deletion: {report}")
            
            # Delete the report
            report.delete()
            
            # Display a success message after deletion
            messages.success(request, "Report deleted successfully.")
        except Exception as e:
            # Handle any exceptions during deletion
            messages.error(request, f"Error deleting report: {str(e)}")
        
        # Redirect back to the view_patient_reports page
        return redirect('user_view_report')
    else:
        # If the request method isn't POST, show an error message
        messages.error(request, "Invalid request method.")
        return redirect('user_view_report')


# def generate_pdf_view(request, report_id):
#     report = get_object_or_404(PatientReport, id=report_id)
#     logged_in_user = request.session.get('username')  # Assuming session management

#     # Check if the logged-in user matches the report's first name (or any other unique identification)
#     if logged_in_user and logged_in_user == report.first_name:
#         # Generate PDF
#         html_string = render_to_string('report_pdf_template.html', {'report': report})
#         pdf = HTML(string=html_string).write_pdf()

#         # Return as downloadable PDF
#         response = HttpResponse(pdf, content_type='application/pdf')
#         response['Content-Disposition'] = f'inline; filename="report_{report_id}.pdf"'
#         return response
#     else:
#         return HttpResponse("You are not authorized to view this report", status=403)
# @login_required



def view_patient_reports(request):
    # Assuming the 'username' is stored in the session after login
    if 'username' not in request.session:
        user_customer = User_customer.objects.get(user=request.user)  # Adjust as per your relationship
        request.session['username'] = user_customer.username

    # Now, retrieve the username from the session
    username = request.session['username']
    print(f"Current username from session: {username}")  # Print the username

    # Filter PatientReport based on the username from the session
    reports = PatientReport.objects.filter(first_name=username)  # Filter by username
    print(f"Number of reports found: {reports.count()}")  # Print the number of reports found

    # Optional: Filter by first_name if passed through GET parameters
    first_name_query = request.GET.get('first_name', '')
    if first_name_query:
        reports = reports.filter(first_name__icontains=first_name_query)
        print(f"Filtered reports based on first name '{first_name_query}': {reports.count()}")  # Print the count after filtering

    # Print details of each report for debugging
    for report in reports:
        print(f"Report ID: {report.id}, First Name: {report.first_name}, Email: {report.email}, "
              f"Physician: {report.physician_first_name} {report.physician_last_name}")

    return render(request, 'User/User_dashboard/report.html', {'reports': reports})

# @login_required
def view_single_report(request, report_id):
    # Get the specific report by ID
    report = get_object_or_404(PatientReport, id=report_id)

    # Render a new template that shows the full report details
    return render(request, 'User/User_dashboard/single_report.html', {'report': report})

def download_patient_reports_pdf(request):
    # Retrieve the username from the session
    if 'username' not in request.session:
        user_customer = User_customer.objects.get(user=request.user)
        request.session['username'] = user_customer.username

    username = request.session['username']
    reports = PatientReport.objects.filter(first_name=username)

    first_name_query = request.GET.get('first_name', '')
    if first_name_query:
        reports = reports.filter(first_name__icontains=first_name_query)

    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter

    # Add the logo at the top
    logo_path = "A:/FYP/cancer/cancer/cerebro1/static/images/logo.jpeg"  # Adjust this path as needed
    p.drawImage(logo_path, inch, height - inch - 32, width=100, height=100)

    # Header section with hospital details
    p.setFont("Helvetica-Bold", 18)
    p.drawString(180, height - 80, "Patient Report")
    p.line(50, height - 90, width - 50, height - 90)

    p.setFont("Helvetica", 12)
    p.drawString(width - 300, height - 60, "CerebroCare")
    p.drawString(width - 300, height - 72, "123 Health Ave, Brain City, Neurostate, 56789")
    p.drawString(width - 300, height - 85, "Phone: (123) 456-7890 | Email: info@cerebrocare.com")

    y_position = height - 140

    # Iterate through each report
    for report in reports:
        if y_position <= 100:
            p.showPage()
            y_position = height - 130

        # Top Right Info
        p.setFont("Helvetica-Bold", 12)
        p.drawString(400, y_position, f"Doctor Name: Dr. {report.physician_first_name} {report.physician_last_name}")
        p.drawString(400, y_position - 20, f"Patient Name: {report.first_name}")
        y_position -= 40

        # Info Table section
        p.drawString(100, y_position, "Patient Details")
        y_position -= 20
        p.line(100, y_position, width - 100, y_position)
        y_position -= 20
        p.setFont("Helvetica", 12)

        # Detailed report in table-like format
        details = [
            ("Gender", report.gender),
            ("Age", report.age),
            ("Email", report.email),
            ("Phone Number", report.phone_number),
            ("Address", report.address),
            ("Date of Diagnosis", report.diagnosis_date.strftime("%Y-%m-%d") if report.diagnosis_date else "N/A"),
            ("Diagnosis Type", report.diagnosis_type),
            ("Medication Required", report.medication),
            ("Suggestions", report.suggestions)
        ]

        for label, value in details:
            p.drawString(100, y_position, f"{label}:")
            p.drawString(250, y_position, str(value))
            y_position -= 20

        y_position -= 40
        p.line(50, y_position, width - 50, y_position)
        y_position -= 20

    p.showPage()
    p.save()

    buffer.seek(0)
    return FileResponse(buffer, as_attachment=True, filename='patient_reports.pdf')



# @login_required
# def download_patient_reports_pdf(request):
#     # Retrieve the username from the session
#     if 'username' not in request.session:
#         user_customer = User_customer.objects.get(user=request.user)
#         request.session['username'] = user_customer.username

#     username = request.session['username']

#     # Filter PatientReport based on the username from the session
#     reports = PatientReport.objects.filter(first_name=username)

#     # Optional: Filter by first_name if passed through GET parameters
#     first_name_query = request.GET.get('first_name', '')
#     if first_name_query:
#         reports = reports.filter(first_name__icontains=first_name_query)

#     # Create a BytesIO buffer to hold the PDF data
#     buffer = BytesIO()

#     # Create a PDF object using the buffer and set the page size
#     p = canvas.Canvas(buffer, pagesize=letter)
#     width, height = letter

#     # Add the logo at the top
#     logo_path = "A:\FYP\cancer\cancer\cerebro1\static\images\logo.jpeg"  # Ensure this is the correct static path
#     p.drawImage(logo_path, inch, height - inch - 92, width=100, height=100)  # Adjust the logo position and size

#     # Title for the report
#     p.setFont("Helvetica-Bold", 18)
#     p.drawString(200, height - 80, "Patient Report Summary")
#     p.line(50, height - 90, width - 50, height - 90)  # Draw a line under the title

#     # Set initial position for content
#     y_position = height - 130

#     # Iterate through each report and add its details to the PDF
#     p.setFont("Helvetica", 12)

#     for report in reports:
#         if y_position <= 100:  # If y-position is too low, create a new page
#             p.showPage()
#             y_position = height - 130

#         # Add report details with improved formatting
#         p.setFont("Helvetica-Bold", 12)
#         p.drawString(100, y_position, f"Physician: Dr. {report.physician_first_name} {report.physician_last_name}")
#         p.setFont("Helvetica", 12)
#         y_position -= 20
#         p.drawString(100, y_position, f"Patient Name: {report.first_name}")
#         y_position -= 20
#         p.drawString(100, y_position, f"Email: {report.email}")
#         y_position -= 20
#         p.drawString(100, y_position, f"Age: {report.age}")
#         y_position -= 20
#         p.drawString(100, y_position, f"Gender: {report.gender}")
#         y_position -= 20
#         p.drawString(100, y_position, f"Phone Number: {report.phone_number}")
#         y_position -= 20
#         p.drawString(100, y_position, f"Address: {report.address}")
#         y_position -= 20
#         p.drawString(100, y_position, f"Date of Diagnosis: {report.diagnosis_date}")
#         y_position -= 20
#         p.drawString(100, y_position, f"Diagnosis Type: {report.diagnosis_type}")
#         y_position -= 20
#         p.drawString(100, y_position, f"Medication : {report.medication}")
#         y_position -= 20
#         p.drawString(100, y_position, f"Suggestion: {report.suggestions}")

#         # Draw a separating line between each report
#         y_position -= 40
#         p.line(50, y_position, width - 50, y_position)
#         y_position -= 20

#     # Finalize the PDF
#     p.showPage()
#     p.save()

#     # Move the buffer's position to the beginning
#     buffer.seek(0)

#     # Return the PDF as a downloadable file
#     return FileResponse(buffer, as_attachment=True, filename='patient_reports.pdf')

def User_HealthReport(request):
    return render(request, 'User/User_dashboard/Health.html')

# @login_required
def User_HistoryReport(request):
    # Check if the username is stored in the session
    if 'username' not in request.session:
        # If not in session, get it from the User_customer model
        user_customer = User_customer.objects.get(user=request.user)
        request.session['username'] = user_customer.username

    # Retrieve the username from the session
    username = request.session['username']

    # Fetch the reports associated with the logged-in user
    reports = PatientReport.objects.filter(first_name=username)
    emails = reports.values_list('email', flat=True)  # Extract all related emails
    appointments = Appointment.objects.filter(email__in=emails)

    # Pass the reports to the history template
    return render(request, 'User/User_dashboard/History.html', {'reports': reports,'appointments': appointments})

# @login_required
def Users_Feedback(request):
    user_id = request.session.get('user_id')
    user_customer = User_customer.objects.filter(id=user_id).first()
    if not user_customer:
        messages.error(request, 'User information not found. Please log in.')
        return redirect('userlogin')  # Redirect to login if the user is not found
    if request.method == 'POST':
        form = User_FeedbackForm(request.POST)
        if form.is_valid():
            user_feedback = form.save(commit=False)
            user_feedback.user_name = user_customer.username # Set user name
            user_feedback.rating = request.POST.get('rating', 0)  # Get rating value from hidden field
            user_feedback.save()

            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'success': True, 'message': 'Thank you for your feedback!'})
            else:
                return redirect('user_feedback')
        else:
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'message': form.errors})
    
    else:
        # Pre-fill the complaint form with the user's name and make it readonly
        form = User_FeedbackForm(initial={'user_name': user_customer.username})
        form.fields['user_name'].widget.attrs['readonly'] = True

    return render(request, 'User/User_dashboard/Feedback.html', {
        'form': form,
        'current_user': user_customer,  # Pass the logged-in user as 'current_user'
        'user_name': user_customer.username
    })

# @login_required
def User_Compalins(request):
    # Get user ID from session
    user_id = request.session.get('user_id')
    user_customer = User_customer.objects.filter(id=user_id).first()

    if not user_customer:
        messages.error(request, 'User information not found. Please log in.')
        return redirect('userlogin')  # Redirect to login if the user is not found

    if request.method == 'POST':
        form = User_ComplaintForm(request.POST)
        if form.is_valid():
            complaint = form.save(commit=False)
            # Automatically set the username from the logged-in user
            complaint.username = user_customer.username
            complaint.save()

            messages.success(request, 'Thank you for your complaint! It has been submitted successfully.')
            return redirect('user_complaints')
        else:
            messages.error(request, 'There was an error with your submission. Please correct the errors below.')
    else:
        # Pre-fill the complaint form with the user's name and make it readonly
        form = User_ComplaintForm(initial={'username': user_customer.username})
        form.fields['username'].widget.attrs['readonly'] = True

    return render(request, 'User/User_dashboard/complain.html', {
        'form': form,
        'current_user': user_customer,  # Pass the logged-in user as 'current_user'
        'username': user_customer.username
    })

# @login_required
def User_EditProfile(request):
    try:
        # Fetch the user from the session
        custom_user = User_customer.objects.get(id=request.session['user_id'])
    except User_customer.DoesNotExist:
        messages.error(request, 'User not found')
        return redirect('login')  # Redirect to login if user not found

    if request.method == 'POST':
        form = UserEditProfileForm(request.POST, instance=custom_user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile Updated Successfully!')
            return redirect('user_edit_profile')
        else:
            # Print form errors for debugging
            print(form.errors)
            messages.error(request, 'Please correct the errors below.')
    else:
        form = UserEditProfileForm(instance=custom_user)

    return render(request, 'User/User_dashboard/EditProfile.html', {
        'form': form,
        'user': custom_user  # Pass the user to the template
    })


def user_delete_current(request, user_id):
    try:
        user = User_customer.objects.get(id=user_id)  # Try fetching the user
        print(f"User to delete: {user.username}")  # Debugging the user
    except User_customer.DoesNotExist:
        messages.error(request, 'User not found.')
        return redirect('home')

    if request.method == 'POST':
        user.delete()
        messages.success(request, 'Your profile has been deleted successfully.')
        return redirect('signup_page')
    else:
        messages.error(request, 'Invalid request method.')
        return redirect('home')

# @login_required
def view_diet(request):
    # Fetch the logged-in user's username from the session
    user_customer = request.session.get('username')  
    
    # Fetch all diet suggestions for the patient
    diet_suggestions = DietSuggestion.objects.filter(patient=user_customer)

    # Check if there are any suggestions
    if diet_suggestions.exists():
        # Create a context with multiple diet suggestions
        context = {
            'diet_suggestions': diet_suggestions,  # Pass the queryset directly
        }
    else:
        context = {
            'diet_suggestions': [],  # No suggestions found
        }

    return render(request, 'User/User_dashboard/viewdiet.html', context)

def delete_suggestion(request, suggestion_id):
    suggestion = get_object_or_404(DietSuggestion, id=suggestion_id)
    
    # Only allow the deletion if the suggestion belongs to the logged-in user

    suggestion.delete()
    messages.success(request,' Diet Suggestion Deleted Successfully.!')
    
    # Redirect back to the page with the list of diet suggestions
    return redirect('view_diet')

def doctor_list_view(request):
    doctors = Doctor.objects.all()
    return render(request, 'User/User_dashboard/list_doctors.html', {'doctors': doctors})
#------------------------------- Admin Page---------------------------------------

def admin_login_view(request):
    if request.method == 'POST':
        form = AdminLoginForm(request.POST)
        if form.is_valid():
            admin_name = form.cleaned_data['admin_name']
            admin_password = form.cleaned_data['admin_password']
            
            # Check if the admin user exists and the password is valid
            adminuser = AdminUser.objects.filter(admin_name=admin_name).first()

            if adminuser:
                # Successful login
                request.session['admin_id'] = adminuser.id  # Set session for the admin user
                messages.success(request, 'Login successful!')
                return redirect('adminHome')  # Redirect to admin dashboard
            else:
                # Add an error message when credentials are invalid
                messages.error(request, 'Invalid admin credentials.')
        else:
            # Add a generic error if form is not valid
            messages.error(request, 'Invalid admin credentials.')
    else:
        form = AdminLoginForm()

    return render(request, 'Administration_login.html', {'form': form})

def admin_logout(request):
    request.session.flush() 
    return redirect('signup_page')

def admin_dashboard_view(request):
    return render(request, 'Admin/Admin_Dashboard/Home.html')

def Manage_reports(request):
    
    appointments = Appointment.objects.all()  # Fetch all appointment data

    return render(request, 'Admin/Admin_Dashboard/Reports.html', {'appointments': appointments})

def delete_appointment(request, appointment_id):
    appointment = Appointment.objects.get(id=appointment_id)
    appointment.delete()
    messages.success(request,'Report Deleted Successfully.!')
    return redirect('manage_reports') 

def view_appointment(request, appointment_id):
    appointment = Appointment.objects.get(id=appointment_id)
    return render(request, 'Admin/Admin_Dashboard/Reports.html', {'appointment': appointment})

def Manage_feedback(request):
    user_feedbacks = User_Feedback.objects.all()
    doctor_feedbacks = Doctor_Feedback.objects.all()
    
    print(user_feedbacks)  # Debugging
    print(doctor_feedbacks)  # Debugging

    if request.method == "POST":
        feedback_id = request.POST.get('feedback_id')
        action = request.POST.get('action')

        if action == 'delete':
            User_Feedback.objects.filter(id=feedback_id).delete()
            messages.success(request,'Feedback Delete Successfully.!')
        elif action == 'delete_doctor':
            Doctor_Feedback.objects.filter(id=feedback_id).delete()
            messages.success(request,'Feedback Delete Successfully.!')
        return redirect('manage_feedback')

    context = {
        'user_feedbacks': user_feedbacks,
        'doctor_feedbacks': doctor_feedbacks,
    }
    return render(request, 'Admin/Admin_Dashboard/Feedback.html', context)

def Manage_complains(request):
    user_complaints = User_Complaint.objects.all()
    doctor_complaints = Doctor_Complaint.objects.all()
    
    context = {
        'user_complaints': user_complaints,
        'doctor_complaints': doctor_complaints,
    }
    return render(request, 'Admin/Admin_Dashboard/Complains.html', context)

def Manage_doctors(request):
    if request.method == "GET":
        doctors = Doctor.objects.all()  # Fetch all doctors for display
        return render(request, 'Admin/Admin_dashboard/Doctors.html', {'doctors': doctors})  # Replace with your actual template path
    
    if request.method == "POST":
        if 'update' in request.POST:
            doctor_id = request.POST.get('doctor_id')
            doctor = get_object_or_404(Doctor, id=doctor_id)
            form = DoctorForm(request.POST, instance=doctor)
            if form.is_valid():
                form.save()
                return redirect('manage_doctors')  # Redirect after successful update
        elif 'delete' in request.POST:
            doctor_id = request.POST.get('doctor_id')
            doctor = get_object_or_404(Doctor, id=doctor_id)
            doctor.delete()
            return redirect('manage_doctors')  # Redirect after successful deletion
        
def update_doctor(request):
    if request.method == 'POST':
        doctor_id = request.POST.get('doctor_id')
        doctor_name = request.POST.get('doctor_name')
        doctor_email = request.POST.get('doctor_email')
        doctor_specialization = request.POST.get('doctor_specialization')

        try:
            doctor = Doctor.objects.get(id=doctor_id)
            doctor.doctor_name = doctor_name
            doctor.doctor_email = doctor_email
            doctor.doctor_specialization = doctor_specialization
            doctor.save()
            messages.success(request,'Profile Updated Successfully.!')
            return JsonResponse({'status': 'success'})
        except Doctor.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Doctor not found'})

def delete_doctor(request):
    if request.method == 'POST':
        doctor_id = request.POST.get('doctor_id')
        try:
            doctor = Doctor.objects.get(id=doctor_id)
            doctor.delete()
            messages.success(request,'Profile Deleted Successfully.!')
            return JsonResponse({'status': 'deleted'})
        except Doctor.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Doctor not found'})

def delete_complaint(request, complaint_type, complaint_id):
    try:
        if complaint_type == 'user':
            complaint = User_Complaint.objects.get(id=complaint_id)
        elif complaint_type == 'doctor':
            complaint = Doctor_Complaint.objects.get(id=complaint_id)
        else:
            messages.error(request, "Invalid complaint type.")
            return redirect('manage_complains')

        complaint.delete()
        messages.success(request, "Complaint deleted successfully.")
        return redirect('manage_complains')
    except User_Complaint.DoesNotExist:
        messages.error(request, "User complaint not found.")
    except Doctor_Complaint.DoesNotExist:
        messages.error(request, "Doctor complaint not found.")
    except Exception as e:
        messages.error(request, f"An error occurred: {str(e)}")

    return redirect('Admin/Admin_Dashboard/Complains.html')  # Redirect back to the complaints list

def review_user_complaint(request, complaint_id):
    try:
        complaint = User_Complaint.objects.get(id=complaint_id)
        complaint.reviewed = True
        complaint.save()

        # Notify the user via email
        send_mail(
            'Your Complaint has been Reviewed',
            f'Hello {complaint.user_name}, your complaint has been reviewed.',
            'from@example.com',  # Replace with your from email
            [complaint.user_email],
            fail_silently=False,
        )
        messages.success(request, 'User complaint reviewed successfully!')
    except User_Complaint.DoesNotExist:
        messages.error(request, "User complaint not found.")
    except Exception as e:
        messages.error(request, f"An error occurred: {str(e)}")

    return redirect('Admin/Admin_Dashboard/Complains.html')  # Redirect back to the complaints list

def review_doctor_complaint(request, complaint_id):

    try:
        complaint = Doctor_Complaint.objects.get(id=complaint_id)
        complaint.reviewed = True
        complaint.save()

        # Notify the doctor via email
        send_mail(
            'Your Complaint has been Reviewed',
            f'Hello Dr. {complaint.name}, your complaint has been reviewed.',
            'from@example.com',  # Replace with your from email
            [complaint.doctor_email],
            fail_silently=False,
        )
        messages.success(request, 'Doctor complaint reviewed successfully!')
    except Doctor_Complaint.DoesNotExist:
        messages.error(request, "Doctor complaint not found.")
    except Exception as e:
        messages.error(request, f"An error occurred: {str(e)}")

    return redirect('Admin/Admin_Dashboard/Complains.html')  # Redirect back to the complaints list

# def submit_review_view(request, complaint_id, user_type):
#     print(f'Received complaint_id: {complaint_id} for user_type: {user_type}')
    
#     if request.method == 'POST':
#         try:
#             data = json.loads(request.body)
#             review_text = data.get('review')

#             if not review_text:
#                 return JsonResponse({'error': 'Review text is required.'}, status=400)

#             if user_type == 'doctor':
#                 complaint = get_object_or_404(Doctor_Complaint, id=complaint_id)
#                 user_name = complaint.name  # Store doctor's name

#                 review = ComplaintReview(
#                     doctor_complaint=complaint,  # Link the doctor complaint
#                     review=review_text,
#                     user_type=user_type,
#                     user_name=user_name
#                 )
                
#             elif user_type == 'user':
#                 complaint = get_object_or_404(User_Complaint, id=complaint_id)
#                 user_name = complaint.username

#                 review = ComplaintReview(
#                     user_complaint=complaint,  # Link the user complaint
#                     review=review_text,
#                     user_type=user_type,
#                     user_name=user_name
#                 )
#             else:
#                 return JsonResponse({'error': 'Invalid user type.'}, status=400)

#             # Save the review
#             review.save()

#             return JsonResponse({'message': 'Review submitted successfully.'}, status=201)

#         except json.JSONDecodeError:
#             return JsonResponse({'error': 'Invalid JSON payload.'}, status=400)
#         except Exception as e:
#             return JsonResponse({'error': f'An error occurred: {str(e)}'}, status=400)

#     return JsonResponse({'error': 'Invalid request method. Only POST is allowed.'}, status=405)

def submit_review_view(request, complaint_id, user_type):
    print(f'Received complaint_id: {complaint_id} for user_type: {user_type}')
    
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            review_text = data.get('review')

            if not review_text:
                return JsonResponse({'error': 'Review text is required.'}, status=400)

            if user_type == 'doctor':
                complaint = get_object_or_404(Doctor_Complaint, id=complaint_id)
                user_name = complaint.name  # Store doctor's name

                review = ComplaintReview(
                    doctor_complaint=complaint,  # Link the doctor complaint
                    review=review_text,
                    user_type=user_type,
                    user_name=user_name
                )
                
            elif user_type == 'user':
                complaint = get_object_or_404(User_Complaint, id=complaint_id)
                user_name = complaint.username

                review = ComplaintReview(
                    user_complaint=complaint,  # Link the user complaint
                    review=review_text,
                    user_type=user_type,
                    user_name=user_name
                )
            else:
                return JsonResponse({'error': 'Invalid user type.'}, status=400)

            # Set the complaint's reviewed status to True
            complaint.reviewed = True
            complaint.save()
            
            # Save the review
            review.save()

            return JsonResponse({'message': 'Review submitted successfully.'}, status=201)

        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON payload.'}, status=400)
        except Exception as e:
            return JsonResponse({'error': f'An error occurred: {str(e)}'}, status=400)

    return JsonResponse({'error': 'Invalid request method. Only POST is allowed.'}, status=405)


@login_required
def user_complaint_review_view(request):
    user_id = request.session.get('user_id')
    
    if user_id:
        try:
            user = User_customer.objects.get(id=user_id)
            print(f"User found: {user.username}")  # Debugging line
            
            # Fetch reviews and complaints for the logged-in user
            reviews = ComplaintReview.objects.filter(user_name=user.username).values('review')
            # complaints = User_Complaint.objects.filter(username=user.username).values('user_message')
            complaints = User_Complaint.objects.filter(username=user.username).values('user_message', 'reviewed')

            print(f"Reviews for  {list(reviews)}")
            print(f"Complaints for  {list(complaints)}")
            # Check if this is an AJAX request
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                # Prepare data to return as JSON
                reviews_list = list(reviews)
                complaints_list = list(complaints)
                
                return JsonResponse({
                    'reviews': reviews_list,
                    'complaints': complaints_list
                })
            
            # Normal request rendering (non-AJAX)
            context = {
                'user': user,
                'reviews': reviews,
                # 'complaints': complaints,
            }
            return render(request, 'User/User_dashboard/complain.html', context)
        
        except User_customer.DoesNotExist:
            print("User not found.")  # Debugging line
            return render(request, 'User/User_dashboard/home.html', {'message': 'User not found'})
    
    print("User ID not found in session.")  # Debugging line
    return redirect('userlogin')

@login_required
def doctor_complaint_review_view(request):
    doctor_id = request.session.get('doctor_id')
    
    if doctor_id:
        try:
            # Fetch the logged-in doctor
            doctor = Doctor.objects.get(id=doctor_id)
            print(f"Doctor found: {doctor.doctor_name}")  # Debugging line
            
            # Fetch reviews for the logged-in doctor based on their username
            reviews = ComplaintReview.objects.filter(user_name=doctor.doctor_name).values('review')
            # complaints = Doctor_Complaint.objects.filter(name=doctor.doctor_name).values('message')
            complaints = Doctor_Complaint.objects.filter(name=doctor.doctor_name).values('message', 'reviewed')

            
            # Debugging output
            print(f"Reviews for {doctor.doctor_name}: {list(reviews)}")
            print(f"Complaints for {doctor.doctor_name}: {list(complaints)}")
            
            # Check if this is an AJAX request
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                # Prepare data to return as JSON
                reviews_list = list(reviews)
                complaints_list = list(complaints)
                
                return JsonResponse({
                    'reviews': reviews_list,
                    'complaints': complaints_list
                })
            
            # Normal request rendering (non-AJAX)
            context = {
                'doctor': doctor,
                'reviews': reviews,
                # 'complaints': complaints,
            }
            return render(request, 'Doctor/Doctor_dashboard/complaint.html', context)
        
        except Doctor.DoesNotExist:
            print("Doctor not found.")  # Debugging line
            return render(request, 'Doctor/Doctor_dashboard/dochome.html', {'message': 'Doctor not found'})
    
    print("Doctor ID not found in session.")  # Debugging line
    return redirect('doctorlogin')


def Manage_users(request):
    if request.method == "GET":
        users = User_customer.objects.all()  # Fetch all users for display
        return render(request, 'Admin/Admin_dashboard/Users.html', {'users': users})

    elif request.method == "POST":
        if 'update' in request.POST:
            user_id = request.POST.get('user_id')
            user = get_object_or_404(User_customer, id=user_id)
            form = UserEditProfileForm(request.POST, instance=user)
            if form.is_valid():
                form.save()
                # messages.success(request, 'User updated successfully.')
                return redirect('manage_users')  # Redirect after successful update
            else:
                return render(request, 'Admin/Admin_dashboard/Users.html', {'users': User_customer.objects.all(), 'form': form})

        elif 'delete' in request.POST:
            user_id = request.POST.get('user_id')
            user = get_object_or_404(User_customer, id=user_id)
            user.delete()
            # messages.success(request, 'User deleted successfully.')
            return redirect('manage_users')  # Redirect after successful deletion

        return HttpResponseBadRequest("Invalid POST request.")

def update_user(request):
    if request.method == 'POST':
        user_id = request.POST.get('user_id')
        username = request.POST.get('username')
        email = request.POST.get('email')

        try:
            user = User_customer.objects.get(id=user_id)
            user.username = username
            user.email = email
            user.save()
            messages.success(request,'Profile Updated Successfully.!')
            return JsonResponse({'status': 'success'})
        except User_customer.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'User not found'})

def delete_user(request):
    if request.method == 'POST':
        user_id = request.POST.get('user_id')
        try:
            user = User_customer.objects.get(id=user_id)
            user.delete()
            messages.success(request,'Profile Deleted Successfully.!')
            return JsonResponse({'status': 'deleted'})
        except User_customer.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'User not found'})


# from django.db.models import Q
# from django.shortcuts import render
# from .models import User_customer

# def manage_users(request):
#     search_query = request.GET.get('search', '').strip()  # Capture the search query from GET parameters and remove extra spaces
#     users = User_customer.objects.filter(username__icontains=search_query) if search_query else User_customer.objects.none()

#     context = {
#         'users': users,
#         'search_query': search_query,
#     }
#     return render(request, 'Admin/Admin_dashboard/Users.html', context)
