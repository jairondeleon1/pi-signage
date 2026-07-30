import os

from celery import Celery
from celery.schedules import crontab

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "signage_backend.settings")

app = Celery("signage_backend")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

# One Beat entry that checks all bindings every minute, rather than a
# separate schedule entry per TemplateBinding -- each binding's own
# render_interval_minutes decides whether it's actually due (see
# templates_app.tasks.render_due_bindings). Simpler to reason about than
# dynamically registering N schedules.
app.conf.beat_schedule = {
    "render-due-template-bindings": {
        "task": "templates_app.tasks.render_due_bindings",
        "schedule": crontab(minute="*/1"),
    },
}
