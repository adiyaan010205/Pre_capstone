"""
Nutrients calculation endpoints for Part 3 & 4
"""

from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional, Dict
from schemas.input_model import IngredientInfo, StressLevel, CookingMethod
from services.nutrient_calculator import nutrient_calculator
from services.bioavailability_engine import bioavailability_engine
from services.dish_mapper import map_dish_to_ingredients
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/nutrients", tags=["Nutrients"])

class NutrientCalculationRequest:
    """Request model for nutrient calculation"""
    def __init__(self, dish_name: str, quantity_g: float, cooking_method: str, 
                 stress_level: str, age: int, post_workout: bool = False):
        self.dish_name = dish_name
        self.quantity_g = quantity_g
        self.cooking_method = CookingMethod(cooking_method)
        self.stress_level = StressLevel(stress_level)
        self.age = age
        self.post_workout = post_workout

@router.post("/compute")
async def compute_nutrients(
    dish_name: str = Query(..., description="Name of the dish"),
    quantity_g: float = Query(100, description="Total quantity in grams"),
    cooking_method: str = Query("Boiled", description="Cooking method used"),
    stress_level: str = Query("medium", description="Stress level (low/medium/high)"),
    age: int = Query(25, description="User age"),
    post_workout: bool = Query(False, description="Whether meal is post-workout")
):
    """
    Compute base and bioavailable nutrients for a dish
    
    This endpoint demonstrates Part 3 & 4 functionality:
    - Maps dish to ingredients (Part 2)
    - Calculates base nutrients (Part 3)
    - Applies bioavailability adjustments (Part 4)
    """
    try:
        logger.info(f"Computing nutrients for {dish_name} ({quantity_g}g, {cooking_method}, {stress_level} stress)")
        
        # Step 1: Map dish to ingredients (Part 2)
        ingredients = map_dish_to_ingredients(dish_name, quantity_g)
        
        if not ingredients:
            raise HTTPException(status_code=404, detail=f"No ingredients found for dish: {dish_name}")
        
        # Step 2 & 3: Calculate base and bioavailable nutrients (Part 3 & 4)
        nutrient_result = bioavailability_engine.compute_bioavailable_nutrients(
            ingredients=ingredients,
            cooking_method=CookingMethod(cooking_method),
            stress_level=StressLevel(stress_level),
            age=age,
            post_workout=post_workout
        )
        
        # Prepare response
        response = {
            "dish_name": dish_name,
            "quantity_g": quantity_g,
            "ingredients": [
                {
                    "name": ing.name,
                    "quantity_g": ing.quantity_g,
                    "category": ing.category
                } for ing in ingredients
            ],
            "base_nutrients": nutrient_result.get("base_nutrients", {}),
            "bioavailable_nutrients": nutrient_result.get("adjusted_nutrients", {}),
            "adjustment_factors": nutrient_result.get("adjustment_factors", {}),
            "ingredients_count": len(ingredients)
        }
        
        logger.info(f"Successfully computed nutrients for {dish_name}")
        return response
        
    except Exception as e:
        logger.error(f"Error computing nutrients for {dish_name}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error computing nutrients: {str(e)}")

@router.get("/food-info")
async def get_food_nutrient_info(
    food_name: str = Query(..., description="Name of the food item")
):
    """
    Get detailed nutrient information for a specific food item
    """
    try:
        nutrient_info = nutrient_calculator.get_nutrient_info(food_name)
        
        if not nutrient_info:
            raise HTTPException(status_code=404, detail=f"Food item not found: {food_name}")
        
        return nutrient_info
        
    except Exception as e:
        logger.error(f"Error getting food info for {food_name}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting food info: {str(e)}")

@router.get("/available-foods")
async def get_available_foods():
    """
    Get list of foods available in the nutrient database
    """
    try:
        foods = nutrient_calculator.get_available_foods()
        return {
            "available_foods": foods[:50],  # Return first 50 for performance
            "total_count": len(foods)
        }
    except Exception as e:
        logger.error(f"Error getting available foods: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting available foods: {str(e)}")

@router.get("/adjustment-factors")
async def get_adjustment_factors():
    """
    Get information about available adjustment factors
    """
    try:
        summary = bioavailability_engine.get_adjustment_summary()
        return summary
    except Exception as e:
        logger.error(f"Error getting adjustment factors: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting adjustment factors: {str(e)}")

@router.get("/test-nutrients")
async def test_nutrient_calculation():
    """
    Test endpoint with sample dishes to verify Part 3 & 4 functionality
    """
    test_cases = [
        {
            "dish_name": "aloo_gobi",
            "quantity_g": 200,
            "cooking_method": "Boiled",
            "stress_level": "medium",
            "age": 25,
            "post_workout": False
        },
        {
            "dish_name": "dal_makhani",
            "quantity_g": 250,
            "cooking_method": "Pressure Cooked",
            "stress_level": "low",
            "age": 30,
            "post_workout": True
        },
        {
            "dish_name": "biryani",
            "quantity_g": 300,
            "cooking_method": "Fried",
            "stress_level": "high",
            "age": 28,
            "post_workout": False
        }
    ]
    
    results = []
    
    for test_case in test_cases:
        try:
            # Map dish to ingredients
            ingredients = map_dish_to_ingredients(
                test_case["dish_name"], 
                test_case["quantity_g"]
            )
            
            if ingredients:
                # Calculate nutrients
                nutrient_result = bioavailability_engine.compute_bioavailable_nutrients(
                    ingredients=ingredients,
                    cooking_method=CookingMethod(test_case["cooking_method"]),
                    stress_level=StressLevel(test_case["stress_level"]),
                    age=test_case["age"],
                    post_workout=test_case["post_workout"]
                )
                
                results.append({
                    "test_case": test_case,
                    "ingredients_count": len(ingredients),
                    "base_nutrients_count": len(nutrient_result.get("base_nutrients", {})),
                    "adjusted_nutrients_count": len(nutrient_result.get("adjusted_nutrients", {})),
                    "status": "success"
                })
            else:
                results.append({
                    "test_case": test_case,
                    "error": "No ingredients found",
                    "status": "error"
                })
                
        except Exception as e:
            results.append({
                "test_case": test_case,
                "error": str(e),
                "status": "error"
            })
    
    return {
        "test_results": results,
        "total_tested": len(test_cases),
        "successful": len([r for r in results if r["status"] == "success"])
    }
