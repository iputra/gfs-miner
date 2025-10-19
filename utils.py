"""Utility functions for GFS data mining and processing."""
import os
import re
from datetime import timedelta
from typing import List, Dict, Any, Optional

import yaml
import requests
import xarray
import numpy as np
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

from model.gfs import GFS


class ConfigurationError(Exception):
    """Raised when configuration is invalid or cannot be loaded."""
    pass


class DownloadError(Exception):
    """Raised when file download fails."""
    pass


def read_yaml_config(file_path: str) -> Dict[str, Any]:
    """
    Read and parse YAML configuration file.
    
    Args:
        file_path: Path to the YAML configuration file
        
    Returns:
        Dictionary containing configuration data
        
    Raises:
        ConfigurationError: If file cannot be read or parsed
    """
    try:
        with open(file_path, 'r') as file:
            config = yaml.safe_load(file)
            if config is None:
                raise ConfigurationError(f"Configuration file {file_path} is empty")
            return config
    except FileNotFoundError:
        raise ConfigurationError(f"Configuration file not found: {file_path}")
    except yaml.YAMLError as exc:
        raise ConfigurationError(f"Failed to parse YAML configuration: {exc}")


def generate_urls(start_date, end_date, release_hours: List[str]) -> List[str]:
    """
    Generate list of GFS data URLs for specified date range and release hours.
    
    Args:
        start_date: Starting date for URL generation
        end_date: Ending date for URL generation
        release_hours: List of release hours (e.g., ['00', '06', '12', '18'])
        
    Returns:
        List of URLs for GFS GRIB2 files
    """
    urls = []
    current_date = start_date
    
    while current_date <= end_date:
        year = current_date.strftime("%Y")
        month = current_date.strftime("%m")
        date = current_date.strftime("%d")
        
        for release_hour in release_hours:
            for forecast_hour in range(0, 120, 3):
                url = (
                    f"https://data.rda.ucar.edu/ds084.1/{year}/{year}{month}{date}/"
                    f"gfs.0p25.{year}{month}{date}{release_hour}.f{forecast_hour:03d}.grib2"
                )
                urls.append(url)
                
        current_date += timedelta(days=1)
    
    return urls


def download_file(url: str, destination_path: str, chunk_size: int = 8192) -> None:
    """
    Download file from URL to destination path.
    
    Args:
        url: URL to download from
        destination_path: Local path to save the file
        chunk_size: Size of chunks to download (default: 8192 bytes)
        
    Raises:
        DownloadError: If download fails
    """
    try:
        response = requests.get(url, stream=True, timeout=300)
        response.raise_for_status()
        
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(destination_path), exist_ok=True)
        
        with open(destination_path, 'wb') as file:
            for chunk in response.iter_content(chunk_size):
                if chunk:
                    file.write(chunk)
                    
    except requests.RequestException as exc:
        raise DownloadError(f"Failed to download {url}: {exc}")


def remove_file(file_path: str) -> None:
    """
    Remove file if it exists.
    
    Args:
        file_path: Path to the file to remove
    """
    if os.path.exists(file_path):
        try:
            os.remove(file_path)
            print(f"File removed successfully: {file_path}")
        except OSError as exc:
            print(f"Error removing file {file_path}: {exc}")
    else:
        print(f"File does not exist: {file_path}")


def get_datetime(file_path: str, is_first: bool):
    """
    Extract datetime from GRIB2 file.
    
    Args:
        file_path: Path to GRIB2 file
        is_first: True if this is the first forecast (f000)
        
    Returns:
        Valid time from the dataset
    """
    filter_params = {'typeOfLevel': 'surface'}
    if not is_first:
        filter_params['stepType'] = 'instant'
    
    ds = xarray.open_dataset(file_path, filter_by_keys=filter_params)
    return ds.valid_time.values


def slice_data(
    file_path: str,
    latitude: float,
    longitude: float,
    variable: str,
    is_first: bool
) -> float:
    """
    Extract variable data at specified coordinates from GRIB2 file.
    
    Args:
        file_path: Path to GRIB2 file
        latitude: Latitude coordinate
        longitude: Longitude coordinate
        variable: Variable name to extract (e.g., 'tp', 'gust', 't', 'sp')
        is_first: True if this is the first forecast (f000)
        
    Returns:
        Variable value at specified coordinates
    """
    # First forecast has no precipitation
    if is_first and variable == "tp":
        return 0.0
    
    # Set up filter parameters based on variable and forecast hour
    if is_first:
        filter_params = {'typeOfLevel': 'surface'}
    elif variable == "tp":
        filter_params = {'stepType': 'accum', 'typeOfLevel': 'surface'}
    else:
        filter_params = {'stepType': 'instant', 'typeOfLevel': 'surface'}
    
    ds = xarray.open_dataset(file_path, filter_by_keys=filter_params, engine="cfgrib")
    value = ds[variable].sel(
        latitude=latitude,
        longitude=longitude,
        method="nearest"
    ).values
    
    return float(value)


def extract_release_hour(file_path: str) -> str:
    """
    Extract release hour from file path.
    
    Args:
        file_path: Path to GRIB2 file
        
    Returns:
        Release hour string (10 digits: YYYYMMDDHH)
        
    Raises:
        ValueError: If release hour pattern not found in file path
    """
    match = re.search(r'\d{10}', file_path)
    if not match:
        raise ValueError(f"Release hour pattern not found in file path: {file_path}")
    return match.group()


def extract_forecast_hour(file_path: str) -> str:
    """
    Extract forecast hour from file path.
    
    Args:
        file_path: Path to GRIB2 file
        
    Returns:
        Forecast hour string (e.g., 'f000', 'f003')
        
    Raises:
        ValueError: If forecast hour pattern not found in file path
    """
    match = re.search(r'f\d{3}', file_path)
    if not match:
        raise ValueError(f"Forecast hour pattern not found in file path: {file_path}")
    return match.group()


def insert_data_to_db(uri_connection: str, data: Dict[str, Any]) -> str:
    """
    Insert weather data into database.
    
    Args:
        uri_connection: Database connection URI
        data: Dictionary containing weather data
        
    Returns:
        Success message
    """
    engine = create_engine(uri_connection)
    SessionLocal = sessionmaker(bind=engine)
    session: Session = SessionLocal()
    
    try:
        record = GFS(
            release_hour=data["release_hour"],
            datetime=np.datetime_as_string(data["datetime"], unit='s'),
            rain=data["rain"],
            ws=data["ws"],
            temp=data["temp"],
            press=data["press"],
        )
        
        session.add(record)
        session.commit()
        return f"Successfully inserted data: {data['release_hour']} - {data['datetime']}"
        
    except Exception as exc:
        session.rollback()
        raise Exception(f"Failed to insert data into database: {exc}")
    finally:
        session.close()


def process_file(
    url: str,
    file_path: str,
    latitude: float,
    longitude: float
) -> Dict[str, Any]:
    """
    Download and process GFS GRIB2 file.
    
    Args:
        url: URL to download file from
        file_path: Local path to save the file
        latitude: Latitude coordinate for data extraction
        longitude: Longitude coordinate for data extraction
        
    Returns:
        Dictionary containing processed weather data
        
    Raises:
        Various exceptions if processing fails
    """
    base_path = os.path.abspath('')
    config = read_yaml_config(f"{base_path}/config.yaml")
    
    try:
        # Download GRIB2 file
        download_file(url, file_path)
        
        # Determine if this is the first forecast
        forecast_hour = extract_forecast_hour(file_path)
        is_first = forecast_hour == "f000"
        
        # Extract datetime and release hour
        valid_time = get_datetime(file_path, is_first)
        release_hour = extract_release_hour(file_path)
        
        # Extract weather variables
        rain = slice_data(file_path, latitude, longitude, "tp", is_first)
        wind_speed = slice_data(file_path, latitude, longitude, "gust", is_first)
        temperature = slice_data(file_path, latitude, longitude, "t", is_first)
        pressure = slice_data(file_path, latitude, longitude, "sp", is_first)
        
        # Prepare data dictionary
        weather_data = {
            'release_hour': release_hour,
            'datetime': valid_time,
            'rain': rain,
            'ws': wind_speed,
            'temp': temperature,
            'press': pressure
        }
        
        # Store data in database
        insert_data_to_db(config["gfs-miner"]["db"]["uri_connection"], weather_data)
        
        return weather_data
        
    finally:
        # Always cleanup downloaded file
        remove_file(file_path)
