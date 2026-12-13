from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import LoginForm, RegisterForm


def home(request):
    if request.user.is_authenticated:
        return redirect("accounts:dashboard")
    return redirect("accounts:login")


def login_view(request):
    if request.user.is_authenticated:
        return redirect("accounts:dashboard")
    form = LoginForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.get_user()
        # Django-created superusers are hospital administrators in this project.
        if user.is_superuser and user.role != 'admin':
            user.role = 'admin'
            user.save(update_fields=['role'])
        login(request, user)
        return redirect("accounts:dashboard")
    return render(request, "accounts/login.html", {"form": form})


def logout_view(request):
    logout(request)
    return redirect("accounts:login")


def register_view(request):
    if request.user.is_authenticated:
        return redirect("accounts:dashboard")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save(commit=False)
        user.email = form.cleaned_data.get("email", "")
        # Public registration is always a patient account.
        # Doctor accounts are created by administrators.
        user.role = "patient"
        user.is_staff = False
        user.is_superuser = False
        user.save()
        messages.success(request, "Account created. Please log in.")
        return redirect("accounts:login")
    return render(request, "accounts/register.html", {"form": form})


@login_required
def dashboard(request):
    role = getattr(request.user, "role", "patient")
    if role == "doctor":
        return redirect("doctors:dashboard")
    if role == "admin":
        return redirect("adminpanel:dashboard")
    return redirect("appointments:patient_dashboard")
