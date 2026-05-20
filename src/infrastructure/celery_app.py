from celery import Celery

from config import settings

celery_app = Celery(
    "recommendations",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["recommendations.tasks"],
)

celery_app.conf.update(
    task_track_started=True,
    task_time_limit=60 * 30,
    worker_max_tasks_per_child=100,
    timezone="UTC",
    enable_utc=True,
)

celery_app.conf.beat_schedule = {
    "recompute-all-recommendations": {
        "task": "recommendations.recompute_all",
        "schedule": float(settings.RECOMMENDATIONS_RECOMPUTE_INTERVAL_SECONDS),
    },
}
