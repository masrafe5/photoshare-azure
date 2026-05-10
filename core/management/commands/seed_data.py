"""Seed demo data for PhotoShare"""
from django.core.management.base import BaseCommand
from core.models import User, Photo, Comment, Rating
import os


class Command(BaseCommand):
    help = 'Seed database with demo data'

    def handle(self, *args, **kwargs):
        # Admin
        if not User.objects.filter(username='admin').exists():
            admin = User.objects.create_superuser('admin', 'admin@photoshare.com', 'admin123')
            self.stdout.write(self.style.SUCCESS('✓ Admin user created (admin/admin123)'))

        # Creator users
        creators = [
            ('alice_photos', 'alice@photoshare.com', 'creator123'),
            ('bob_lens', 'bob@photoshare.com', 'creator123'),
        ]
        for username, email, password in creators:
            if not User.objects.filter(username=username).exists():
                User.objects.create_user(username=username, email=email, password=password, role='creator')
                self.stdout.write(self.style.SUCCESS(f'✓ Creator: {username} / {password}'))

        # Consumer users
        consumers = [
            ('viewer1', 'viewer1@photoshare.com', 'viewer123'),
            ('viewer2', 'viewer2@photoshare.com', 'viewer123'),
        ]
        for username, email, password in consumers:
            if not User.objects.filter(username=username).exists():
                User.objects.create_user(username=username, email=email, password=password, role='consumer')
                self.stdout.write(self.style.SUCCESS(f'✓ Consumer: {username} / {password}'))

        self.stdout.write(self.style.SUCCESS('\nDemo data seeded! Login credentials:'))
        self.stdout.write('  Admin:   admin / admin123')
        self.stdout.write('  Creator: alice_photos / creator123')
        self.stdout.write('  Creator: bob_lens / creator123')
        self.stdout.write('  Viewer:  viewer1 / viewer123')
