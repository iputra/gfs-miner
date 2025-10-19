#!/usr/bin/env python3
"""Main entry point for GFS data mining application."""
import os
from datetime import datetime

from src.config import ConfigManager
from src.core import URLGenerator
from tasks import process_file_task


def main():
    """
    Main function to initiate GFS data mining process.
    
    This function:
    1. Loads configuration
    2. Generates URLs for all required GFS files
    3. Queues tasks for asynchronous processing
    """
    # Initialize configuration
    config = ConfigManager()
    
    # Parse dates from configuration
    start_date = datetime.strptime(config.start_date, '%Y-%m-%d')
    end_date = datetime.strptime(config.end_date, '%Y-%m-%d')
    
    # Generate URLs for all required files
    urls = URLGenerator.generate_urls(
        start_date,
        end_date,
        config.release_hours
    )
    
    # Display processing information
    print(f"GFS Miner - Data Collection Started")
    print(f"{'=' * 50}")
    print(f"Date range: {start_date.date()} to {end_date.date()}")
    print(f"Release hours: {config.release_hours}")
    print(f"Coordinates: ({config.latitude}, {config.longitude})")
    print(f"Total files to process: {len(urls)}")
    print(f"{'=' * 50}")
    
    # Queue tasks for asynchronous processing
    for url in urls:
        output_path = os.path.join(
            config.output_dir,
            os.path.basename(url)
        )
        
        process_file_task.delay(
            url,
            output_path,
            config.latitude,
            config.longitude
        )
    
    print(f"Successfully queued {len(urls)} tasks for processing")
    print("Tasks are now being processed by Celery workers")


if __name__ == "__main__":
    main()
