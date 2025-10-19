#!/usr/bin/env python3
"""Main script for GFS data mining."""
import os
from datetime import datetime

from utils import read_yaml_config, generate_urls
from tasks import process_file_task


def main():
    """Main function to initiate GFS data mining process."""
    # Load configuration
    base_path = os.path.abspath('')
    config_path = os.path.join(base_path, "config.yaml")
    config = read_yaml_config(config_path)
    
    gfs_config = config["gfs-miner"]
    
    # Parse dates
    start_date = datetime.strptime(gfs_config["start_date"], '%Y-%m-%d')
    end_date = datetime.strptime(gfs_config["end_date"], '%Y-%m-%d')
    
    # Generate URLs for all required files
    urls = generate_urls(start_date, end_date, gfs_config["release_hours"])
    
    print(f"Generated {len(urls)} URLs for processing")
    print(f"Date range: {start_date.date()} to {end_date.date()}")
    print(f"Release hours: {gfs_config['release_hours']}")
    
    # Queue tasks for processing
    for url in urls:
        output_path = os.path.join(
            gfs_config["output_dir"],
            os.path.basename(url)
        )
        
        process_file_task.delay(
            url,
            output_path,
            gfs_config["latitude"],
            gfs_config["longitude"]
        )
    
    print(f"Queued {len(urls)} tasks for processing")


if __name__ == "__main__":
    main()
