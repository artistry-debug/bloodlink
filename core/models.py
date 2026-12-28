from django.contrib.auth.models import User
from django.db import models

GROUPS = [(g, g) for g in ("O-", "O+", "A-", "A+", "B-", "B+", "AB-", "AB+")]
# recipient group -> red cell donor groups that are compatible
COMPATIBLE = {
    "O-": ["O-"], "O+": ["O-", "O+"],
    "A-": ["O-", "A-"], "A+": ["O-", "O+", "A-", "A+"],
    "B-": ["O-", "B-"], "B+": ["O-", "O+", "B-", "B+"],
    "AB-": ["O-", "A-", "B-", "AB-"], "AB+": [g for g, _ in GROUPS],
}

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=20)
    blood_group = models.CharField(max_length=3, choices=GROUPS)
    city = models.CharField(max_length=60)
    area = models.CharField(max_length=80)
    is_donor = models.BooleanField("I want to donate blood", default=True)
    available = models.BooleanField("Available to donate now", default=True)
    def __str__(self):
        return f"{self.user.username} ({self.blood_group}, {self.city})"

class BloodRequest(models.Model):
    URGENCY = [(3, "Critical"), (2, "Urgent"), (1, "Planned")]
    STATUS = [("active", "Active"), ("progress", "In progress"),
              ("fulfilled", "Fulfilled"), ("cancelled", "Cancelled")]
    requester = models.ForeignKey(User, on_delete=models.CASCADE)
    blood_group = models.CharField(max_length=3, choices=GROUPS)
    units = models.PositiveSmallIntegerField(default=1)
    hospital = models.CharField(max_length=120)
    city = models.CharField(max_length=60)
    area = models.CharField(max_length=80)
    urgency = models.IntegerField(choices=URGENCY, default=2)
    status = models.CharField(max_length=10, choices=STATUS, default="active")
    reported = models.BooleanField(default=False)
    created = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["-urgency", "-created"]
    def __str__(self):
        return f"{self.blood_group} at {self.hospital}"
    @property
    def is_open(self):
        return self.status in ("active", "progress")

class Match(models.Model):
    """A notified donor and their answer."""
    request = models.ForeignKey(BloodRequest, on_delete=models.CASCADE, related_name="matches")
    donor = models.ForeignKey(User, on_delete=models.CASCADE)
    response = models.CharField(max_length=8, blank=True,
        choices=[("accepted", "Willing to donate"), ("declined", "Declined")])
    same_area = models.BooleanField(default=False)
    responded = models.DateTimeField(null=True, blank=True)
    class Meta:
        ordering = ["-same_area"]
        constraints = [models.UniqueConstraint(fields=["request", "donor"], name="one_match")]
