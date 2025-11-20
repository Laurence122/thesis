import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'text_to_speech.settings')
django.setup()

from authentication.models import CustomUser

# Create admin user if not exists
try:
    if not CustomUser.objects.filter(username='admin').exists():
        user = CustomUser.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='admin123',
            role='admin'
        )
        print("Admin user created: username='admin', password='admin123'")
    else:
        print("Admin user already exists.")
except Exception as e:
    print(f"Error creating admin user: {e}")
