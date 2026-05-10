from django.core.management.base import BaseCommand
from core.models import User


class Command(BaseCommand):
    help = 'Create a creator user account'

    def add_arguments(self, parser):
        parser.add_argument('username', type=str)
        parser.add_argument('email', type=str)
        parser.add_argument('password', type=str)

    def handle(self, *args, **options):
        username = options['username']
        email = options['email']
        password = options['password']

        if User.objects.filter(username=username).exists():
            self.stdout.write(self.style.WARNING(f'User {username} already exists'))
            return

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            role=User.ROLE_CREATOR
        )
        self.stdout.write(self.style.SUCCESS(f'Creator user "{username}" created successfully'))
