"""
python manage.py shell < utils/seeder.py
OR: python utils/seeder.py  (if run directly)

Creates one admin, two families, and three verified helpers for dev.
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.users.models import User
from apps.helpers.models import HelperProfile

print('Seeding database...')

# Admin
admin, _ = User.objects.get_or_create(
    email='admin@trustedhome.com',
    defaults=dict(first_name='Platform', last_name='Admin', role='admin',
                  is_staff=True, is_superuser=True, is_email_verified=True),
)
admin.set_password('admin123')
admin.save()
print(f'Admin: {admin.email}')

# Families
for i, (fn, ln, em) in enumerate([
    ('Sarah',   'Al-Mansoori', 'sarah@family.com'),
    ('Mohammed','Al-Rashid',   'mohammed@family.com'),
], 1):
    u, _ = User.objects.get_or_create(
        email=em,
        defaults=dict(first_name=fn, last_name=ln, role='family', is_email_verified=True),
    )
    u.set_password('family123')
    u.save()
    print(f'Family {i}: {u.email}')

# Helpers
helpers_data = [
    dict(fn='Maria',   ln='Santos',   email='maria@helper.com',   cat='housemaid',  nat='Filipino',   rate=2500),
    dict(fn='Priya',   ln='Nair',     email='priya@helper.com',   cat='nanny',      nat='Indian',     rate=2800),
    dict(fn='Ahmad',   ln='Khalil',   email='ahmad@helper.com',   cat='driver',     nat='Pakistani',  rate=3000),
]
for h in helpers_data:
    u, created = User.objects.get_or_create(
        email=h['email'],
        defaults=dict(first_name=h['fn'], last_name=h['ln'], role='helper', is_email_verified=True),
    )
    if created:
        u.set_password('helper123')
        u.save()
    HelperProfile.objects.get_or_create(
        user=u,
        defaults=dict(
            category=h['cat'],
            nationality=h['nat'],
            monthly_rate=h['rate'],
            verification_status='approved',
            is_featured=True,
            bio=f'Experienced {h["cat"]} with 3+ years in UAE.',
        ),
    )
    print(f'Helper: {u.email}')

print('Done.')
