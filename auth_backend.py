from django.contrib.auth.backends import BaseBackend
from .models import User_customer
from django.contrib.auth.hashers import check_password

class CustomBackend(BaseBackend):
    def authenticate(self, request, user_name=None, user_password=None):
        try:
            user = User_customer.objects.get(user_name=user_name)
            # Check if the password matches
            if check_password(user_password, user.user_password):
                return user
        except User_customer.DoesNotExist:
            return None

    def get_user(self, user_id):
        try:
            return User_customer.objects.get(pk=user_id)
        except User_customer.DoesNotExist:
            return None
