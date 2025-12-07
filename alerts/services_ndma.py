import requests
import xml.etree.ElementTree as ET
from django.utils import timezone
from django.conf import settings
from .models import NdmaAlert
from .ai import compute_ndma_risk
from .notifications import send_high_severity_alert

def _parse_dt(text):
    if not text:
        return None
    try:
        return timezone.datetime.fromisoformat(text.replace("Z", "+00:00"))
    except Exception:
        return None

def sync_from_ndma_cap():
    rss_url = settings.NDMA_RSS_URL
    rss_resp = requests.get(rss_url, timeout=24)
    rss_resp.raise_for_status()
    rss_root = ET.fromstring(rss_resp.content)

    cap_links = []
    for item in rss_root.findall(".//item"):
        link_el = item.find("link")
        if link_el is not None and link_el.text:
            cap_links.append(link_el.text.strip())

    created_high = []
    for link in cap_links:
        try:
            cap_resp = requests.get(link, timeout=20)
            cap_resp.raise_for_status()
            cap_root = ET.fromstring(cap_resp.content)
        except Exception:
            continue

        info = cap_root.find(".//{*}info")
        if info is None:
            continue

        identifier = cap_root.findtext(".//{*}identifier") or link
        sent = _parse_dt(cap_root.findtext(".//{*}sent"))
        headline = info.findtext("{*}headline") or info.findtext("{*}event") or "NDMA Alert"
        event = info.findtext("{*}event") or ""
        sev = info.findtext("{*}severity") or ""
        urg = info.findtext("{*}urgency") or ""
        cert = info.findtext("{*}certainty") or ""
        area_el = info.find(".//{*}area")
        area_text = ""
        lat = lon = None
        if area_el is not None:
            area_text = area_el.findtext("{*}areaDesc") or ""

        hazard_type = ""
        e_lower = event.lower()
        if "landslide" in e_lower:
            hazard_type = "Landslide"
        elif "flood" in e_lower:
            hazard_type = "Flood"
        elif "cyclone" in e_lower or "storm" in e_lower:
            hazard_type = "Cyclone/Storm"
        else:
            hazard_type = event or "Hazard"

        risk_score, severity = compute_ndma_risk(sev, urg)

        ndma_alert, created = NdmaAlert.objects.update_or_create(
            external_id=identifier,
            defaults={
                "headline": headline,
                "description": info.findtext("{*}description") or "",
                "hazard_type": hazard_type,
                "cap_severity": sev,
                "cap_urgency": urg,
                "cap_certainty": cert,
                "area": area_text,
                "latitude": lat,
                "longitude": lon,
                "sent_at": sent or timezone.now(),
                "risk_score": risk_score,
                "severity": severity,
                "raw": {},
            },
        )
        if created and severity in ("high", "critical"):
            created_high.append(ndma_alert)

    for ev in created_high:
        send_high_severity_alert(ev)

    return len(cap_links), len(created_high)
