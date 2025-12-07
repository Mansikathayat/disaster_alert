from django.core.management.base import BaseCommand
from alerts.services_ndma import sync_from_ndma_cap

class Command(BaseCommand):
    help = "Synchronise NDMA CAP alerts"

    def handle(self, *args, **options):
        total, created_high = sync_from_ndma_cap()
        self.stdout.write(self.style.SUCCESS(f"Fetched {total} CAP items; {created_high} new high/critical alerts."))
