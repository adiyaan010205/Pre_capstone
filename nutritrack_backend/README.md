# NutriTrack Backend

A personalized nutrition analyzer that computes bioavailable nutrient intake using FastAPI.

## Features

- **Input Parsing**: Validates user physical metrics, meal data, and context
- **Dish Mapping**: Maps dish names to constituent ingredients
- **Nutrient Calculation**: Aggregates base nutrient values
- **Bioavailability Engine**: Adjusts nutrients based on cooking methods and user context
- **Recommendations**: Provides personalized nutritional suggestions

## Project Structure

```
nutritrack_backend/
├── main.py                 # FastAPI application entry point
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── schemas/
│   └── input_model.py     # Pydantic models for validation
├── services/
│   └── dish_mapper.py     # Dish to ingredients mapping
├── utils/
│   └── context_parser.py  # Context parsing utilities
└── data/
    └── dish_ingredients.csv # Sample dish-ingredient mappings
```

## Installation

1. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Running the Application

```bash
python main.py
```

The API will be available at:
- **API**: http://localhost:8000
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API Endpoints

### POST /analyze-meal

Analyze a meal for nutritional content with bioavailability adjustments.

**Request Body:**
```json
{
  "age": 28,
  "weight_kg": 67,
  "height_cm": 175,
  "dish_name": "Rajma Chawal",
  "quantity_g": 300,
  "cooking_method": "Pressure Cooked",
  "meal_time": "Lunch",
  "post_workout": true,
  "sleep_hours": 4
}
```

**Response:**
```json
{
  "dish_name": "Rajma Chawal",
  "quantity_g": 300.0,
  "stress_level": "high",
  "ingredients_count": 3,
  "base_nutrients": {},
  "adjusted_nutrients": {},
  "rda_coverage": {},
  "recommendations": []
}
```

## Development Phases

- **Phase 1**: ✅ Input parsing and API endpoint (Current)
- **Phase 2**: 🔄 Dish → Ingredient mapping
- **Phase 3**: 🔄 Nutrient aggregation
- **Phase 4**: 🔄 Bioavailability engine
- **Phase 5**: 🔄 Response generation with recommendations

## Testing

Use the Swagger UI at http://localhost:8000/docs to test the API endpoints interactively.
