from django.urls import path
from .views import register_view, login_view, logout_view, verify_otp_view, dashboard_view

urlpatterns = [
    path('register/', register_view, name='register'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('verify-otp/', verify_otp_view, name='verify_otp'),
    path('dashboard/', dashboard_view, name='dashboard'),
]