import logging
import os

from celery import Celery
from celery.signals import task_failure

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "Hayari.settings.local")

app = Celery("hayari")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

logger = logging.getLogger("hayari.celery.dlq")


@task_failure.connect
def log_celery_task_failure(sender=None, task_id=None, exception=None, args=None, kwargs=None, **extra):
    """Record failed Celery tasks after retries exhaust for dead-letter inspection."""
    task_name = getattr(sender, "name", str(sender))
    logger.error(
        "Celery task failed permanently: task=%s task_id=%s args=%r kwargs=%r error=%r",
        task_name,
        task_id,
        args,
        kwargs,
        exception,
    )
