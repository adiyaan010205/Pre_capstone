"""
Dish mapping endpoints for Part 2 testing
"""

from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from schemas.input_model import IngredientInfo
from services.dish_mapper import (
    map_dish_to_ingredients, 
    map_dish_to_ingredients_with_gemini,
    get_available_dishes
)
from services.gemini_dish_mapper import gemini_mapper
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/dish-mapping", tags=["Dish Mapping"])

class DishMappingResponse:
    """Response model for dish mapping"""
    def __init__(self, dish: str, ingredients: List[IngredientInfo], source: str, total_quantity_g: float):
        self.dish = dish
        self.ingredients = ingredients
        self.source = source
        self.total_quantity_g = total_quantity_g
        self.ingredients_count = len(ingredients)

@router.get("/map-dish")
async def map_dish_to_ingredients_endpoint(
    dish_name: str = Query(..., description="Name of the dish to map"),
    quantity_g: float = Query(100, description="Total quantity in grams"),
    use_gemini: bool = Query(False, description="Use Gemini AI for mapping")
):
    """
    Map a dish to its constituent ingredients
    
    This endpoint demonstrates Part 2 functionality:
    - Maps dish names to ingredients with quantities
    - Uses either CSV data or Gemini AI
    - Scales quantities based on total serving size
    """
    try:
        logger.info(f"Mapping dish: {dish_name} (quantity: {quantity_g}g, gemini: {use_gemini})")
        
        if use_gemini:
            ingredients = map_dish_to_ingredients_with_gemini(dish_name, quantity_g)
            source = "gemini_ai"
        else:
            ingredients = map_dish_to_ingredients(dish_name, quantity_g)
            source = "csv_data"
        
        response = DishMappingResponse(
            dish=dish_name,
            ingredients=ingredients,
            source=source,
            total_quantity_g=quantity_g
        )
        
        logger.info(f"Successfully mapped {dish_name} to {len(ingredients)} ingredients")
        return response
        
    except Exception as e:
        logger.error(f"Error mapping dish {dish_name}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error mapping dish: {str(e)}")

@router.get("/available-dishes")
async def get_available_dishes_endpoint():
    """
    Get list of dishes available in the system
    """
    try:
        dishes = get_available_dishes()
        return {
            "available_dishes": dishes,
            "total_count": len(dishes)
        }
    except Exception as e:
        logger.error(f"Error getting available dishes: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting dishes: {str(e)}")

@router.get("/dish-suggestions")
async def get_dish_suggestions(
    partial_name: str = Query(..., description="Partial dish name for suggestions")
):
    """
    Get dish name suggestions using Gemini AI
    """
    try:
        suggestions = gemini_mapper.get_available_dishes_suggestions(partial_name)
        return {
            "partial_name": partial_name,
            "suggestions": suggestions,
            "count": len(suggestions)
        }
    except Exception as e:
        logger.error(f"Error getting dish suggestions: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting suggestions: {str(e)}")

@router.get("/test-mapping")
async def test_dish_mapping():
    """
    Test endpoint with sample dishes to verify Part 2 functionality
    """
    test_dishes = [
        {"name": "aloo_gobi", "quantity": 200},
        {"name": "dal_makhani", "quantity": 250},
        {"name": "paneer_butter_masala", "quantity": 300},
        {"name": "biryani", "quantity": 400}
    ]
    
    results = []
    
    for test_dish in test_dishes:
        try:
            ingredients = map_dish_to_ingredients(test_dish["name"], test_dish["quantity"])
            results.append({
                "dish": test_dish["name"],
                "quantity_g": test_dish["quantity"],
                "ingredients_count": len(ingredients),
                "ingredients": [
                    {
                        "name": ing.name,
                        "quantity_g": ing.quantity_g,
                        "category": ing.category
                    } for ing in ingredients
                ],
                "status": "success"
            })
        except Exception as e:
            results.append({
                "dish": test_dish["name"],
                "quantity_g": test_dish["quantity"],
                "error": str(e),
                "status": "error"
            })
    
    return {
        "test_results": results,
        "total_tested": len(test_dishes),
        "successful": len([r for r in results if r["status"] == "success"])
    }
