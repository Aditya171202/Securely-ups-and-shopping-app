from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login, logout
import random
import string
import qrcode
import os
from django.conf import settings


def generate_upi_id(username):
    random_part = ''.join(random.choices(string.ascii_lowercase + string.digits, k=6))
    return f"{username}{random_part}@securepay"


def generate_qr(upi_id, username):
    # media/qrs/
    qr_folder = os.path.join(settings.MEDIA_ROOT, "qrs")
    os.makedirs(qr_folder, exist_ok=True)

    qr_path = os.path.join(qr_folder, f"{username}_upi.png")

    img = qrcode.make(upi_id)
    img.save(qr_path)

    return f"/media/qrs/{username}_upi.png"


def register_user(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)

            upi_id = generate_upi_id(user.username)
            request.session['upi_id'] = upi_id

            qr_url = generate_qr(upi_id, user.username)
            request.session['upi_qr'] = qr_url

            return redirect("home")
    else:
        form = UserCreationForm()

    return render(request, "register.html", {"form": form})


def login_user(request):
    if request.method == "POST":
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)

            upi_id = generate_upi_id(user.username)
            request.session['upi_id'] = upi_id

            qr_url = generate_qr(upi_id, user.username)
            request.session['upi_qr'] = qr_url

            return redirect("home")
    else:
        form = AuthenticationForm()

    return render(request, "login.html", {"form": form})


def logout_user(request):
    logout(request)
    return redirect("login")

