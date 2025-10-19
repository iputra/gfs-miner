"""Database service for storing GFS data."""
from typing import Dict, Any

import numpy as np
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

from ..core.exceptions import DatabaseError
from model.gfs import GFS


class DatabaseService:
    """
    Service for database operations related to GFS data.
    
    This class provides methods to insert and manage GFS weather data
    in the database with proper connection handling.
    """
    
    def __init__(self, db_uri: str):
        """
        Initialize the database service.
        
        Args:
            db_uri: Database connection URI
        """
        self.db_uri = db_uri
        self.engine = create_engine(db_uri)
        self.SessionLocal = sessionmaker(bind=self.engine)
    
    def insert_weather_data(self, data: Dict[str, Any]) -> str:
        """
        Insert weather data into database.
        
        Args:
            data: Dictionary containing weather data with keys:
                  - release_hour: Release hour string
                  - datetime: Valid datetime
                  - rain: Precipitation value
                  - ws: Wind speed value
                  - temp: Temperature value
                  - press: Pressure value
                  
        Returns:
            Success message
            
        Raises:
            DatabaseError: If insertion fails
        """
        session: Session = self.SessionLocal()
        
        try:
            record = self._create_record(data)
            session.add(record)
            session.commit()
            
            return (
                f"Successfully inserted data: "
                f"{data['release_hour']} - {data['datetime']}"
            )
            
        except Exception as exc:
            session.rollback()
            raise DatabaseError(f"Failed to insert data into database: {exc}")
        finally:
            session.close()
    
    @staticmethod
    def _create_record(data: Dict[str, Any]) -> GFS:
        """
        Create a GFS model instance from data dictionary.
        
        Args:
            data: Dictionary containing weather data
            
        Returns:
            GFS model instance
        """
        return GFS(
            release_hour=data["release_hour"],
            datetime=np.datetime_as_string(data["datetime"], unit='s'),
            rain=data["rain"],
            ws=data["ws"],
            temp=data["temp"],
            press=data["press"],
        )
    
    def close(self) -> None:
        """Close database engine."""
        self.engine.dispose()
