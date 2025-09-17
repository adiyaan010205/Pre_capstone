# Part 3 & 4: Nutrient Calculator & Bioavailability Engine

## ✅ Completed Features

### Part 3: Nutrient Aggregator
- **Real Dataset Integration**: Uses Anuvaad INDB 2024.11 dataset with bioavailability columns
- **Food Composition Backup**: Fallback to Food Composition.csv for missing items
- **Smart Ingredient Matching**: Advanced name matching with alternative names
- **Comprehensive Nutrient Calculation**: Calculates all available nutrients per ingredient
- **Quantity Scaling**: Automatic scaling based on ingredient quantities

### Part 4: Bioavailability Engine
- **Retention Factors**: Cooking method-based nutrient retention (Raw, Boiled, Steamed, Pressure Cooked, Fried, Baked, Grilled, Sauteed)
- **Digestibility Scores**: Food category-based digestibility factors
- **Physiological Adjustments**: Age, stress level, and post-workout adjustments
- **Multi-Factor Calculation**: `Adjusted = Base × Retention × Digestibility × Physiological`

## 🧪 New API Endpoints

### `/nutrients/compute` (Main Endpoint)
- **Purpose**: Calculate base and bioavailable nutrients for any dish
- **Parameters**:
  - `dish_name`: Name of the dish
  - `quantity_g`: Total quantity in grams
  - `cooking_method`: Boiled, Fried, Pressure Cooked, etc.
  - `stress_level`: low, medium, high
  - `age`: User age
  - `post_workout`: true/false
- **Response**: Complete nutrient analysis with base and adjusted values

### `/nutrients/food-info`
- **Purpose**: Get detailed nutrient info for specific food items
- **Parameters**: `food_name`: Name of the food item
- **Response**: Complete nutrient profile from Anuvaad dataset

### `/nutrients/available-foods`
- **Purpose**: List all foods available in the nutrient database
- **Response**: List of available foods from Anuvaad dataset

### `/nutrients/adjustment-factors`
- **Purpose**: Get information about adjustment factors
- **Response**: Summary of retention factors and digestibility scores

### `/nutrients/test-nutrients`
- **Purpose**: Test endpoint with sample dishes
- **Response**: Test results for multiple dishes and cooking methods

## 📊 Real Data Integration

### Anuvaad Dataset Features:
- **Comprehensive Coverage**: 1000+ Indian food items
- **Bioavailability Columns**: Pre-calculated bioavailability factors
- **Nutrient Rich**: 50+ nutrients per food item
- **Indian Context**: Specifically designed for Indian foods

### Retention Factors (Cooking Methods):
- **Raw**: 100% retention
- **Boiled**: 70-98% retention (vitamins affected by water)
- **Steamed**: 85-99% retention (better than boiling)
- **Pressure Cooked**: 75-97% retention (high heat effects)
- **Fried**: 60-105% retention (vitamins lost, fat added)
- **Baked**: 70-96% retention (moderate heat effects)
- **Grilled**: 65-94% retention (high heat effects)
- **Sauteed**: 80-98% retention (quick cooking)

### Digestibility Scores (Food Categories):
- **Meat**: 95% digestibility
- **Dairy**: 92% digestibility
- **Grains**: 90% digestibility
- **Vegetables**: 85% digestibility
- **Legumes**: 75% digestibility
- **Spices**: 60% digestibility
- **Nuts**: 70% digestibility

## 🧪 Testing Examples

### Test with Real Indian Dishes:

```bash
# Test aloo gobi with different cooking methods
GET /nutrients/compute?dish_name=aloo_gobi&quantity_g=200&cooking_method=Boiled&stress_level=medium&age=25

# Test dal makhani post-workout
GET /nutrients/compute?dish_name=dal_makhani&quantity_g=250&cooking_method=Pressure%20Cooked&stress_level=low&age=30&post_workout=true

# Test biryani with high stress
GET /nutrients/compute?dish_name=biryani&quantity_g=300&cooking_method=Fried&stress_level=high&age=28
```

### Expected Response Format:
```json
{
  "dish_name": "aloo_gobi",
  "quantity_g": 200,
  "ingredients": [
    {"name": "Potato", "quantity_g": 80, "category": "Vegetables"},
    {"name": "Cauliflower", "quantity_g": 100, "category": "Vegetables"},
    {"name": "Onion", "quantity_g": 10, "category": "Vegetables"},
    {"name": "Tomato", "quantity_g": 6, "category": "Vegetables"},
    {"name": "Oil", "quantity_g": 4, "category": "Fats"}
  ],
  "base_nutrients": {
    "Energy_kcal": 180.5,
    "Protein_g": 8.2,
    "Fat_g": 6.8,
    "Carbohydrates_g": 25.4,
    "Calcium_mg": 45.2,
    "Iron_mg": 2.1
  },
  "bioavailable_nutrients": {
    "Energy_kcal": 153.4,
    "Protein_g": 6.6,
    "Fat_g": 6.1,
    "Carbohydrates_g": 24.9,
    "Calcium_mg": 34.4,
    "Iron_mg": 1.6
  },
  "adjustment_factors": {
    "cooking_method": "Boiled",
    "stress_level": "medium",
    "age": 25,
    "post_workout": false
  },
  "ingredients_count": 5
}
```

## 🔧 Setup Instructions

### 1. Install Dependencies:
```bash
pip install -r requirements.txt
```

### 2. Run the Server:
```bash
python main.py
```

### 3. Test Part 3 & 4:
- Visit: http://localhost:8000/docs
- Navigate to "Nutrients" section
- Test the `/nutrients/compute` endpoint

## 🎯 Integration with Previous Parts

### Input from Part 2:
- Dish name and quantity
- Ingredient list with quantities and categories

### Output to Part 5:
- Base nutrient totals
- Bioavailable nutrient totals
- Adjustment factors used
- Ready for RDA comparison and recommendations

## 📝 Key Features

### Real Data Usage:
- **No Mock Data**: All calculations use real Anuvaad dataset
- **Comprehensive Coverage**: 1000+ Indian foods
- **Accurate Values**: Scientifically validated nutrient data
- **Indian Context**: Specifically for Indian cooking methods

### Advanced Calculations:
- **Multi-Factor Adjustments**: Retention × Digestibility × Physiological
- **Smart Matching**: Handles ingredient name variations
- **Quantity Scaling**: Automatic per-100g to actual quantity conversion
- **Error Handling**: Graceful fallbacks for missing data

### Performance Optimized:
- **Dataset Caching**: Loads datasets once at startup
- **Efficient Matching**: Optimized ingredient lookup
- **Memory Management**: Handles large datasets efficiently

## 🚀 Ready for Part 5

Part 3 & 4 are complete and provide:
- **Base Nutrients**: Raw nutrient values from ingredients
- **Bioavailable Nutrients**: Adjusted for cooking, digestion, and physiology
- **Adjustment Factors**: Transparent calculation methodology
- **Real Data**: No mock values, all from Anuvaad dataset

**Next**: Part 5 (Response Generator) will use these nutrient values to:
- Compare against RDA values
- Calculate percentage coverage
- Generate personalized recommendations
- Provide final nutritional analysis
