from django.core.management.base import BaseCommand

from users.role_setup import ensure_roles_and_groups


class Command(BaseCommand):
    help = 'Create or update role groups and permissions.'

    def handle(self, *args, **options):
        ensure_roles_and_groups()
        self.stdout.write(self.style.SUCCESS('Roles and permissions are set up.'))
