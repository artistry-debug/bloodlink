from django.contrib import admin
from django.contrib.auth import views as auth
from django.urls import path
from core import views as v
urlpatterns = [
    path("admin/", admin.site.urls),
    path("login/", auth.LoginView.as_view(), name="login"),
    path("logout/", auth.LogoutView.as_view(), name="logout"),
    path("register/", v.register, name="register"),
    path("", v.home, name="home"),
    path("profile/", v.profile, name="profile"),
    path("request/new/", v.new_request, name="new_request"),
    path("request/<int:pk>/", v.detail, name="detail"),
    path("request/<int:pk>/respond/", v.respond, name="respond"),
    path("request/<int:pk>/status/", v.set_status, name="set_status"),
    path("request/<int:pk>/report/", v.report, name="report"),
    path("reports/", v.reports, name="reports"),
]
