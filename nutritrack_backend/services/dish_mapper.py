"""
Dish to ingredients mapping service
Maps dish names to their constituent ingredients with quantities
Uses both CSV data and Gemini AI for comprehensive mapping
"""

import csv
import os
from typing import List, Dict, Optional
from schemas.input_model import IngredientInfo
from services.gemini_dish_mapper import gemini_mapper
import logging

logger = logging.getLogger(__name__)

# Sample dish-ingredient mappings (will be replaced with CSV data)
SAMPLE_DISH_INGREDIENTS = {
    "rajma chawal": [
        {"name": "Kidney Beans", "quantity_per_100g": 60, "category": "Legumes"},
        {"name": "Rice", "quantity_per_100g": 35, "category": "Grains"},
        {"name": "Onion", "quantity_per_100g": 5, "category": "Vegetables"}
    ],
    "dal chawal": [
        {"name": "Lentils", "quantity_per_100g": 50, "category": "Legumes"},
        {"name": "Rice", "quantity_per_100g": 45, "category": "Grains"},
        {"name": "Ghee", "quantity_per_100g": 5, "category": "Fats"}
    ],
    "chicken curry": [
        {"name": "Chicken", "quantity_per_100g": 70, "category": "Meat"},
        {"name": "Onion", "quantity_per_100g": 15, "category": "Vegetables"},
        {"name": "Tomato", "quantity_per_100g": 10, "category": "Vegetables"},
        {"name": "Oil", "quantity_per_100g": 5, "category": "Fats"}
    ],
    "paneer butter masala": [
        {"name": "Paneer", "quantity_per_100g": 60, "category": "Dairy"},
        {"name": "Tomato", "quantity_per_100g": 20, "category": "Vegetables"},
        {"name": "Onion", "quantity_per_100g": 10, "category": "Vegetables"},
        {"name": "Butter", "quantity_per_100g": 10, "category": "Fats"}
    ]
}

def load_dish_ingredients_csv(csv_path: str = "data/dish_ingredients_comprehensive.csv") -> Dict:
    """
    Load dish-ingredient mappings from CSV file
    
    Args:
        csv_path (str): Path to the CSV file
        
    Returns:
        Dict: Dictionary mapping dish names to ingredients
    """
    dish_ingredients = {}
    
    try:
        if os.path.exists(csv_path):
            with open(csv_path, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    dish_name = row['dish_name'].lower().strip()
                    if dish_name not in dish_ingredients:
                        dish_ingredients[dish_name] = []
                    
                    dish_ingredients[dish_name].append({
                        'name': row['ingredient_name'],
                        'quantity_per_100g': float(row['quantity_per_100g']),
                        'category': row['category']
                    })
            
            logger.info(f"Loaded {len(dish_ingredients)} dishes from CSV")
        else:
            logger.warning(f"CSV file not found at {csv_path}, using sample data")
            dish_ingredients = SAMPLE_DISH_INGREDIENTS
            
    except Exception as e:
        logger.error(f"Error loading CSV file {csv_path}: {str(e)}")
        logger.info("Falling back to sample data")
        dish_ingredients = SAMPLE_DISH_INGREDIENTS
    
    return dish_ingredients

def map_dish_to_ingredients_with_gemini(dish_name: str, total_quantity_g: float) -> List[IngredientInfo]:
    """
    Map dish to ingredients using Gemini AI as primary method
    
    Args:
        dish_name (str): Name of the dish
        total_quantity_g (float): Total quantity of the dish in grams
        
    Returns:
        List[IngredientInfo]: List of ingredients with scaled quantities
    """
    try:
        # Try Gemini first
        gemini_result = gemini_mapper.map_dish_to_ingredients(dish_name, total_quantity_g)
        
        if gemini_result.get("ingredients") and gemini_result.get("source") == "gemini_ai":
            # Convert Gemini result to IngredientInfo objects
            ingredients = []
            for ingredient_data in gemini_result["ingredients"]:
                ingredient = IngredientInfo(
                    name=ingredient_data["name"],
                    quantity_g=ingredient_data["quantity_g"],
                    category=ingredient_data.get("category", "Unknown")
                )
                ingredients.append(ingredient)
            
            logger.info(f"Successfully mapped {dish_name} using Gemini AI")
            return ingredients
        
        # Fallback to CSV data
        logger.info(f"Gemini mapping failed for {dish_name}, falling back to CSV data")
        return map_dish_to_ingredients(dish_name, total_quantity_g)
        
    except Exception as e:
        logger.error(f"Error in Gemini mapping for {dish_name}: {str(e)}")
        return map_dish_to_ingredients(dish_name, total_quantity_g)

def map_dish_to_ingredients(dish_name: str, total_quantity_g: float) -> List[IngredientInfo]:
    """
    Map a dish to its constituent ingredients with scaled quantities
    
    Args:
        dish_name (str): Name of the dish
        total_quantity_g (float): Total quantity of the dish in grams
        
    Returns:
        List[IngredientInfo]: List of ingredients with scaled quantities
    """
    try:
        # Load dish-ingredient mappings
        dish_ingredients = load_dish_ingredients_csv()
        
        # Normalize dish name for lookup
        normalized_dish_name = dish_name.lower().strip()
        
        # Find matching dish
        ingredients_data = None
        for dish_key in dish_ingredients.keys():
            if normalized_dish_name in dish_key or dish_key in normalized_dish_name:
                ingredients_data = dish_ingredients[dish_key]
                logger.info(f"Found matching dish: {dish_key} for input: {dish_name}")
                break
        
        if not ingredients_data:
            logger.warning(f"No ingredients found for dish: {dish_name}")
            # Return a generic ingredient if dish not found
            return [IngredientInfo(
                name="Unknown Dish",
                quantity_g=total_quantity_g,
                category="Mixed"
            )]
        
        # Scale ingredients proportionally
        ingredients = []
        for ingredient_data in ingredients_data:
            # Calculate scaled quantity based on the proportion in 100g
            scaled_quantity = (ingredient_data['quantity_per_100g'] / 100) * total_quantity_g
            
            ingredient = IngredientInfo(
                name=ingredient_data['name'],
                quantity_g=round(scaled_quantity, 2),
                category=ingredient_data['category']
            )
            ingredients.append(ingredient)
        
        logger.info(f"Mapped {len(ingredients)} ingredients for {dish_name} (total: {total_quantity_g}g)")
        return ingredients
        
    except Exception as e:
        logger.error(f"Error mapping dish {dish_name} to ingredients: {str(e)}")
        # Return fallback ingredient
        return [IngredientInfo(
            name="Error - Dish Not Found",
            quantity_g=total_quantity_g,
            category="Unknown"
        )]

def get_available_dishes() -> List[str]:
    """
    Get list of available dishes in the system
    
    Returns:
        List[str]: List of dish names
    """
    try:
        dish_ingredients = load_dish_ingredients_csv()
        dishes = list(dish_ingredients.keys())
        logger.info(f"Retrieved {len(dishes)} available dishes")
        return dishes
    except Exception as e:
        logger.error(f"Error getting available dishes: {str(e)}")
        return list(SAMPLE_DISH_INGREDIENTS.keys())
