"""Celery worker configuration."""
from celery import Celery

from src.config import ConfigManager


def create_celery_app() -> Celery:
    """
    Create and configure Celery application.
    
    Returns:
        Configured Celery application instance
    """
    # Load configuration
    config = ConfigManager()
    broker_url = config.celery_broker_url
    
    # Create Celery app
    app = Celery(
        'gfs_miner_tasks',
        broker=broker_url,
        backend=broker_url,
        include=['tasks']
    )
    
    # Configure Celery with best practices
    app.conf.update(
        # Serialization
        task_serializer='json',
        accept_content=['json'],
        result_serializer='json',
        
        # Timezone
        timezone='UTC',
        enable_utc=True,
        
        # Task settings
        task_track_started=True,
        task_time_limit=3600,  # 1 hour hard limit
        task_soft_time_limit=3000,  # 50 minutes soft limit
        task_acks_late=True,  # Acknowledge task after completion
        worker_prefetch_multiplier=1,  # One task at a time per worker
        
        # Result settings
        result_expires=3600,  # Results expire after 1 hour
        result_persistent=True,
    )
    
    return app


# Create the Celery app instance
app = create_celery_app()
