from .models import COMPATIBLE, Match, Profile

def match_donors(req):
    """Available compatible donors in the same city; same area listed first."""
    donors = Profile.objects.filter(
        is_donor=True, available=True, user__is_active=True,
        blood_group__in=COMPATIBLE[req.blood_group], city__iexact=req.city,
    ).exclude(user=req.requester)
    Match.objects.bulk_create([
        Match(request=req, donor_id=p.user_id,
              same_area=p.area.strip().lower() == req.area.strip().lower())
        for p in donors], ignore_conflicts=True)
