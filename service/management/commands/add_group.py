from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand
from django.contrib.auth.models import Permission


class Command(BaseCommand):
    help = 'Add group manager'

    def handle(self, *args, **kwargs):
        # Удаляем существующие записи
        Group.objects.all().delete()

        managers_group = Group.objects.create(name='Managers')

        can_moderate_recipients = Permission.objects.get(codename='can_moderate_recipients')
        can_moderate_messages = Permission.objects.get(codename='can_moderate_messages')
        can_moderate_newsletters = Permission.objects.get(codename='can_moderate_newsletters')
        view_users = Permission.objects.get(codename='view_user')

        # Назначаем разрешения группе
        managers_group.permissions.add(can_moderate_recipients, can_moderate_messages, can_moderate_newsletters,
                                       view_users)
