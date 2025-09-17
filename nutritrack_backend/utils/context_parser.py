"""
Context parsing utilities for deriving additional information from user inputs
"""

from schemas.input_model import StressLevel
import logging

logger = logging.getLogger(__name__)

def infer_stress_level(sleep_hours: float) -> StressLevel:
    """
    Infer stress level from sleep hours
    
    Logic:
    - < 5 hours: High stress (poor sleep quality)
    - 5-7 hours: Medium stress (moderate sleep)
    - > 7 hours: Low stress (good sleep quality)
    
    Args:
        sleep_hours (float): Hours of sleep the previous night
        
    Returns:
        StressLevel: Inferred stress level
    """
    try:
        if sleep_hours < 5:
            stress_level = StressLevel.HIGH
            logger.info(f"High stress inferred from {sleep_hours} hours of sleep")
        elif sleep_hours <= 7:
            stress_level = StressLevel.MEDIUM
            logger.info(f"Medium stress inferred from {sleep_hours} hours of sleep")
        else:
            stress_level = StressLevel.LOW
            logger.info(f"Low stress inferred from {sleep_hours} hours of sleep")
            
        return stress_level
        
    except Exception as e:
        logger.error(f"Error inferring stress level from sleep hours {sleep_hours}: {str(e)}")
        # Default to medium stress if there's an error
        return StressLevel.MEDIUM

def calculate_bmi(weight_kg: float, height_cm: float) -> float:
    """
    Calculate Body Mass Index (BMI)
    
    Args:
        weight_kg (float): Weight in kilograms
        height_cm (float): Height in centimeters
        
    Returns:
        float: BMI value
    """
    try:
        height_m = height_cm / 100
        bmi = weight_kg / (height_m ** 2)
        logger.info(f"Calculated BMI: {bmi:.2f} for weight {weight_kg}kg, height {height_cm}cm")
        return round(bmi, 2)
    except Exception as e:
        logger.error(f"Error calculating BMI: {str(e)}")
        return 0.0

def get_bmi_category(bmi: float) -> str:
    """
    Get BMI category based on WHO standards
    
    Args:
        bmi (float): BMI value
        
    Returns:
        str: BMI category
    """
    try:
        if bmi < 18.5:
            return "Underweight"
        elif bmi < 25:
            return "Normal weight"
        elif bmi < 30:
            return "Overweight"
        else:
            return "Obese"
    except Exception as e:
        logger.error(f"Error categorizing BMI {bmi}: {str(e)}")
        return "Unknown"

def get_activity_multiplier(post_workout: bool, meal_time: str) -> float:
    """
    Get activity multiplier based on workout status and meal time
    
    Args:
        post_workout (bool): Whether meal is consumed after workout
        meal_time (str): Time of day for the meal
        
    Returns:
        float: Activity multiplier for nutritional needs
    """
    try:
        base_multiplier = 1.0
        
        # Increase multiplier if post-workout
        if post_workout:
            base_multiplier *= 1.2
            logger.info("Post-workout meal detected - increasing nutritional needs")
        
        # Adjust based on meal time
        if meal_time.lower() == "breakfast":
            base_multiplier *= 1.1  # Slightly higher needs in morning
        elif meal_time.lower() == "dinner":
            base_multiplier *= 0.9  # Slightly lower needs in evening
            
        logger.info(f"Activity multiplier calculated: {base_multiplier}")
        return round(base_multiplier, 2)
        
    except Exception as e:
        logger.error(f"Error calculating activity multiplier: {str(e)}")
        return 1.0
