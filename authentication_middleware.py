from django.shortcuts import redirect
from django.urls import reverse

class DoctorAuthenticationMiddleware:
    """Middleware to check for doctor authentication and prevent cached access to protected routes."""
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        protected_routes = [
            reverse('viewreport'),
            reverse('dochome'),
        ]
        if request.path in protected_routes and not request.session.get('doctor_id'):
            return redirect('signup_page')  # Redirect to doctor login if not authenticated

        response = self.get_response(request)
        if request.path in protected_routes:
            response['Cache-Control'] = 'no-cache, no-store, must-revalidate'
            response['Pragma'] = 'no-cache'
            response['Expires'] = '0'
        
        return response

class UserAuthenticationMiddleware:
    """Middleware to check for user authentication and prevent cached access to protected routes."""
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        protected_routes = [
            reverse('home'),  # Replace with user-specific routes
        ]
        if request.path in protected_routes and not request.session.get('user_id'):
            return redirect('signup_page')  # Redirect to user login if not authenticated

        response = self.get_response(request)
        if request.path in protected_routes:
            response['Cache-Control'] = 'no-cache, no-store, must-revalidate'
            response['Pragma'] = 'no-cache'
            response['Expires'] = '0'
        
        return response

class AdminAuthenticationMiddleware:
    """Middleware to check for admin authentication and prevent cached access to protected routes."""
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        protected_routes = [
            reverse('adminHome'),  # Replace with admin-specific routes
        ]
        if request.path in protected_routes and not request.session.get('admin_id'):
            return redirect('signup_page')  # Redirect to admin login if not authenticated

        response = self.get_response(request)
        if request.path in protected_routes:
            response['Cache-Control'] = 'no-cache, no-store, must-revalidate'
            response['Pragma'] = 'no-cache'
            response['Expires'] = '0'
        
        return response
