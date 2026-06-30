from django.shortcuts import render, redirect , get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from .models import Event, Announcement
from .models import Profile
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from .models import ContactMessage
from .models import Event , EventRegistration
import random
import string
from django.db.models import Q


def home(request):

    search = request.GET.get("search")

    featured_event = Event.objects.filter(
        featured=True
    ).first()

    upcoming_events = Event.objects.filter(
        date__gte=timezone.now().date()
    ).order_by("date")

    if search:
        upcoming_events = upcoming_events.filter(
            Q(title__icontains=search) |
            Q(category__icontains=search) |
            Q(organizer__icontains=search) |
            Q(venue__icontains=search)
        )


    announcements = Announcement.objects.filter(
        active=True
    ).order_by("-created_at")

    context = {
        "featured_event": featured_event,
        "upcoming_events": upcoming_events,
        "announcements": announcements,
        "today": timezone.now().date(),
    }

    return render(request, "home.html", context)


def signup(request):

    if request.method == "POST":

        fullname = request.POST.get("fullname")
        email = request.POST.get("email")
        username = request.POST.get("username")
        password1 = request.POST.get("password1")
        password2 = request.POST.get("password2")

        if password1 != password2:
            messages.error(request, "Passwords do not match.")
            return redirect("signup")

        if len(password1) < 8:
            messages.error(request, "Password must be at least 8 characters.")
            return redirect("signup")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return redirect("signup")

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists.")
            return redirect("signup")

        User.objects.create_user(
            username=username,
            first_name=fullname,
            email=email,
            password=password1
        )

        messages.success(request, "Account created successfully.")

        return redirect("login")

    return render(request, "signup.html")


def login_view(request):

    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            return redirect("home")

        messages.error(
            request,
            "Invalid Username or Password."
        )

    return render(request, "login.html")


def logout_view(request):

    logout(request)

    return redirect("home")



@login_required(login_url="login")
def profile(request):

    context = {

        "registered_events": []

    }

    return render(request, "profile.html", context)

@login_required(login_url="login")
def upload_profile_picture(request):

    if request.method == "POST":

        profile, created = Profile.objects.get_or_create(user=request.user)

        if "profile_picture" in request.FILES:

            profile.profile_picture = request.FILES["profile_picture"]

            profile.save()

            messages.success(request, "Profile picture updated successfully.")

    return redirect("profile")


@login_required(login_url="login")
def edit_profile(request):

    profile, created = Profile.objects.get_or_create(user=request.user)

    if request.method == "POST":

        request.user.first_name = request.POST.get("fullname")

        request.user.email = request.POST.get("email")

        profile.phone = request.POST.get("phone")

        profile.department = request.POST.get("department")

        profile.semester = request.POST.get("semester")

        request.user.save()

        profile.save()

        messages.success(request, "Profile updated successfully.")

        return redirect("profile")

    return render(
        request,
        "edit_profile.html",
        {
            "profile": profile
        }
    )

@login_required(login_url="login")
def change_password(request):

    if request.method == "POST":

        form = PasswordChangeForm(request.user, request.POST)

        if form.is_valid():

            user = form.save()

            update_session_auth_hash(request, user)

            messages.success(
                request,
                "Password changed successfully."
            )

            return redirect("profile")

        else:

            messages.error(
                request,
                "Please correct the errors below."
            )

    else:

        form = PasswordChangeForm(request.user)

    return render(
        request,
        "change_password.html",
        {
            "form": form
        }
    )

def contact(request):

    if request.method == "POST":

        ContactMessage.objects.create(

            name=request.POST.get("name"),

            email=request.POST.get("email"),

            subject=request.POST.get("subject"),

            message=request.POST.get("message")

        )

        messages.success(
            request,
            "Your message has been sent successfully."
        )

        return redirect("contact")

    return render(request, "contact.html")

from django.utils import timezone

def events(request):

    events = Event.objects.all()

    search = request.GET.get("search")
    category = request.GET.get("category")

    if search:
        events = events.filter(
            Q(title__icontains=search) |
            Q(category__icontains=search) |
            Q(organizer__icontains=search) |
            Q(venue__icontains=search)
    )

    if category:
        events = events.filter(category=category)

    events = events.order_by("date")

    registered_events = []

    if request.user.is_authenticated:

        registered_events = EventRegistration.objects.filter(
            user=request.user
        ).values_list("event_id", flat=True)

    return render(request, "events.html", {

        "events": events,

        "registered_events": registered_events,

        "today": timezone.now().date(),

    })


@login_required(login_url="login")
def register_event(request, event_id):

    event = get_object_or_404(Event, id=event_id)

    # Prevent duplicate registration
    if EventRegistration.objects.filter(
        user=request.user,
        event=event
    ).exists():

        messages.warning(
            request,
            "You have already registered for this event."
        )

        return redirect("my_events")
    
    # Check if event is full
    registered_count = EventRegistration.objects.filter(
        event=event
    ).count()

    if registered_count >= event.max_participants:

        messages.error(
            request,
        "This event is full. Registration has been closed."
    )

        return redirect("events")

    # Registration deadline check
    if (
        event.registration_deadline and
        timezone.now().date() > event.registration_deadline
    ):
        messages.error(
            request,
            "Registration for this event has closed."
        )

        return redirect("events")

    profile = request.user.profile

    if request.method == "POST":

        request.session["registration_data"] = {

            "event_id": event.id,
            "full_name": request.POST.get("full_name"),
            "email": request.POST.get("email"),
            "phone": request.POST.get("phone"),
            "department": request.POST.get("department"),
            "semester": request.POST.get("semester"),
            "college": request.POST.get("college"),

        }

        return redirect("payment")

    context = {
        "event": event,
        "profile": profile,
    }

    return render(request, "register_event.html", context)


@login_required(login_url="login")
def payment(request):

    registration = request.session.get("registration_data")

    if not registration:

        return redirect("events")

    event = Event.objects.get(id=registration["event_id"])

    context = {

        "event": event,

        "registration": registration,

    }

    return render(request, "payment.html", context)



@login_required(login_url="login")
def payment_success(request):

    registration = request.session.get("registration_data")

    if not registration:

        return redirect("events")

    event = Event.objects.get(id=registration["event_id"])

    if EventRegistration.objects.filter(
    user=request.user,
    event=event
    ).exists():

        messages.warning(
            request,
            "You have already registered for this event."
    )

        return redirect("profile")

    transaction_id = "EVT" + "".join(
        random.choices(string.digits, k=10)
    )
    

    EventRegistration.objects.create(

        user=request.user,

        event=event,

        full_name=registration["full_name"],

        email=registration["email"],

        phone=registration["phone"],

        department=registration["department"],

        semester=registration["semester"],

        college=registration["college"],

        payment_status="Paid",

        transaction_id=transaction_id,

        amount_paid=event.registration_fee,

    )

    del request.session["registration_data"]

    context = {

        "event": event,

        "transaction_id": transaction_id,

    }

    return render(request, "payment_success.html", context)


from django.utils import timezone

@login_required(login_url="login")
def my_events(request):

    search = request.GET.get("search")
    category = request.GET.get("category")
    sort = request.GET.get("sort")

    registrations = EventRegistration.objects.filter(
        user=request.user
    ).select_related("event")

    # Search
    if search:
        registrations = registrations.filter(
            event__title__icontains=search
        )

    # Category Filter
    if category:
        registrations = registrations.filter(
            event__category=category
        )

    # Sort
    if sort == "oldest":
        registrations = registrations.order_by("registered_at")
    else:
        registrations = registrations.order_by("-registered_at")

    context = {
        "registrations": registrations,
        "event_count": registrations.count(),
    }

    return render(
        request,
        "my_events.html",
        context
    )






@login_required(login_url="login")
def certificate(request, registration_id):

    registration = get_object_or_404(
        EventRegistration,
        id=registration_id,
        user=request.user
    )

    # User has now claimed the certificate
    registration.certificate_claimed = True
    registration.save()

    certificate_id = (
        f"EH-{registration.event.date.year}-{registration.id:06d}"
    )

    context = {

        "registration": registration,

        "certificate_id": certificate_id,

        "issue_date": timezone.now(),

    }

    return render(
        request,
        "certificate.html",
        context
    )


@login_required(login_url="login")
def my_certificates(request):

    search = request.GET.get("search")
    category = request.GET.get("category")
    sort = request.GET.get("sort")

    certificates = EventRegistration.objects.filter(
        user=request.user,
        certificate_claimed=True
    )

    # Search by Event Name
    if search:
        certificates = certificates.filter(
            event__title__icontains=search
        )

    # Filter by Category
    if category:
        certificates = certificates.filter(
            event__category=category
        )

    # Sort
    if sort == "oldest":
        certificates = certificates.order_by("registered_at")
    else:
        certificates = certificates.order_by("-registered_at")

    context = {

        "certificates": certificates,
        "certificate_count": certificates.count(),

    }

    return render(
        request,
        "my_certificates.html",
        context
    )