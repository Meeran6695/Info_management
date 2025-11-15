"""
Script to create a Django superuser non-interactively.
You can modify the username, email, and password below.
"""
import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'info_management.settings')
django.setup()

from django.contrib.auth.models import User

def create_superuser():
    username = 'admin'  # Change this to your desired username
    email = 'admin@example.com'  # Change this to your email
    password = 'admin123'  # Change this to your desired password
    
    if User.objects.filter(username=username).exists():
        print(f'User "{username}" already exists!')
        return
    
    User.objects.create_superuser(
        username=username,
        email=email,
        password=password
    )
    print(f'Superuser "{username}" created successfully!')
    print(f'Username: {username}')
    print(f'Email: {email}')
    print(f'Password: {password}')
    print('\nYou can now login at /admin/ or /login/')

if __name__ == '__main__':
    create_superuser()

