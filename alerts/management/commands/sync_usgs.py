from django.core.management.base import BaseCommand
from alerts.services_usgs import sync_from_usgs

class Command(BaseCommand):
    help = "Synchronise earthquake events from USGS"

    def handle(self, *args, **options):
        total, created_high = sync_from_usgs()
        self.stdout.write(self.style.SUCCESS(f"Fetched {total} events; {created_high} new high/critical alerts."))
