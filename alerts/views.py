from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Count
from django.utils import timezone
from django import forms
from django.contrib.auth.models import User
from django.core.mail import send_mail
from .models import DisasterEvent, NdmaAlert
from .services_usgs import sync_from_usgs
from .services_ndma import sync_from_ndma_cap


class SignupForm(UserCreationForm):
    email = forms.EmailField(required=True, help_text="Required. Used for receiving alert emails.")

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")


@login_required
def dashboard(request):
    refresh = request.GET.get("refresh")
    if refresh == "1":
        try:
            sync_from_usgs()
        except Exception as exc:
            print("USGS sync error:", exc)

    qs = DisasterEvent.objects.all()
    severity = request.GET.get("severity")
    min_mag = request.GET.get("min_mag")
    q = request.GET.get("q")

    if severity:
        qs = qs.filter(severity=severity)
    if min_mag:
        try:
            qs = qs.filter(magnitude__gte=float(min_mag))
        except ValueError:
            pass
    if q:
        qs = qs.filter(title__icontains=q) | qs.filter(place__icontains=q)

    stats = {
        "total": qs.count(),
        "by_severity": qs.values("severity").annotate(c=Count("id")).order_by("-c"),
    }

    context = {
        "events": qs[:200],
        "stats": stats,
    }
    return render(request, "alerts/dashboard.html", context)


@login_required
def ndma_dashboard(request):
    refresh = request.GET.get("refresh")
    if refresh == "1":
        try:
            sync_from_ndma_cap()
        except Exception as exc:
            print("NDMA sync error:", exc)

    qs = NdmaAlert.objects.all()
    severity = request.GET.get("severity")
    hazard = request.GET.get("hazard")
    q = request.GET.get("q")

    if severity:
        qs = qs.filter(severity=severity)
    if hazard:
        qs = qs.filter(hazard_type__icontains=hazard)
    if q:
        qs = qs.filter(headline__icontains=q) | qs.filter(area__icontains=q)

    stats = {
        "total": qs.count(),
        "by_severity": qs.values("severity").annotate(c=Count("id")).order_by("-c"),
        "by_hazard": qs.values("hazard_type").annotate(c=Count("id")).order_by("-c"),
    }

    context = {
        "alerts": qs[:200],
        "stats": stats,
    }
    return render(request, "alerts/ndma_dashboard.html", context)


def signup(request):
    if request.method == "POST":
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            # --- START: Email Sending Logic ---
            try:
                # Assuming 'mansikathayat16@gmail.com' is your project's sending email
                send_mail(
                    subject="Welcome to Disaster Alert System!",
                    message=f"Hello {user.username},\n\nThank you for registering with our system. You are now subscribed to receive alerts at your registered email: {user.email}.\n\nStay safe!",
                    from_email="mansikathayat16@gmail.com", 
                    recipient_list=[user.email], # Send to the newly registered user's email
                    fail_silently=False,
                )
                print(f"Sent welcome email to {user.email}")
            except Exception as e:
                # Log the error, but don't prevent user registration success
                print(f"ERROR: Failed to send welcome email to {user.email}. Error: {e}")
            # --- END: Email Sending Logic ---
            login(request, user)
            return redirect("alerts:dashboard")
    else:
        form = SignupForm()
    return render(request, "registration/signup.html", {"form": form})



