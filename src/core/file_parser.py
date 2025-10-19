"""File parsing module for GRIB2 files."""
import re
from typing import Tuple

import xarray
import numpy as np

from .exceptions import FileParsingError


class FileParser:
    """
    Parse and extract data from GFS GRIB2 files.
    
    This class provides methods to extract meteorological data
    from GRIB2 files at specific coordinates.
    """
    
    # Variable names
    VAR_PRECIPITATION = "tp"
    VAR_WIND_SPEED = "gust"
    VAR_TEMPERATURE = "t"
    VAR_PRESSURE = "sp"
    
    @staticmethod
    def extract_release_hour(file_path: str) -> str:
        """
        Extract release hour from file path.
        
        Args:
            file_path: Path to GRIB2 file
            
        Returns:
            Release hour string (10 digits: YYYYMMDDHH)
            
        Raises:
            FileParsingError: If release hour pattern not found
        """
        match = re.search(r'\d{10}', file_path)
        if not match:
            raise FileParsingError(
                f"Release hour pattern not found in file path: {file_path}"
            )
        return match.group()
    
    @staticmethod
    def extract_forecast_hour(file_path: str) -> str:
        """
        Extract forecast hour from file path.
        
        Args:
            file_path: Path to GRIB2 file
            
        Returns:
            Forecast hour string (e.g., 'f000', 'f003')
            
        Raises:
            FileParsingError: If forecast hour pattern not found
        """
        match = re.search(r'f\d{3}', file_path)
        if not match:
            raise FileParsingError(
                f"Forecast hour pattern not found in file path: {file_path}"
            )
        return match.group()
    
    @staticmethod
    def is_first_forecast(file_path: str) -> bool:
        """
        Check if file is the first forecast (f000).
        
        Args:
            file_path: Path to GRIB2 file
            
        Returns:
            True if this is the first forecast, False otherwise
        """
        try:
            forecast_hour = FileParser.extract_forecast_hour(file_path)
            return forecast_hour == "f000"
        except FileParsingError:
            return False
    
    @staticmethod
    def get_datetime(file_path: str, is_first: bool) -> np.datetime64:
        """
        Extract valid datetime from GRIB2 file.
        
        Args:
            file_path: Path to GRIB2 file
            is_first: True if this is the first forecast (f000)
            
        Returns:
            Valid time from the dataset
            
        Raises:
            FileParsingError: If datetime cannot be extracted
        """
        try:
            filter_params = {'typeOfLevel': 'surface'}
            if not is_first:
                filter_params['stepType'] = 'instant'
            
            ds = xarray.open_dataset(file_path, filter_by_keys=filter_params)
            return ds.valid_time.values
        except Exception as exc:
            raise FileParsingError(f"Failed to extract datetime from {file_path}: {exc}")
    
    @staticmethod
    def extract_variable(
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
            variable: Variable name to extract
            is_first: True if this is the first forecast (f000)
            
        Returns:
            Variable value at specified coordinates
            
        Raises:
            FileParsingError: If variable cannot be extracted
        """
        try:
            # First forecast has no precipitation
            if is_first and variable == FileParser.VAR_PRECIPITATION:
                return 0.0
            
            # Set up filter parameters
            filter_params = FileParser._get_filter_params(variable, is_first)
            
            # Load dataset and extract value
            ds = xarray.open_dataset(
                file_path,
                filter_by_keys=filter_params,
                engine="cfgrib"
            )
            
            value = ds[variable].sel(
                latitude=latitude,
                longitude=longitude,
                method="nearest"
            ).values
            
            return float(value)
            
        except Exception as exc:
            raise FileParsingError(
                f"Failed to extract {variable} from {file_path}: {exc}"
            )
    
    @staticmethod
    def _get_filter_params(variable: str, is_first: bool) -> dict:
        """
        Get filter parameters for xarray based on variable and forecast hour.
        
        Args:
            variable: Variable name
            is_first: True if this is the first forecast
            
        Returns:
            Dictionary of filter parameters
        """
        if is_first:
            return {'typeOfLevel': 'surface'}
        elif variable == FileParser.VAR_PRECIPITATION:
            return {'stepType': 'accum', 'typeOfLevel': 'surface'}
        else:
            return {'stepType': 'instant', 'typeOfLevel': 'surface'}
    
    @classmethod
    def extract_all_variables(
        cls,
        file_path: str,
        latitude: float,
        longitude: float
    ) -> Tuple[np.datetime64, str, float, float, float, float]:
        """
        Extract all meteorological variables from GRIB2 file.
        
        Args:
            file_path: Path to GRIB2 file
            latitude: Latitude coordinate
            longitude: Longitude coordinate
            
        Returns:
            Tuple of (datetime, release_hour, rain, wind_speed, temperature, pressure)
            
        Raises:
            FileParsingError: If extraction fails
        """
        is_first = cls.is_first_forecast(file_path)
        
        # Extract metadata
        valid_time = cls.get_datetime(file_path, is_first)
        release_hour = cls.extract_release_hour(file_path)
        
        # Extract weather variables
        rain = cls.extract_variable(
            file_path, latitude, longitude, cls.VAR_PRECIPITATION, is_first
        )
        wind_speed = cls.extract_variable(
            file_path, latitude, longitude, cls.VAR_WIND_SPEED, is_first
        )
        temperature = cls.extract_variable(
            file_path, latitude, longitude, cls.VAR_TEMPERATURE, is_first
        )
        pressure = cls.extract_variable(
            file_path, latitude, longitude, cls.VAR_PRESSURE, is_first
        )
        
        return valid_time, release_hour, rain, wind_speed, temperature, pressure
