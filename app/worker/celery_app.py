from celery import Celery

from app.core.config import settings


celery_app = Celery(
    "ai_document_intelligence",
    broker=settings.redis_url,
)


celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",

    task_ignore_result=True,

    task_always_eager=(
        settings.celery_task_always_eager
    ),

    timezone="UTC",

    imports=[
        "app.tasks.document_tasks",
    ],
)