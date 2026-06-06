from django.core.management.base import BaseCommand
from accounts.models import CustomUser

class Command(BaseCommand):
    help = 'Admin user yaratish'
    
    def handle(self, *args, **options):
        CustomUser.objects.filter(username='admin').delete()
        admin = CustomUser.objects.create_user(
            username='admin',
            password='123'
        )
        admin.role = 'admin'
        admin.save()
        self.stdout.write(self.style.SUCCESS('✅ Admin yaratildi: admin / 123'))