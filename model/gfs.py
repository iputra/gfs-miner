"""SQLAlchemy model for GFS weather data."""
import os
from typing import Dict, Any

import yaml
from sqlalchemy import create_engine, Column, Integer, String, Double, DateTime, TIMESTAMP
from sqlalchemy.orm import declarative_base
from sqlalchemy.sql import func


Base = declarative_base()


class GFS(Base):
    """
    SQLAlchemy model for GFS (Global Forecast System) weather data.
    
    Attributes:
        id: Primary key
        release_hour: Release hour in YYYYMMDDHH format
        datetime: Valid datetime for the forecast
        rain: Total precipitation (tp) in mm
        ws: Wind speed (gust) in m/s
        temp: Temperature (t) in Kelvin
        press: Surface pressure (sp) in Pa
        created_date: Timestamp when record was created
    """
    __tablename__ = 'gfs'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    release_hour = Column(String(100), nullable=False, index=True)
    datetime = Column(DateTime(timezone=True), nullable=False, index=True)
    rain = Column(Double)
    ws = Column(Double)
    temp = Column(Double)
    press = Column(Double)
    created_date = Column(TIMESTAMP, default=func.now(), nullable=False)
    
    def __repr__(self) -> str:
        """String representation of GFS record."""
        return (
            f"<GFS(id={self.id}, release_hour='{self.release_hour}', "
            f"datetime='{self.datetime}', temp={self.temp})>"
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert model instance to dictionary.
        
        Returns:
            Dictionary representation of the GFS record
        """
        return {
            'id': self.id,
            'release_hour': self.release_hour,
            'datetime': self.datetime.isoformat() if self.datetime else None,
            'rain': self.rain,
            'ws': self.ws,
            'temp': self.temp,
            'press': self.press,
            'created_date': self.created_date.isoformat() if self.created_date else None
        }


def read_yaml_config(file_path: str) -> Dict[str, Any]:
    """
    Read and parse YAML configuration file.
    
    Args:
        file_path: Path to the YAML configuration file
        
    Returns:
        Dictionary containing configuration data
    """
    with open(file_path, 'r') as file:
        try:
            return yaml.safe_load(file)
        except yaml.YAMLError as exc:
            print(f"Error reading YAML config: {exc}")
            return None


def init_database():
    """Initialize database and create tables if they don't exist."""
    base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    config_path = os.path.join(base_path, "config.yaml")
    config = read_yaml_config(config_path)
    
    if config and "gfs-miner" in config:
        uri_connection = config["gfs-miner"]["db"]["uri_connection"]
        engine = create_engine(uri_connection, echo=False)
        Base.metadata.create_all(engine)
        print(f"Database initialized: {uri_connection}")
    else:
        print("Error: Could not load database configuration")


# Initialize database when module is imported
if __name__ != "__main__":
    init_database()
