"""
Seed Mechanics Data — Emergency Section
========================================
Run: python manage.py seed_mechanics

Synchronizes 7 demo EV mechanics (curated from the original Bhopal demo set)
covering all 5 specializations (battery, charger, general, motor, tyre) and
links the primary demo mechanic account (`mechanic1` / `password123`) so both
the driver Emergency page and the Mechanic Dashboard can be demonstrated.
"""

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from core.models import Mechanic

User = get_user_model()

MECHANICS = [
    {
        "name": "Rajesh Kumar",
        "phone": "+91 98765 43210",
        "specialization": "battery",
        "location_text": "MP Nagar, Bhopal",
        "latitude": 23.2330,
        "longitude": 77.4340,
        "experience_years": 7,
        "service_cost": 520,
        "is_available": True,
        "rating": 4.8,
        "review_count": 34,
    },
    {
        "name": "Suresh EV Care",
        "phone": "+91 87654 32109",
        "specialization": "charger",
        "location_text": "Hoshangabad Road, Bhopal",
        "latitude": 23.2150,
        "longitude": 77.4520,
        "experience_years": 5,
        "service_cost": 680,
        "is_available": True,
        "rating": 4.6,
        "review_count": 21,
    },
    {
        "name": "Anil Singh Mechanics",
        "phone": "+91 76543 21098",
        "specialization": "general",
        "location_text": "Kolar Road, Bhopal",
        "latitude": 23.1890,
        "longitude": 77.4700,
        "experience_years": 10,
        "service_cost": 470,
        "is_available": True,
        "rating": 4.9,
        "review_count": 58,
    },
    {
        "name": "Vikram Battery Solutions",
        "phone": "+91 65432 10987",
        "specialization": "battery",
        "location_text": "Arera Colony, Bhopal",
        "latitude": 23.2050,
        "longitude": 77.4200,
        "experience_years": 4,
        "service_cost": 750,
        "is_available": False,
        "rating": 4.2,
        "review_count": 15,
    },
    {
        "name": "Pradeep EV Workshop",
        "phone": "+91 54321 09876",
        "specialization": "motor",
        "location_text": "TT Nagar, Bhopal",
        "latitude": 23.2420,
        "longitude": 77.4100,
        "experience_years": 8,
        "service_cost": 630,
        "is_available": True,
        "rating": 4.7,
        "review_count": 42,
    },
    {
        "name": "Deepak Tyre & EV",
        "phone": "+91 80123 45678",
        "specialization": "tyre",
        "location_text": "Govindpura, Bhopal",
        "latitude": 23.2700,
        "longitude": 77.4600,
        "experience_years": 9,
        "service_cost": 610,
        "is_available": False,
        "rating": 4.3,
        "review_count": 31,
    },
    {
        "name": "Ram EV Service",
        "phone": "+91 91234 56789",
        "specialization": "general",
        "location_text": "Shivaji Nagar, Bhopal",
        "latitude": 23.2600,
        "longitude": 77.4500,
        "experience_years": 6,
        "service_cost": 560,
        "is_available": True,
        "rating": 4.5,
        "review_count": 27,
    },
]

# Extra demo records from the earlier 12-mechanic seed to trim when keeping 7
RETIRED_DEMO_MECHANICS = [
    "Manoj Charger Experts",
    "Sanjay Motor Tech",
    "Amit Quick Fix EV",
    "Hari Battery & Charger",
    "Vinod EV Emergency",
]


class Command(BaseCommand):
    help = "Seeds 7 curated demo mechanics for the Emergency & Mechanic section"

    @transaction.atomic
    def handle(self, *args, **kwargs):
        # Remove extra earlier demo mechanics that aren't linked to a real user account
        pruned, _ = Mechanic.objects.filter(
            name__in=RETIRED_DEMO_MECHANICS,
            user__isnull=True,
        ).delete()

        # Ensure demo mechanic login exists (mechanic1 / password123)
        mech_user, _ = User.objects.get_or_create(
            username="mechanic1",
            defaults={
                "email": "mechanic1@evapp.com",
                "role": "mechanic",
                "phone": "+919876543210",
                "first_name": "Rajesh",
                "last_name": "Kumar",
            },
        )
        mech_user.set_password("password123")
        mech_user.is_active = True
        mech_user.role = "mechanic"
        mech_user.save()

        has_mech1_profile = Mechanic.objects.filter(user=mech_user).exists()
        created = 0
        updated = 0
        for idx, data in enumerate(MECHANICS):
            defaults = dict(data)
            if idx == 0 and not has_mech1_profile:
                defaults["user"] = mech_user

            existing = Mechanic.objects.filter(name=data["name"]).first()
            if existing:
                if idx == 0 and existing.user is None and not has_mech1_profile:
                    existing.user = mech_user
                    has_mech1_profile = True
                for field, value in data.items():
                    setattr(existing, field, value)
                existing.save()
                updated += 1
            else:
                Mechanic.objects.create(**defaults)
                if idx == 0 and "user" in defaults:
                    has_mech1_profile = True
                created += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Mechanics synchronized: {created} created, {updated} updated, {pruned} extra demo entries removed."
            )
        )
