"""
Pydantic models for input validation and response formatting
"""

from pydantic import BaseModel, Field, validator
from typing import Dict, List, Optional
from enum import Enum

class StressLevel(str, Enum):
    """Stress level enumeration"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

class MealTime(str, Enum):
    """Meal time enumeration"""
    BREAKFAST = "Breakfast"
    LUNCH = "Lunch"
    DINNER = "Dinner"
    SNACK = "Snack"

class CookingMethod(str, Enum):
    """Cooking method enumeration"""
    RAW = "Raw"
    BOILED = "Boiled"
    STEAMED = "Steamed"
    PRESSURE_COOKED = "Pressure Cooked"
    FRIED = "Fried"
    BAKED = "Baked"
    GRILLED = "Grilled"
    SAUTEED = "Sauteed"

class MealAnalysisRequest(BaseModel):
    """Request model for meal analysis"""
    
    # User physical metrics
    age: int = Field(..., ge=1, le=120, description="User age in years")
    weight_kg: float = Field(..., gt=0, le=300, description="User weight in kilograms")
    height_cm: float = Field(..., gt=0, le=250, description="User height in centimeters")
    
    # Meal details
    dish_name: str = Field(..., min_length=1, max_length=100, description="Name of the dish")
    quantity_g: float = Field(..., gt=0, le=2000, description="Quantity of food in grams")
    cooking_method: CookingMethod = Field(..., description="Method used to cook the food")
    
    # Context information
    meal_time: MealTime = Field(..., description="Time of day when meal is consumed")
    post_workout: bool = Field(default=False, description="Whether this meal is consumed after workout")
    sleep_hours: float = Field(..., ge=0, le=24, description="Hours of sleep the previous night")
    
    @validator('dish_name')
    def validate_dish_name(cls, v):
        """Validate and clean dish name"""
        return v.strip().title()
    
    @validator('age')
    def validate_age(cls, v):
        """Validate age for nutritional calculations"""
        if v < 1 or v > 120:
            raise ValueError('Age must be between 1 and 120 years')
        return v
    
    @validator('sleep_hours')
    def validate_sleep_hours(cls, v):
        """Validate sleep hours"""
        if v < 0 or v > 24:
            raise ValueError('Sleep hours must be between 0 and 24')
        return v

class IngredientInfo(BaseModel):
    """Information about an ingredient in a dish"""
    name: str
    quantity_g: float
    category: str

class MealAnalysisResponse(BaseModel):
    """Response model for meal analysis"""
    
    # Basic meal info
    dish_name: str
    quantity_g: float
    stress_level: StressLevel
    ingredients_count: int
    
    # Nutritional analysis
    base_nutrients: Dict[str, float] = Field(
        default_factory=dict,
        description="Base nutrient values before bioavailability adjustments"
    )
    adjusted_nutrients: Dict[str, float] = Field(
        default_factory=dict,
        description="Nutrient values after bioavailability adjustments"
    )
    
    # RDA coverage and recommendations
    rda_coverage: Dict[str, str] = Field(
        default_factory=dict,
        description="Percentage of RDA met for each nutrient"
    )
    recommendations: List[str] = Field(
        default_factory=list,
        description="Personalized recommendations for nutritional improvements"
    )
    
    class Config:
        """Pydantic configuration"""
        use_enum_values = True
        schema_extra = {
            "example": {
                "dish_name": "Rajma Chawal",
                "quantity_g": 300.0,
                "stress_level": "high",
                "ingredients_count": 3,
                "base_nutrients": {
                    "protein": 24.5,
                    "iron": 3.1,
                    "calcium": 45.2
                },
                "adjusted_nutrients": {
                    "protein": 20.2,
                    "iron": 2.7,
                    "calcium": 38.1
                },
                "rda_coverage": {
                    "protein": "78%",
                    "iron": "36%",
                    "calcium": "42%"
                },
                "recommendations": [
                    "Add 1 boiled egg for more protein.",
                    "Include spinach for iron."
                ]
            }
        }
