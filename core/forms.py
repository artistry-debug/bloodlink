from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import BloodRequest, Profile

class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        exclude = ["user"]
    def clean_city(self):
        return self.cleaned_data["city"].strip()

class RequestForm(forms.ModelForm):
    units = forms.IntegerField(min_value=1, max_value=20, initial=1)
    class Meta:
        model = BloodRequest
        fields = ["blood_group", "units", "urgency", "hospital", "city", "area"]
    def clean_city(self):
        return self.cleaned_data["city"].strip()

RegisterForm = UserCreationForm
