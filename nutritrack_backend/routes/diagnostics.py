"""
Diagnostic endpoints to check system status
"""

from fastapi import APIRouter, HTTPException
from services.nutrient_calculator import nutrient_calculator
from services.bioavailability_engine import bioavailability_engine
import pandas as pd
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/diagnostics", tags=["Diagnostics"])

@router.get("/system-status")
async def get_system_status():
    """
    Get system status and data loading information
    """
    try:
        status = {
            "nutrient_calculator": {
                "anuvaad_data_loaded": nutrient_calculator.anuvaad_data is not None,
                "food_composition_data_loaded": nutrient_calculator.food_composition_data is not None,
                "nutrient_columns_count": len(nutrient_calculator.nutrient_columns),
                "anuvaad_shape": nutrient_calculator.anuvaad_data.shape if nutrient_calculator.anuvaad_data is not None else None,
                "food_composition_shape": nutrient_calculator.food_composition_data.shape if nutrient_calculator.food_composition_data is not None else None
            },
            "bioavailability_engine": {
                "retention_factors_loaded": bioavailability_engine.retention_factors is not None,
                "digestibility_scores_loaded": bioavailability_engine.digestibility_scores is not None,
                "retention_factors_shape": bioavailability_engine.retention_factors.shape if bioavailability_engine.retention_factors is not None else None,
                "digestibility_scores_shape": bioavailability_engine.digestibility_scores.shape if bioavailability_engine.digestibility_scores is not None else None
            }
        }
        
        return status
        
    except Exception as e:
        logger.error(f"Error getting system status: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting system status: {str(e)}")

@router.get("/test-ingredient")
async def test_ingredient_lookup(ingredient_name: str = "rice"):
    """
    Test ingredient lookup in the nutrient database
    """
    try:
        food_item = nutrient_calculator.find_food_item(ingredient_name)
        
        if food_item is not None:
            return {
                "ingredient_name": ingredient_name,
                "found": True,
                "food_name": food_item.get('Food Name', 'Unknown'),
                "sample_nutrients": {
                    col: food_item[col] for col in nutrient_calculator.nutrient_columns[:5] 
                    if col in food_item.index and not pd.isna(food_item[col])
                }
            }
        else:
            return {
                "ingredient_name": ingredient_name,
                "found": False,
                "message": "Ingredient not found in database"
            }
            
    except Exception as e:
        logger.error(f"Error testing ingredient lookup: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error testing ingredient lookup: {str(e)}")

@router.get("/test-nutrient-calculation")
async def test_nutrient_calculation():
    """
    Test nutrient calculation with sample ingredients
    """
    try:
        from schemas.input_model import IngredientInfo
        
        # Test with simple ingredients
        test_ingredients = [
            IngredientInfo(name="Rice", quantity_g=100, category="Grains"),
            IngredientInfo(name="Potato", quantity_g=50, category="Vegetables")
        ]
        
        nutrients = nutrient_calculator.calculate_nutrients(test_ingredients)
        
        return {
            "test_ingredients": [
                {"name": ing.name, "quantity_g": ing.quantity_g, "category": ing.category}
                for ing in test_ingredients
            ],
            "nutrients_calculated": len(nutrients),
            "sample_nutrients": dict(list(nutrients.items())[:5]) if nutrients else {},
            "success": len(nutrients) > 0
        }
        
    except Exception as e:
        logger.error(f"Error testing nutrient calculation: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error testing nutrient calculation: {str(e)}")
