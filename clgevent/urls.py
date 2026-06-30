"""
URL configuration for clgevent project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from myapp import views

urlpatterns = [
    path("admin/", admin.site.urls),

    path("", views.home, name="home"),

    path("login/", views.login_view, name="login"),

    path("signup/", views.signup, name="signup"),

    path("logout/", views.logout_view, name="logout"),

    path("profile/", views.profile, name="profile"),

    path(
    "upload-profile-picture/",
    views.upload_profile_picture,
    name="upload_profile_picture",
),
    path(
    "edit-profile/",
    views.edit_profile,
    name="edit_profile",
),
    path(
    "change-password/",
    views.change_password,
    name="change_password",
),
    path(
    "contact/",
    views.contact,
    name="contact",
),
    path(
    "events/",
    views.events,
    name="events",
),
    path(
    "register/<int:event_id>/",
    views.register_event,
    name="register_event"
),

    path(
    "payment/",
    views.payment,
    name="payment"
),
    path(
    "payment-success/",
    views.payment_success,
    name="payment_success"
),

    path(
    "my-events/",
    views.my_events,
    name="my_events"
),

    path(
    "certificate/<int:registration_id>/",
    views.certificate,
    name="certificate",
),

    path(
    "my-certificates/",
    views.my_certificates,
    name="my_certificates"
),
]

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )