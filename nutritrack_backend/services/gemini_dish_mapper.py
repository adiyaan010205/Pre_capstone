"""
Gemini 2.5 Pro integration for advanced dish mapping
Uses AI to map dish names to ingredients with quantities
"""

import os
import json
import logging
from typing import List, Dict, Optional
from google import genai
from google.genai import types
from config import settings

logger = logging.getLogger(__name__)

class GeminiDishMapper:
    """Gemini-powered dish to ingredients mapper"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize Gemini client
        
        Args:
            api_key (str, optional): Gemini API key. If not provided, will use config settings
        """
        self.api_key = api_key or settings.GEMINI_API_KEY
        if not self.api_key:
            logger.warning("GEMINI_API_KEY not found. Gemini features will be disabled.")
            self.client = None
        else:
            try:
                self.client = genai.Client(api_key=self.api_key)
                logger.info("Gemini client initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize Gemini client: {str(e)}")
                self.client = None
    
    def map_dish_to_ingredients(self, dish_name: str, total_quantity_g: float = 100) -> Dict:
        """
        Map dish name to ingredients using Gemini 2.5 Pro
        
        Args:
            dish_name (str): Name of the dish
            total_quantity_g (float): Total quantity in grams
            
        Returns:
            Dict: Structured ingredient mapping
        """
        if not self.client:
            logger.warning("Gemini client not available, returning empty mapping")
            return {
                "dish": dish_name,
                "ingredients": [],
                "source": "gemini_unavailable"
            }
        
        try:
            # Create the prompt for Gemini
            prompt = self._create_dish_mapping_prompt(dish_name, total_quantity_g)
            
            # Generate content using Gemini 2.5 Pro
            contents = [
                types.Content(
                    role="user",
                    parts=[types.Part.from_text(text=prompt)]
                )
            ]
            
            generate_content_config = types.GenerateContentConfig(
                thinking_config=types.ThinkingConfig(thinking_budget=-1)
            )
            
            # Get response from Gemini
            response_text = ""
            for chunk in self.client.models.generate_content_stream(
                model="gemini-2.5-pro",
                contents=contents,
                config=generate_content_config
            ):
                response_text += chunk.text
            
            # Parse the response
            result = self._parse_gemini_response(response_text, dish_name, total_quantity_g)
            logger.info(f"Successfully mapped {dish_name} using Gemini")
            return result
            
        except Exception as e:
            logger.error(f"Error mapping dish {dish_name} with Gemini: {str(e)}")
            return {
                "dish": dish_name,
                "ingredients": [],
                "source": "gemini_error",
                "error": str(e)
            }
    
    def _create_dish_mapping_prompt(self, dish_name: str, total_quantity_g: float) -> str:
        """
        Create a detailed prompt for Gemini to map dish to ingredients
        
        Args:
            dish_name (str): Name of the dish
            total_quantity_g (float): Total quantity in grams
            
        Returns:
            str: Formatted prompt for Gemini
        """
        prompt = f"""
You are an expert Indian chef and nutritionist. I need you to break down the dish "{dish_name}" into its constituent ingredients with accurate quantities.

For a total serving of {total_quantity_g}g of "{dish_name}", please provide:

1. List all main ingredients with their quantities in grams
2. Include cooking oils, spices, and seasonings
3. Be specific about ingredient forms (e.g., "chopped onions", "ginger paste", "boiled potatoes")
4. Ensure quantities add up to approximately {total_quantity_g}g total
5. Consider typical Indian cooking methods and proportions

Please respond in this exact JSON format:
{{
    "dish": "{dish_name}",
    "ingredients": [
        {{"name": "Ingredient Name", "quantity_g": 50, "category": "Category", "description": "Brief description"}},
        {{"name": "Another Ingredient", "quantity_g": 30, "category": "Category", "description": "Brief description"}}
    ],
    "total_quantity_g": {total_quantity_g},
    "cooking_method": "Typical cooking method",
    "cuisine_type": "Indian"
}}

Categories should be one of: Vegetables, Grains, Legumes, Meat, Dairy, Fats, Spices, Sweeteners, Liquids, Nuts, Fruits

Focus on authentic Indian recipes and typical household proportions. Be precise with quantities.
"""
        return prompt
    
    def _parse_gemini_response(self, response_text: str, dish_name: str, total_quantity_g: float) -> Dict:
        """
        Parse Gemini response and extract ingredient mapping
        
        Args:
            response_text (str): Raw response from Gemini
            dish_name (str): Original dish name
            total_quantity_g (float): Total quantity
            
        Returns:
            Dict: Parsed ingredient mapping
        """
        try:
            # Try to extract JSON from the response
            json_start = response_text.find('{')
            json_end = response_text.rfind('}') + 1
            
            if json_start != -1 and json_end != -1:
                json_str = response_text[json_start:json_end]
                result = json.loads(json_str)
                
                # Validate and clean the result
                if "ingredients" in result:
                    # Ensure all ingredients have required fields
                    for ingredient in result["ingredients"]:
                        if "category" not in ingredient:
                            ingredient["category"] = "Unknown"
                        if "description" not in ingredient:
                            ingredient["description"] = ""
                    
                    result["source"] = "gemini_ai"
                    return result
            
            # If JSON parsing fails, create a fallback response
            logger.warning(f"Failed to parse JSON from Gemini response for {dish_name}")
            return {
                "dish": dish_name,
                "ingredients": [],
                "source": "gemini_parse_error",
                "raw_response": response_text[:200] + "..." if len(response_text) > 200 else response_text
            }
            
        except json.JSONDecodeError as e:
            logger.error(f"JSON decode error for {dish_name}: {str(e)}")
            return {
                "dish": dish_name,
                "ingredients": [],
                "source": "json_error",
                "error": str(e)
            }
    
    def get_available_dishes_suggestions(self, partial_name: str) -> List[str]:
        """
        Get dish name suggestions based on partial input using Gemini
        
        Args:
            partial_name (str): Partial dish name
            
        Returns:
            List[str]: List of suggested dish names
        """
        if not self.client:
            return []
        
        try:
            prompt = f"""
Given the partial dish name "{partial_name}", suggest 5 popular Indian dishes that match or are similar.
Return only the dish names, one per line, without any additional text.
"""
            
            contents = [
                types.Content(
                    role="user",
                    parts=[types.Part.from_text(text=prompt)]
                )
            ]
            
            response_text = ""
            for chunk in self.client.models.generate_content_stream(
                model="gemini-2.5-pro",
                contents=contents
            ):
                response_text += chunk.text
            
            # Parse suggestions
            suggestions = [line.strip() for line in response_text.split('\n') if line.strip()]
            return suggestions[:5]  # Return top 5 suggestions
            
        except Exception as e:
            logger.error(f"Error getting dish suggestions: {str(e)}")
            return []

# Global instance
gemini_mapper = GeminiDishMapper()
