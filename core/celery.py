import os
from celery import Celery

# Set the default Django settings module for the 'celery' program.
# This ensures Celery knows which settings to load (including the Redis broker config).
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')

# Create a Celery application instance
# 'core' is the name of the main Django module.
app = Celery('core')

# Load task configuration from Django settings (settings.py)
# This uses all settings prefixed with 'CELERY_' (e.g., CELERY_BROKER_URL).
app.config_from_object('django.conf:settings', namespace='CELERY')

# Auto-discover and register tasks from all installed Django apps
# Celery will look for a file named 'tasks.py' (like the one you created) 
# in each registered app.
app.autodiscover_tasks()

# Optional: Add a debug task for verification
@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')


# Add this after the debug_task
@app.task(bind=True, name='test_task')
def test_task(self):
    print("=== TEST TASK EXECUTED ===")
    return "Test task completed successfully"