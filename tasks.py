"""Celery tasks for asynchronous GFS data processing."""
from typing import Dict, Any

from celery_worker import app
from src.config import ConfigManager
from src.services import GFSProcessor


@app.task(bind=True, max_retries=3)
def process_file_task(
    self,
    url: str,
    file_path: str,
    latitude: float,
    longitude: float
) -> Dict[str, Any]:
    """
    Celery task to process a single GFS GRIB2 file.
    
    This task handles:
    - Downloading the file
    - Extracting weather data
    - Storing data in database
    - Automatic retry on failure with exponential backoff
    
    Args:
        self: Celery task instance (auto-injected when bind=True)
        url: URL to download the GRIB2 file from
        file_path: Local path to save the downloaded file
        latitude: Latitude coordinate for data extraction
        longitude: Longitude coordinate for data extraction
        
    Returns:
        Dictionary containing processed weather data
        
    Raises:
        Exception: If processing fails after all retries
    """
    try:
        # Initialize configuration and processor
        config = ConfigManager()
        processor = GFSProcessor(config)
        
        # Process the file
        result = processor.process_file(url, file_path, latitude, longitude)
        
        # Cleanup
        processor.close()
        
        return result
        
    except Exception as exc:
        # Retry with exponential backoff: 60s, 120s, 240s
        raise self.retry(exc=exc, countdown=60 * (2 ** self.request.retries))
