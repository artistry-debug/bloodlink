from datetime import timedelta
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Min
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from .forms import ProfileForm, RegisterForm, RequestForm
from .matching import match_donors
from .models import BloodRequest, Match, Profile

def register(request):
    user_form = RegisterForm(request.POST or None)
    profile_form = ProfileForm(request.POST or None)
    if request.method == "POST" and all([user_form.is_valid(), profile_form.is_valid()]):
        user = user_form.save()
        profile_form.instance.user = user
        profile_form.save()
        login(request, user)
        return redirect("home")
    return render(request, "core/form.html", {"title": "Create your account",
        "forms": [user_form, profile_form], "button": "Create account"})

@login_required
def profile(request):
    obj = Profile.objects.filter(user=request.user).first()
    form = ProfileForm(request.POST or None, instance=obj)
    if form.is_valid():
        form.instance.user = request.user
        form.save()
        messages.success(request, "Profile saved.")
        return redirect("home")
    return render(request, "core/form.html", {"title": "Your profile",
        "forms": [form], "button": "Save profile"})

@login_required
def home(request):
    return render(request, "core/home.html", {
        "profile": Profile.objects.filter(user=request.user).first(),
        "alerts": Match.objects.filter(donor=request.user,
            request__status__in=["active", "progress"]).select_related("request")
            .order_by("-request__urgency", "-request__created"),
        "mine": BloodRequest.objects.filter(requester=request.user),
    })

@login_required
def new_request(request):
    if not Profile.objects.filter(user=request.user).exists():
        messages.info(request, "Add your phone number and location first.")
        return redirect("profile")
    form = RequestForm(request.POST or None)
    if form.is_valid():
        form.instance.requester = request.user
        req = form.save()
        match_donors(req)
        messages.success(request, f"Request sent to {req.matches.count()} matching donor(s).")
        return redirect("detail", req.pk)
    return render(request, "core/form.html", {"title": "Request blood",
        "forms": [form], "button": "Send request"})

@login_required
def detail(request, pk):
    req = get_object_or_404(BloodRequest, pk=pk)
    owner = req.requester == request.user
    mine = req.matches.filter(donor=request.user).first()
    if not (owner or mine or request.user.is_staff):
        return redirect("home")
    return render(request, "core/detail.html", {"r": req, "owner": owner, "mine": mine,
        "matches": req.matches.select_related("donor__profile") if owner else None,
        "contact": Profile.objects.filter(user=req.requester).first()})

@require_POST
@login_required
def respond(request, pk):
    match = get_object_or_404(Match, request_id=pk, donor=request.user,
                              request__status__in=["active", "progress"])
    answer = request.POST.get("answer")
    if answer in ("accepted", "declined"):
        match.response, match.responded = answer, timezone.now()
        match.save()
        req = match.request
        accepted = req.matches.filter(response="accepted").exists()
        req.status = "progress" if accepted else "active"
        req.save(update_fields=["status"])
    return redirect("detail", pk)

@require_POST
@login_required
def set_status(request, pk):
    req = get_object_or_404(BloodRequest, pk=pk, requester=request.user,
                            status__in=["active", "progress"])
    if request.POST.get("status") in ("fulfilled", "cancelled"):
        req.status = request.POST["status"]
        req.save(update_fields=["status"])
    return redirect("detail", pk)

@require_POST
@login_required
def report(request, pk):
    match = get_object_or_404(Match, request_id=pk, donor=request.user)
    BloodRequest.objects.filter(pk=match.request_id).update(reported=True)
    messages.success(request, "Request reported to the admin.")
    return redirect("detail", pk)

@staff_member_required
def reports(request):
    firsts = BloodRequest.objects.annotate(first=Min("matches__responded")).filter(first__isnull=False)
    times = [r.first - r.created for r in firsts]
    avg = sum(times, timedelta()) / len(times) if times else None
    return render(request, "core/reports.html", {
        "total": BloodRequest.objects.count(),
        "by_status": BloodRequest.objects.order_by().values("status").annotate(n=Count("id")),
        "reported": BloodRequest.objects.filter(reported=True),
        "connected": len(times),
        "minutes": round(avg.total_seconds() / 60) if avg else None,
        "donors": Profile.objects.filter(is_donor=True, available=True).count()})
