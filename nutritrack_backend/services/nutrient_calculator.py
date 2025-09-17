"""
Nutrient Calculator Service - Part 3
Calculates base nutrients from ingredients using real Anuvaad dataset
"""

import pandas as pd
import os
import logging
from typing import Dict, List, Optional, Tuple
from schemas.input_model import IngredientInfo
import numpy as np

logger = logging.getLogger(__name__)

class NutrientCalculator:
    """Calculate nutrients from ingredients using Anuvaad dataset"""
    
    def __init__(self):
        """Initialize with Anuvaad dataset"""
        self.anuvaad_data = None
        self.food_composition_data = None
        self.nutrient_columns = []
        self.load_datasets()
    
    def load_datasets(self):
        """Load Anuvaad and Food Composition datasets"""
        try:
            # Load Anuvaad dataset with bioavailability factors
            anuvaad_path = "data/Anuvaad_INDB_2024.11_with_bioavailability_columns.xlsx"
            if os.path.exists(anuvaad_path):
                self.anuvaad_data = pd.read_excel(anuvaad_path)
                logger.info(f"Loaded Anuvaad dataset: {self.anuvaad_data.shape}")
            else:
                # Fallback to other Anuvaad files
                fallback_paths = [
                    "data/Anuvaad_INDB_2024.11_with_all_RD_factors.xlsx",
                    "data/Anuvaad_INDB_2024.11_with_Indian_RD_factors.xlsx"
                ]
                for path in fallback_paths:
                    if os.path.exists(path):
                        self.anuvaad_data = pd.read_excel(path)
                        logger.info(f"Loaded Anuvaad dataset from {path}: {self.anuvaad_data.shape}")
                        break
            
            # Load Food Composition dataset as backup
            food_comp_path = "data/Food Composition.csv"
            if os.path.exists(food_comp_path):
                self.food_composition_data = pd.read_csv(food_comp_path)
                logger.info(f"Loaded Food Composition dataset: {self.food_composition_data.shape}")
            
            if self.anuvaad_data is not None:
                self._identify_nutrient_columns()
            else:
                logger.error("No Anuvaad dataset found!")
                
        except Exception as e:
            logger.error(f"Error loading datasets: {str(e)}")
    
    def _identify_nutrient_columns(self):
        """Identify nutrient columns in the dataset"""
        if self.anuvaad_data is None:
            return
        
        # Common nutrient column patterns
        nutrient_patterns = [
            'energy', 'protein', 'fat', 'carb', 'fiber', 'sugar',
            'calcium', 'iron', 'magnesium', 'phosphorus', 'potassium',
            'sodium', 'zinc', 'vitamin', 'thiamine', 'riboflavin',
            'niacin', 'folate', 'vitamin_c', 'vitamin_a', 'vitamin_e'
        ]
        
        self.nutrient_columns = []
        for col in self.anuvaad_data.columns:
            col_lower = col.lower()
            if any(pattern in col_lower for pattern in nutrient_patterns):
                self.nutrient_columns.append(col)
        
        logger.info(f"Identified {len(self.nutrient_columns)} nutrient columns")
        logger.info(f"Nutrient columns: {self.nutrient_columns[:10]}...")  # Show first 10
    
    def find_food_item(self, ingredient_name: str) -> Optional[pd.Series]:
        """
        Find food item in Anuvaad dataset by name matching
        
        Args:
            ingredient_name (str): Name of the ingredient
            
        Returns:
            pd.Series: Food item data or None if not found
        """
        if self.anuvaad_data is None:
            return None
        
        try:
            # Try exact match first
            exact_match = self.anuvaad_data[
                self.anuvaad_data['Food Name'].str.lower() == ingredient_name.lower()
            ]
            if not exact_match.empty:
                return exact_match.iloc[0]
            
            # Try partial match
            partial_match = self.anuvaad_data[
                self.anuvaad_data['Food Name'].str.lower().str.contains(
                    ingredient_name.lower(), na=False
                )
            ]
            if not partial_match.empty:
                return partial_match.iloc[0]
            
            # Try alternative name matching
            alt_match = self.anuvaad_data[
                self.anuvaad_data['Food Name'].str.lower().str.contains(
                    self._get_alternative_names(ingredient_name), na=False
                )
            ]
            if not alt_match.empty:
                return alt_match.iloc[0]
            
            logger.warning(f"Food item not found for: {ingredient_name}")
            return None
            
        except Exception as e:
            logger.error(f"Error finding food item {ingredient_name}: {str(e)}")
            return None
    
    def _get_alternative_names(self, ingredient_name: str) -> str:
        """Get alternative names for ingredient matching"""
        alternatives = {
            'rice': 'rice|chawal|basmati',
            'wheat': 'wheat|gehun|atta',
            'lentils': 'lentil|dal|toor|moong|masoor',
            'chickpeas': 'chickpea|chana|kabuli',
            'kidney beans': 'kidney|rajma|red bean',
            'onion': 'onion|pyaaz',
            'tomato': 'tomato|tamatar',
            'potato': 'potato|aloo',
            'chicken': 'chicken|murgh',
            'paneer': 'paneer|cottage cheese',
            'yogurt': 'yogurt|curd|dahi',
            'milk': 'milk|doodh',
            'oil': 'oil|tel|ghee|butter',
            'ginger': 'ginger|adrak',
            'garlic': 'garlic|lehsun',
            'spinach': 'spinach|palak',
            'cauliflower': 'cauliflower|gobi|phool gobi'
        }
        
        for key, pattern in alternatives.items():
            if key.lower() in ingredient_name.lower():
                return pattern
        
        return ingredient_name
    
    def calculate_nutrients(self, ingredients: List[IngredientInfo]) -> Dict[str, float]:
        """
        Calculate total nutrients for a list of ingredients
        
        Args:
            ingredients (List[IngredientInfo]): List of ingredients with quantities
            
        Returns:
            Dict[str, float]: Total nutrients per 100g
        """
        total_nutrients = {}
        
        try:
            for ingredient in ingredients:
                # Find food item in dataset
                food_item = self.find_food_item(ingredient.name)
                
                if food_item is not None:
                    # Calculate nutrients for this ingredient
                    ingredient_nutrients = self._calculate_ingredient_nutrients(
                        food_item, ingredient.quantity_g
                    )
                    
                    # Add to total
                    for nutrient, value in ingredient_nutrients.items():
                        if nutrient in total_nutrients:
                            total_nutrients[nutrient] += value
                        else:
                            total_nutrients[nutrient] = value
                    
                    logger.info(f"Calculated nutrients for {ingredient.name}: {len(ingredient_nutrients)} nutrients")
                else:
                    logger.warning(f"No nutrient data found for {ingredient.name}")
            
            # Round to 2 decimal places
            total_nutrients = {k: round(v, 2) for k, v in total_nutrients.items()}
            
            logger.info(f"Total nutrients calculated: {len(total_nutrients)} nutrients")
            return total_nutrients
            
        except Exception as e:
            logger.error(f"Error calculating nutrients: {str(e)}")
            return {}
    
    def _calculate_ingredient_nutrients(self, food_item: pd.Series, quantity_g: float) -> Dict[str, float]:
        """
        Calculate nutrients for a single ingredient
        
        Args:
            food_item (pd.Series): Food item data from dataset
            quantity_g (float): Quantity in grams
            
        Returns:
            Dict[str, float]: Nutrients for this ingredient
        """
        nutrients = {}
        
        try:
            # Calculate scaling factor (per 100g to actual quantity)
            scale_factor = quantity_g / 100.0
            
            for nutrient_col in self.nutrient_columns:
                if nutrient_col in food_item.index:
                    value = food_item[nutrient_col]
                    
                    # Handle NaN values
                    if pd.isna(value):
                        continue
                    
                    # Convert to float and scale
                    try:
                        nutrient_value = float(value) * scale_factor
                        nutrients[nutrient_col] = nutrient_value
                    except (ValueError, TypeError):
                        continue
            
            return nutrients
            
        except Exception as e:
            logger.error(f"Error calculating ingredient nutrients: {str(e)}")
            return {}
    
    def get_available_foods(self) -> List[str]:
        """Get list of available foods in the dataset"""
        if self.anuvaad_data is None:
            return []
        
        try:
            foods = self.anuvaad_data['Food Name'].dropna().tolist()
            return sorted(foods)
        except Exception as e:
            logger.error(f"Error getting available foods: {str(e)}")
            return []
    
    def get_nutrient_info(self, food_name: str) -> Dict:
        """Get detailed nutrient information for a food item"""
        food_item = self.find_food_item(food_name)
        
        if food_item is None:
            return {}
        
        nutrient_info = {
            'food_name': food_item.get('Food Name', food_name),
            'nutrients': {}
        }
        
        for nutrient_col in self.nutrient_columns:
            if nutrient_col in food_item.index:
                value = food_item[nutrient_col]
                if not pd.isna(value):
                    nutrient_info['nutrients'][nutrient_col] = float(value)
        
        return nutrient_info

# Global instance
nutrient_calculator = NutrientCalculator()
