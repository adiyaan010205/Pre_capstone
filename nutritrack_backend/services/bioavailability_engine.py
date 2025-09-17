"""
Bioavailability Engine - Part 4
Adjusts base nutrients using retention, digestibility, and physiological factors
"""

import pandas as pd
import os
import logging
from typing import Dict, List, Optional
from schemas.input_model import IngredientInfo, StressLevel, CookingMethod
from services.nutrient_calculator import nutrient_calculator
import numpy as np

logger = logging.getLogger(__name__)

class BioavailabilityEngine:
    """Calculate bioavailable nutrients using multiple adjustment factors"""
    
    def __init__(self):
        """Initialize with retention and digestibility data"""
        self.retention_factors = None
        self.digestibility_scores = None
        self.load_adjustment_factors()
    
    def load_adjustment_factors(self):
        """Load retention factors and digestibility scores"""
        try:
            # Load retention factors
            retention_path = "data/retention_factors.csv"
            if os.path.exists(retention_path):
                self.retention_factors = pd.read_csv(retention_path)
                logger.info(f"Loaded retention factors: {self.retention_factors.shape}")
            
            # Load digestibility scores
            digestibility_path = "data/digestibility_scores.csv"
            if os.path.exists(digestibility_path):
                self.digestibility_scores = pd.read_csv(digestibility_path)
                logger.info(f"Loaded digestibility scores: {self.digestibility_scores.shape}")
            
        except Exception as e:
            logger.error(f"Error loading adjustment factors: {str(e)}")
    
    def compute_bioavailable_nutrients(
        self,
        ingredients: List[IngredientInfo],
        cooking_method: CookingMethod,
        stress_level: StressLevel,
        age: int,
        post_workout: bool = False
    ) -> Dict[str, Dict[str, float]]:
        """
        Compute bioavailable nutrients for ingredients
        
        Args:
            ingredients: List of ingredients with quantities
            cooking_method: Method used to cook the food
            stress_level: User's stress level
            age: User's age
            post_workout: Whether meal is post-workout
            
        Returns:
            Dict with base and adjusted nutrients
        """
        try:
            # Calculate base nutrients
            base_nutrients = nutrient_calculator.calculate_nutrients(ingredients)
            
            if not base_nutrients:
                logger.warning("No base nutrients calculated")
                return {"base_nutrients": {}, "adjusted_nutrients": {}}
            
            # Calculate adjusted nutrients
            adjusted_nutrients = {}
            
            for nutrient, base_value in base_nutrients.items():
                # Get adjustment factors
                retention_factor = self._get_retention_factor(cooking_method, nutrient)
                digestibility_factor = self._get_digestibility_factor(ingredients, nutrient)
                physiological_factor = self._get_physiological_factor(
                    stress_level, age, post_workout, nutrient
                )
                
                # Calculate adjusted value
                adjusted_value = (
                    base_value * 
                    retention_factor * 
                    digestibility_factor * 
                    physiological_factor
                )
                
                adjusted_nutrients[nutrient] = round(adjusted_value, 2)
                
                logger.debug(
                    f"{nutrient}: {base_value:.2f} -> {adjusted_value:.2f} "
                    f"(R:{retention_factor:.2f}, D:{digestibility_factor:.2f}, P:{physiological_factor:.2f})"
                )
            
            result = {
                "base_nutrients": base_nutrients,
                "adjusted_nutrients": adjusted_nutrients,
                "adjustment_factors": {
                    "cooking_method": cooking_method.value,
                    "stress_level": stress_level.value,
                    "age": age,
                    "post_workout": post_workout
                }
            }
            
            logger.info(f"Calculated bioavailable nutrients: {len(adjusted_nutrients)} nutrients")
            return result
            
        except Exception as e:
            logger.error(f"Error computing bioavailable nutrients: {str(e)}")
            return {"base_nutrients": {}, "adjusted_nutrients": {}}
    
    def _get_retention_factor(self, cooking_method: CookingMethod, nutrient: str) -> float:
        """Get retention factor based on cooking method and nutrient type"""
        if self.retention_factors is None:
            return 1.0  # Default no adjustment
        
        try:
            # Map nutrient to nutrient type
            nutrient_type = self._map_nutrient_to_type(nutrient)
            
            # Find retention factor
            factor_data = self.retention_factors[
                (self.retention_factors['cooking_method'] == cooking_method.value) &
                (self.retention_factors['nutrient_type'] == nutrient_type)
            ]
            
            if not factor_data.empty:
                return float(factor_data.iloc[0]['retention_factor'])
            else:
                # Default retention factor
                return 0.85
                
        except Exception as e:
            logger.error(f"Error getting retention factor: {str(e)}")
            return 0.85
    
    def _get_digestibility_factor(self, ingredients: List[IngredientInfo], nutrient: str) -> float:
        """Get digestibility factor based on ingredient categories"""
        if self.digestibility_scores is None:
            return 1.0  # Default no adjustment
        
        try:
            # Calculate weighted average digestibility based on ingredient quantities
            total_quantity = sum(ing.quantity_g for ing in ingredients)
            weighted_digestibility = 0.0
            
            for ingredient in ingredients:
                weight = ingredient.quantity_g / total_quantity
                
                # Find digestibility for this category
                digest_data = self.digestibility_scores[
                    self.digestibility_scores['food_category'] == ingredient.category
                ]
                
                if not digest_data.empty:
                    digestibility = float(digest_data.iloc[0]['digestibility_factor'])
                else:
                    # Default digestibility
                    digestibility = 0.80
                
                weighted_digestibility += weight * digestibility
            
            return weighted_digestibility
            
        except Exception as e:
            logger.error(f"Error getting digestibility factor: {str(e)}")
            return 0.80
    
    def _get_physiological_factor(
        self, 
        stress_level: StressLevel, 
        age: int, 
        post_workout: bool, 
        nutrient: str
    ) -> float:
        """Get physiological adjustment factor"""
        try:
            base_factor = 1.0
            
            # Stress level adjustments
            if stress_level == StressLevel.HIGH:
                base_factor *= 0.85  # Reduced absorption under stress
            elif stress_level == StressLevel.MEDIUM:
                base_factor *= 0.92
            # LOW stress = 1.0 (no adjustment)
            
            # Age adjustments
            if age < 18:
                base_factor *= 1.1  # Better absorption in youth
            elif age > 65:
                base_factor *= 0.9  # Reduced absorption in elderly
            
            # Post-workout adjustments
            if post_workout:
                # Enhanced absorption for certain nutrients post-workout
                if 'protein' in nutrient.lower():
                    base_factor *= 1.15
                elif 'carb' in nutrient.lower():
                    base_factor *= 1.1
                elif 'mineral' in nutrient.lower() or 'calcium' in nutrient.lower():
                    base_factor *= 1.05
            
            return base_factor
            
        except Exception as e:
            logger.error(f"Error getting physiological factor: {str(e)}")
            return 1.0
    
    def _map_nutrient_to_type(self, nutrient: str) -> str:
        """Map specific nutrient to nutrient type for retention factors"""
        nutrient_lower = nutrient.lower()
        
        if any(protein_word in nutrient_lower for protein_word in ['protein', 'amino']):
            return 'Protein'
        elif any(carb_word in nutrient_lower for carb_word in ['carb', 'sugar', 'starch', 'fiber']):
            return 'Carbohydrates'
        elif any(fat_word in nutrient_lower for fat_word in ['fat', 'lipid', 'oil']):
            return 'Fat'
        elif any(vitamin_word in nutrient_lower for vitamin_word in ['vitamin', 'folate', 'thiamine', 'riboflavin', 'niacin']):
            return 'Vitamins'
        elif any(mineral_word in nutrient_lower for mineral_word in ['calcium', 'iron', 'magnesium', 'phosphorus', 'potassium', 'sodium', 'zinc']):
            return 'Minerals'
        else:
            return 'Minerals'  # Default to minerals
    
    def get_adjustment_summary(self) -> Dict:
        """Get summary of all adjustment factors"""
        return {
            "retention_factors_loaded": self.retention_factors is not None,
            "digestibility_scores_loaded": self.digestibility_scores is not None,
            "available_cooking_methods": list(self.retention_factors['cooking_method'].unique()) if self.retention_factors is not None else [],
            "available_food_categories": list(self.digestibility_scores['food_category'].unique()) if self.digestibility_scores is not None else []
        }

# Global instance
bioavailability_engine = BioavailabilityEngine()
