from django import forms
from django.contrib.auth.hashers import make_password
from .models import AdminUser, Appointment, ComplaintReview, DietSuggestion, Doctor, Doctor_Complaint, Doctor_Feedback, PatientReport, User, User_Complaint, User_Feedback, User_customer

# class Doctor_Signup_form(forms.ModelForm):
#     doctor_password = forms.CharField(widget=forms.PasswordInput, label="Password")  # Add password input for signup

#     class Meta:
#         model = Doctor
#         fields = [
#             'doctor_name', 
#             'doctor_email', 
#             'doctor_password', 
#             # 'doctor_licenseNumber', 
#             'doctor_specialization', 
#             # 'doctor_hospitalAffliation', 
#             'doctor_contactinfo', 
#             # 'doctor_experience', 
#             # 'doctor_education', 
#             'doctor_researchPublications', 
#             # 'doctor_availability'
#         ]  # Ensure these fields match exactly with your Doctor model

class DietSuggestionForm(forms.ModelForm):
    patient = forms.ChoiceField(choices=[], required=True)  # Add a choice field for patients

    class Meta:
        model = DietSuggestion
        fields = ['tumor_class', 'diet_suggestion', 'patient']

    def __init__(self, *args, **kwargs):
        appointments = kwargs.pop('appointments', [])
        super().__init__(*args, **kwargs)
        # Populate the patient choices based on appointments
        self.fields['patient'].choices = [(p.full_name, p.full_name) for p in appointments]

class Doctor_Login_Form(forms.Form):
    doctor_name = forms.CharField(label='Doctor Name', max_length=254)
    doctor_password = forms.CharField(widget=forms.PasswordInput(), label='Password')

    def clean(self):
        cleaned_data = super().clean()
        doctor_name = cleaned_data.get('doctor_name')
        doctor_password = cleaned_data.get('doctor_password')

        if not doctor_name or not doctor_password:
            raise forms.ValidationError('Both fields are required.')

        return cleaned_data


class Doctor_Signup_form(forms.ModelForm):
    doctor_password = forms.CharField(widget=forms.PasswordInput, label="Password")  # Add password input for signup

    class Meta:
        model = Doctor
        fields = [
            'doctor_name', 
            'doctor_email', 
            'doctor_password', 
            'doctor_specialization', 
            'doctor_contactinfo', 
            'doctor_researchPublications'
        ]

class User_Signup_Form(forms.ModelForm):
    class Meta:
        model = User_customer
        fields = ['username', 'email', 'user_password']

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User_customer.objects.filter(username=username).exists():
            raise forms.ValidationError("Username already exists.")
        return username

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User_customer.objects.filter(email=email).exists():
            raise forms.ValidationError("Email already exists.")
        return email

    def clean_user_password(self):
        password = self.cleaned_data.get('user_password')
        # You can add password strength validation here
        return password
    
class DoctorForm(forms.ModelForm):
    class Meta:
        model = Doctor
        fields = ['doctor_name', 'doctor_email', 'doctor_specialization', 'doctor_contactinfo', 'doctor_researchPublications']
    
class User_Login_Form(forms.Form):
    username = forms.CharField(label='Username', max_length=254)
    user_password = forms.CharField(widget=forms.PasswordInput(), label='Password')

    def clean(self):
        cleaned_data = super().clean()
        username = cleaned_data.get('username')
        user_password = cleaned_data.get('user_password')

        # Fetch user by name
        user_customer = User_customer.objects.filter(username=username).first()

        if user_customer:
            print(f"Stored Password: {user_customer.user_password}, Entered Password: {user_password}")
            # Compare the stored plain text password with the entered password
            if user_customer.user_password == user_password:
                return cleaned_data
            else:
                raise forms.ValidationError('Invalid password.')
        else:
            raise forms.ValidationError('User with this username does not exist.')
               
class AdminLoginForm(forms.Form):
    admin_name = forms.CharField(label='Name', max_length=254)
    admin_password = forms.CharField(widget=forms.PasswordInput(), label='Password')

    def clean(self):
        admin_name = self.cleaned_data.get('admin_name')
        admin_password = self.cleaned_data.get('admin_password')
        adminuser = AdminUser.objects.filter(admin_name=admin_name).first()

        if adminuser:  # Password check
            return self.cleaned_data
        else:
            raise forms.ValidationError('Invalid admin name or password.')
 
class PatientReportForm(forms.ModelForm):
    class Meta:
        model = PatientReport
        fields = '__all__'


class Doctor_ComplaintForm(forms.ModelForm):
    class Meta:
        model = Doctor_Complaint
        fields = ['message']  # Assuming you only want the 'message' field
        widgets = {
            'message': forms.Textarea(attrs={'placeholder': 'Enter your complaint message here...'}),
        }
        labels = {
            'message': 'Complaint Message',
        }

    def clean_message(self):
        message = self.cleaned_data.get('message')
        if not message:
            raise forms.ValidationError("The message field cannot be empty.")
        return message

class Doctor_FeedbackForm(forms.ModelForm):
    class Meta:
        model = Doctor_Feedback
        fields = ['name', 'message', 'rating']  
class User_FeedbackForm(forms.ModelForm):
    class Meta:
        model = User_Feedback
        fields = ['user_name', 'user_message']  # Include the necessary fields

    def __init__(self, *args, **kwargs):
        super(User_FeedbackForm, self).__init__(*args, **kwargs)
        # Make the user_name field read-only
        self.fields['user_name'].widget.attrs['readonly'] = True

# class User_FeedbackForm(forms.ModelForm):
#     class Meta:
#         model = User_Feedback
#         fields = ['user_name', 'user_message']

class User_ComplaintForm(forms.ModelForm):
    class Meta:
        model = User_Complaint
        fields = ['username', 'user_message']  # Include the necessary fields

    def __init__(self, *args, **kwargs):
        super(User_ComplaintForm, self).__init__(*args, **kwargs)
        # Make the user_name field read-only
        self.fields['username'].widget.attrs['readonly'] = True


class UserEditProfileForm(forms.ModelForm):
    password = forms.CharField(widget=forms.TextInput(attrs={'type': 'text'}), required=False)
    class Meta:
        model = User_customer
        fields = ['username', 'email', 'user_password']
    

    def save(self, commit=True):
        user = super(UserEditProfileForm, self).save(commit=False)
        if self.cleaned_data["user_password"]:
            user.password = (self.cleaned_data["user_password"])  # Hash the password
        if commit:
            user.save()
        return user

class ComplaintReviewForm(forms.ModelForm):
    class Meta:
        model = ComplaintReview
        fields = ['review']
        widgets = {
            'review': forms.Textarea(attrs={'placeholder': 'Write your review here...'}),
        }

class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ['doctor_name', 'full_name', 'dob', 'gender', 'address', 'phone_number', 'email', 'result', 'mri_image']
