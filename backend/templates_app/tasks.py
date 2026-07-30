import logging

from celery import shared_task
from django.utils import timezone

from .models import TemplateBinding
from .services.render import render_binding

log = logging.getLogger(__name__)


@shared_task
def render_due_bindings():
    """Runs every minute (see signage_backend/celery.py beat_schedule).
    Re-renders any active TemplateBinding whose last successful render is
    older than its own render_interval_minutes -- this gives each binding
    a custom interval without needing a separate Beat schedule entry per
    binding.
    """
    now = timezone.now()
    for binding in TemplateBinding.objects.filter(is_active=True):
        latest = binding.latest_successful_render
        is_due = (
            latest is None
            or (now - latest.rendered_at).total_seconds() >= binding.render_interval_minutes * 60
        )
        if is_due:
            render_one_binding.delay(binding.id)


@shared_task
def render_one_binding(binding_id):
    try:
        binding = TemplateBinding.objects.get(pk=binding_id)
    except TemplateBinding.DoesNotExist:
        return

    try:
        render_binding(binding)
    except Exception:
        # render_binding already recorded a "failed" RenderedSlide with the
        # error message; just make sure it shows up in worker logs too.
        log.exception("Render failed for binding %s", binding_id)
