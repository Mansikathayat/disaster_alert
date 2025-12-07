from django.conf import settings
from django.core.mail import send_mail
from django.contrib.auth import get_user_model
from .models import DisasterEvent, NdmaAlert

User = get_user_model()

def _get_recipient_emails():
    # 1) environment-configured emails (admin / faculty)
    env_emails = getattr(settings, "ALERT_NOTIFY_EMAILS", [])
    env_emails = [e.strip() for e in env_emails if e.strip()]

    # 2) all active users who have an email
    user_emails_qs = User.objects.filter(is_active=True).exclude(email="").values_list("email", flat=True)
    user_emails = list(user_emails_qs)

    # unique set while preserving order
    seen = set()
    recipients = []
    for addr in env_emails + user_emails:
        if addr not in seen:
            seen.add(addr)
            recipients.append(addr)
    return recipients

def send_high_severity_alert(event):
    """
    Send an email to all registered users + configured admin emails when a
    new HIGH or CRITICAL event is created.
    """
    recipients = _get_recipient_emails()
    if not recipients:
        return

    if isinstance(event, DisasterEvent):
        subject = f"[Disaster Alert] {event.severity.upper()} earthquake – M {event.magnitude or '?'}"
        body_lines = [
            f"Source: {event.source} (USGS)",
            f"Title: {event.title}",
            f"Place: {event.place}",
            f"Magnitude: {event.magnitude}",
            f"Depth (km): {event.depth_km}",
            f"Occurred at: {event.occurred_at}",
            f"Severity: {event.severity} (risk score {event.risk_score:.1f})",
        ]
    elif isinstance(event, NdmaAlert):
        subject = f"[Disaster Alert] {event.severity.upper()} NDMA alert – {event.hazard_type or 'Hazard'}"
        body_lines = [
            f"Source: {event.source} (NDMA CAP)",
            f"Headline: {event.headline}",
            f"Hazard type: {event.hazard_type}",
            f"Severity (CAP): {event.cap_severity}",
            f"Urgency: {event.cap_urgency}",
            f"Area: {event.area}",
            f"Sent at: {event.sent_at}",
            f"Severity: {event.severity} (risk score {event.risk_score:.1f})",
        ]
    else:
        return

    body = "\n".join(body_lines)

    try:
        send_mail(
            subject=subject,
            message=body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=recipients,
            fail_silently=False,
        )
        
    except Exception as exc:
        # In real project you would log this; for demo we just print.
        print("Error sending alert emails:", exc)
