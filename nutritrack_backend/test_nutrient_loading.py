"""
Test script to check if nutrient data is loading properly
"""

import os
import sys
sys.path.append('.')

from services.nutrient_calculator import nutrient_calculator
from services.bioavailability_engine import bioavailability_engine
from schemas.input_model import IngredientInfo

def test_nutrient_loading():
    """Test if nutrient data is loading properly"""
    
    print("=== Testing Nutrient Calculator ===")
    
    # Check if datasets are loaded
    print(f"Anuvaad data loaded: {nutrient_calculator.anuvaad_data is not None}")
    if nutrient_calculator.anuvaad_data is not None:
        print(f"Anuvaad data shape: {nutrient_calculator.anuvaad_data.shape}")
        print(f"Anuvaad columns: {list(nutrient_calculator.anuvaad_data.columns[:10])}")
    
    print(f"Food composition data loaded: {nutrient_calculator.food_composition_data is not None}")
    if nutrient_calculator.food_composition_data is not None:
        print(f"Food composition data shape: {nutrient_calculator.food_composition_data.shape}")
    
    print(f"Nutrient columns identified: {len(nutrient_calculator.nutrient_columns)}")
    print(f"First 10 nutrient columns: {nutrient_calculator.nutrient_columns[:10]}")
    
    # Test ingredient matching
    print("\n=== Testing Ingredient Matching ===")
    test_ingredients = ["rice", "potato", "onion", "tomato"]
    
    for ingredient in test_ingredients:
        food_item = nutrient_calculator.find_food_item(ingredient)
        if food_item is not None:
            print(f"✅ Found: {ingredient} -> {food_item.get('Food Name', 'Unknown')}")
        else:
            print(f"❌ Not found: {ingredient}")
    
    # Test nutrient calculation
    print("\n=== Testing Nutrient Calculation ===")
    test_ingredients_list = [
        IngredientInfo(name="Potato", quantity_g=100, category="Vegetables"),
        IngredientInfo(name="Onion", quantity_g=50, category="Vegetables")
    ]
    
    nutrients = nutrient_calculator.calculate_nutrients(test_ingredients_list)
    print(f"Calculated nutrients: {len(nutrients)} nutrients")
    if nutrients:
        print("Sample nutrients:")
        for nutrient, value in list(nutrients.items())[:5]:
            print(f"  {nutrient}: {value}")
    else:
        print("❌ No nutrients calculated!")
    
    # Test bioavailability engine
    print("\n=== Testing Bioavailability Engine ===")
    print(f"Retention factors loaded: {bioavailability_engine.retention_factors is not None}")
    print(f"Digestibility scores loaded: {bioavailability_engine.digestibility_scores is not None}")
    
    if bioavailability_engine.retention_factors is not None:
        print(f"Retention factors shape: {bioavailability_engine.retention_factors.shape}")
    
    if bioavailability_engine.digestibility_scores is not None:
        print(f"Digestibility scores shape: {bioavailability_engine.digestibility_scores.shape}")

if __name__ == "__main__":
    test_nutrient_loading()
