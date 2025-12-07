import requests
from django.utils import timezone
from django.conf import settings
from .models import DisasterEvent
from .ai import compute_risk
from .notifications import send_high_severity_alert

def sync_from_usgs():
    url = settings.USGS_FEED_URL
    resp = requests.get(url, timeout=20)
    resp.raise_for_status()
    data = resp.json()

    features = data.get("features", [])
    created_high = []

    for feat in features:
        prop = feat.get("properties", {}) or {}
        geom = feat.get("geometry", {}) or {}
        coords = geom.get("coordinates") or [None, None, None]

        ext_id = str(feat.get("id"))
        mag = prop.get("mag")
        place = prop.get("place", "")
        time_ms = prop.get("time")
        if time_ms is None:
            continue
        occurred_at = timezone.datetime.fromtimestamp(time_ms / 1000, tz=timezone.utc)
        depth = coords[2] if len(coords) > 2 else None
        lon = coords[0] if len(coords) > 0 else None
        lat = coords[1] if len(coords) > 1 else None
        tsunami_flag = bool(prop.get("tsunami"))

        risk_score, severity = compute_risk(mag, depth, tsunami_flag)

        event, created = DisasterEvent.objects.update_or_create(
            external_id=ext_id,
            defaults={
                "title": prop.get("title", place),
                "place": place,
                "magnitude": mag,
                "depth_km": depth,
                "latitude": lat,
                "longitude": lon,
                "occurred_at": occurred_at,
                "tsunami": tsunami_flag,
                "risk_score": risk_score,
                "severity": severity,
                "raw": prop,
            },
        )
        if created and severity in ("high", "critical"):
            created_high.append(event)

    for ev in created_high:
        send_high_severity_alert(ev)

    return len(features), len(created_high)
