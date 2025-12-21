import os
import sys

sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.setting.dev')

import django
django.setup()

from django.contrib.auth import get_user_model
from organizations.models import Organization
from projects.models import Project
from realtime.models import ActivityLog

User = get_user_model()

try:
    if User.objects.filter(email='debug@example.com').exists():
        user = User.objects.get(email='debug@example.com')
    else:
        user = User.objects.create_user(email='debug@example.com', password='password')
        
    if Organization.objects.filter(slug='debug-org').exists():
        org = Organization.objects.get(slug='debug-org')
    else:
        org = Organization.objects.create(name='Debug Org', slug='debug-org')
    
    print("Creating Project...")
    project = Project.objects.create(name='Debug Project', organization=org, created_by=user)
    print("Project created.")
    
    log = ActivityLog.objects.filter(activity_type='project_create', project=project).first()
    if log:
        print(f"Log found: {log}")
    else:
        print("Log NOT found!")

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
