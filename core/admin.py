from django.contrib import admin
from .models import BloodRequest, Match, Profile

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ["user", "blood_group", "city", "is_donor", "available"]
    list_filter = ["blood_group", "city", "available"]

@admin.register(BloodRequest)
class RequestAdmin(admin.ModelAdmin):
    list_display = ["__str__", "requester", "urgency", "status", "reported", "created"]
    list_filter = ["reported", "status", "urgency"]

admin.site.register(Match)
