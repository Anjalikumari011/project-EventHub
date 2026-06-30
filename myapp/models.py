from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Announcement(models.Model):
    title = models.CharField(max_length=100)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    active = models.BooleanField(default=True)

    def __str__(self):
        return self.title


class Event(models.Model):

    CATEGORY_CHOICES = [
        ("Tech", "Tech"),
        ("Workshop", "Workshop"),
        ("Sports", "Sports"),
        ("Cultural", "Cultural"),
        ("Seminar", "Seminar"),
        ("Other", "Other"),
    ]

    title = models.CharField(max_length=100)
    description = models.TextField()

    category = models.CharField(
        max_length=50,
        choices=CATEGORY_CHOICES,
        default="Other"
    )

    image = models.ImageField(upload_to="events/")

    date = models.DateField()
    time = models.TimeField()

    venue = models.CharField(max_length=100)
    organizer = models.CharField(max_length=100)

    featured = models.BooleanField(default=False)

    registration_fee = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=0
    )

    registration_deadline = models.DateField(
        blank=True,
        null=True
    )

    max_participants = models.PositiveIntegerField(
        default=100
    )


    def __str__(self):
        return self.title
    




class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    profile_picture = models.ImageField(
    upload_to="profile/",
    default="profile/default.png"
)
    phone = models.CharField(
    max_length=15,
    blank=True
)

    department = models.CharField(
    max_length=100,
    blank=True
)

    semester = models.CharField(
    max_length=20,
    blank=True
)


    def __str__(self):
        return self.user.username
    

class ContactMessage(models.Model):

    name = models.CharField(max_length=100)

    email = models.EmailField()

    subject = models.CharField(max_length=200)

    message = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
    


class EventRegistration(models.Model):

    PAYMENT_STATUS = (
        ("Pending", "Pending"),
        ("Paid", "Paid"),
        ("Failed", "Failed"),
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE
    )

    full_name = models.CharField(
        max_length=100
    )

    email = models.EmailField()

    phone = models.CharField(
        max_length=15
    )

    department = models.CharField(
        max_length=100
    )

    semester = models.CharField(
        max_length=20
    )

    college = models.CharField(
        max_length=150
    )

    payment_status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS,
        default="Pending"
    )

    transaction_id = models.CharField(
        max_length=100,
        blank=True
    )

    amount_paid = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=0
    )

    registered_at = models.DateTimeField(
        default=timezone.now
    )

    attendance_verified = models.BooleanField(
        default=False
    )

    attendance_verified_at = models.DateTimeField(
        null=True,
        blank=True
    )

    certificate_claimed = models.BooleanField(
        default=False
    )

    class Meta:
        unique_together = ("user", "event")

    def __str__(self):
        return f"{self.user.username} - {self.event.title}"