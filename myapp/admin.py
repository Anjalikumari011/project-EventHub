from django.contrib import admin
from .models import Event, Announcement
from .models import Profile
from .models import ContactMessage
from .models import EventRegistration


admin.site.register(Profile)
admin.site.register(ContactMessage)



@admin.register(Event)
class EventAdmin(admin.ModelAdmin):

    list_display = (
        "title",
        "category",
        "date",
        "time",
        "venue",
        "featured",
    )

    list_filter = (
        "category",
        "featured",
        "date",
    )

    search_fields = (
        "title",
        "venue",
        "organizer",
    )

    ordering = (
        "date",
    )


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):

    list_display = (
        "title",
        "created_at",
        "active",
    )

    list_filter = (
        "active",
    )

    search_fields = (
        "title",
    )



@admin.register(EventRegistration)
class EventRegistrationAdmin(admin.ModelAdmin):

    list_display = (
        "full_name",
        "event",
        "payment_status",
        "attendance_verified",
    )

    list_filter = (
        "event",
        "attendance_verified",
    )

    list_editable = (
        "attendance_verified",
    )