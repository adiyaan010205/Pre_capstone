"""
Configuration settings for NutriTrack Backend
"""

import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Settings:
    """Application settings"""
    
    # API Configuration
    API_TITLE: str = "NutriTrack API"
    API_VERSION: str = "1.0.0"
    API_DESCRIPTION: str = "Personalized nutrition analyzer with bioavailability calculations"
    
    # Gemini AI Configuration
    GEMINI_API_KEY: Optional[str] = os.getenv("GEMINI_API_KEY")
    GEMINI_MODEL: str = "gemini-2.5-pro"
    
    # Data Configuration
    DISH_INGREDIENTS_CSV: str = "data/dish_ingredients_comprehensive.csv"
    FOOD_COMPOSITION_CSV: str = "data/Food Composition.csv"
    ANUVAAD_DATASET: str = "data/Anuvaad_INDB_2024.11_with_all_RD_factors.xlsx"
    
    # Logging Configuration
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    
    # CORS Configuration
    CORS_ORIGINS: list = ["*"]  # In production, specify actual origins
    
    @classmethod
    def is_gemini_available(cls) -> bool:
        """Check if Gemini API is available"""
        return cls.GEMINI_API_KEY is not None and cls.GEMINI_API_KEY.strip() != ""

# Global settings instance
settings = Settings()
