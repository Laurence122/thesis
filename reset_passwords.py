import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'text_to_speech.settings')
django.setup()

from authentication.models import CustomUser

# Set default passwords for existing users
users = CustomUser.objects.all()
for user in users:
    user.set_password('password123')
    user.save()
    print(f"Password set for {user.username}: password123")

print("All user passwords reset to 'password123'")
