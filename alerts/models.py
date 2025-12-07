from django.db import models

class DisasterEvent(models.Model):
    source = models.CharField(max_length=32, default='USGS')
    external_id = models.CharField(max_length=128, unique=True)
    title = models.CharField(max_length=255)
    place = models.CharField(max_length=255, blank=True)
    magnitude = models.FloatField(null=True, blank=True)
    depth_km = models.FloatField(null=True, blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    occurred_at = models.DateTimeField()
    tsunami = models.BooleanField(default=False)
    risk_score = models.FloatField(default=0.0)
    severity = models.CharField(max_length=16, default='low')
    raw = models.JSONField(default=dict, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-occurred_at']

    def __str__(self):
        return f"{self.title} ({self.magnitude})"

class NdmaAlert(models.Model):
    source = models.CharField(max_length=32, default='NDMA_CAP')
    external_id = models.CharField(max_length=128, unique=True)
    headline = models.CharField(max_length=512)
    description = models.TextField(blank=True)
    hazard_type = models.CharField(max_length=64, blank=True)
    cap_severity = models.CharField(max_length=64, blank=True)
    cap_urgency = models.CharField(max_length=64, blank=True)
    cap_certainty = models.CharField(max_length=64, blank=True)
    area = models.CharField(max_length=512, blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    sent_at = models.DateTimeField()
    onset_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    risk_score = models.FloatField(default=0.0)
    severity = models.CharField(max_length=16, default='low')
    raw = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-sent_at']

    def __str__(self):
        return self.headline[:80]
