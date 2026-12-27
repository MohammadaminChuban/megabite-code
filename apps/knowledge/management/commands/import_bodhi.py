from django.core.management.base import BaseCommand

from apps.knowledge.services.loader import (
    load_conditions,
    load_symptoms,
    load_specialities,
    load_edges,
)


class Command(BaseCommand):
    help = "Import BODHI-S CSV files"

    def handle(self, *args, **options):
        self.stdout.write(f"Conditions: {load_conditions()}")
        self.stdout.write(f"Symptoms: {load_symptoms()}")
        self.stdout.write(f"Specialities: {load_specialities()}")
        self.stdout.write(f"Edges: {load_edges()}")
        self.stdout.write(self.style.SUCCESS("Done."))