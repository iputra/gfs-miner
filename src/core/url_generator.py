"""URL generation module for GFS data files."""
from datetime import datetime, timedelta
from typing import List


class URLGenerator:
    """
    Generate URLs for GFS GRIB2 data files.
    
    This class provides methods to generate URLs for downloading
    GFS forecast data from UCAR RDA.
    """
    
    BASE_URL = "https://data.rda.ucar.edu/ds084.1"
    FORECAST_STEP = 3  # hours
    MAX_FORECAST_HOUR = 120  # hours
    
    @classmethod
    def generate_urls(
        cls,
        start_date: datetime,
        end_date: datetime,
        release_hours: List[str]
    ) -> List[str]:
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
            date_urls = cls._generate_urls_for_date(current_date, release_hours)
            urls.extend(date_urls)
            current_date += timedelta(days=1)
        
        return urls
    
    @classmethod
    def _generate_urls_for_date(
        cls,
        date: datetime,
        release_hours: List[str]
    ) -> List[str]:
        """
        Generate URLs for a specific date.
        
        Args:
            date: Date to generate URLs for
            release_hours: List of release hours
            
        Returns:
            List of URLs for the specified date
        """
        year = date.strftime("%Y")
        month = date.strftime("%m")
        day = date.strftime("%d")
        date_str = f"{year}{month}{day}"
        
        urls = []
        for release_hour in release_hours:
            for forecast_hour in range(0, cls.MAX_FORECAST_HOUR, cls.FORECAST_STEP):
                url = cls._build_url(year, date_str, release_hour, forecast_hour)
                urls.append(url)
        
        return urls
    
    @classmethod
    def _build_url(
        cls,
        year: str,
        date_str: str,
        release_hour: str,
        forecast_hour: int
    ) -> str:
        """
        Build a single URL for a GFS file.
        
        Args:
            year: Year (YYYY format)
            date_str: Date string (YYYYMMDD format)
            release_hour: Release hour (HH format)
            forecast_hour: Forecast hour
            
        Returns:
            Complete URL for the GFS file
        """
        filename = f"gfs.0p25.{date_str}{release_hour}.f{forecast_hour:03d}.grib2"
        return f"{cls.BASE_URL}/{year}/{date_str}/{filename}"
