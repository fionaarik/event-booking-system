import random
from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from django.core.mail import send_mail
from .models import User


def register_view(request):
    if request.method == "POST":
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect('register')

        otp = str(random.randint(100000, 999999))

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            otp_code=otp,
            is_verified=False
        )

        send_mail(
            "Your OTP Code",
            f"Your verification code is {otp}",
            "noreply@event.com",
            [email],
            fail_silently=False,
        )

        request.session['username'] = username
        return redirect('verify_otp')

    return render(request, 'register.html')


def verify_otp_view(request):
    if request.method == "POST":
        otp = request.POST['otp']
        username = request.session.get('username')

        user = User.objects.get(username=username)

        if user.otp_code == otp:
            user.is_verified = True
            user.save()
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid OTP")

    return render(request, 'verify_otp.html')


def login_view(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)

        if user is not None:
            if user.is_verified:
                login(request, user)
                return redirect('dashboard')
            else:
                messages.error(request, "Verify your account first.")
        else:
            messages.error(request, "Invalid credentials")

    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    return redirect('home')


def dashboard_view(request):
    from bookings.models import Booking
    bookings = Booking.objects.filter(user=request.user)
    return render(request, 'dashboard.html', {'bookings': bookings})
