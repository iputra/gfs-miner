"""GFS data processor service."""
from typing import Dict, Any

from ..config import ConfigManager
from ..core.file_parser import FileParser
from ..services.download_service import DownloadService
from ..services.database_service import DatabaseService
from ..core.exceptions import DataProcessingError


class GFSProcessor:
    """
    Main processor for GFS data files.
    
    This class orchestrates the download, parsing, and storage
    of GFS weather data. It follows the Single Responsibility Principle
    by delegating specific tasks to specialized services.
    """
    
    def __init__(
        self,
        config: ConfigManager,
        download_service: DownloadService = None,
        database_service: DatabaseService = None
    ):
        """
        Initialize the GFS processor.
        
        Args:
            config: Configuration manager instance
            download_service: Download service instance (optional)
            database_service: Database service instance (optional)
        """
        self.config = config
        self.download_service = download_service or DownloadService()
        self.database_service = database_service or DatabaseService(config.db_uri)
        self.file_parser = FileParser()
    
    def process_file(
        self,
        url: str,
        file_path: str,
        latitude: float,
        longitude: float
    ) -> Dict[str, Any]:
        """
        Download and process a single GFS GRIB2 file.
        
        This method:
        1. Downloads the file from the URL
        2. Extracts weather data at the specified coordinates
        3. Stores the data in the database
        4. Cleans up the downloaded file
        
        Args:
            url: URL to download the file from
            file_path: Local path to save the file
            latitude: Latitude coordinate for data extraction
            longitude: Longitude coordinate for data extraction
            
        Returns:
            Dictionary containing processed weather data
            
        Raises:
            DataProcessingError: If processing fails
        """
        try:
            # Download file
            self.download_service.download(url, file_path)
            
            # Extract all weather variables
            (
                valid_time,
                release_hour,
                rain,
                wind_speed,
                temperature,
                pressure
            ) = self.file_parser.extract_all_variables(file_path, latitude, longitude)
            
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
            self.database_service.insert_weather_data(weather_data)
            
            return weather_data
            
        except Exception as exc:
            raise DataProcessingError(f"Failed to process file {url}: {exc}")
        finally:
            # Always cleanup downloaded file
            self.download_service.remove_file(file_path)
    
    def close(self) -> None:
        """Release resources."""
        self.database_service.close()
