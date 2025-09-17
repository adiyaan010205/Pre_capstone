"""
NutriTrack FastAPI Backend - Main Application
Personalized nutrition analyzer with bioavailability calculations
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from schemas.input_model import MealAnalysisRequest, MealAnalysisResponse
from utils.context_parser import infer_stress_level
from services.dish_mapper import map_dish_to_ingredients
from services.nutrient_calculator import nutrient_calculator
from services.bioavailability_engine import bioavailability_engine
from routes.dish_mapping import router as dish_mapping_router
from routes.nutrients import router as nutrients_router
from routes.diagnostics import router as diagnostics_router
from config import settings
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="NutriTrack API",
    description="Personalized nutrition analyzer with bioavailability calculations",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(dish_mapping_router)
app.include_router(nutrients_router)
app.include_router(diagnostics_router)

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "NutriTrack API is running!",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "service": "NutriTrack Backend",
        "version": "1.0.0"
    }

@app.post("/analyze-meal", response_model=MealAnalysisResponse)
async def analyze_meal(request: MealAnalysisRequest):
    """
    Analyze a meal for nutritional content with bioavailability adjustments
    
    This endpoint:
    1. Validates user input
    2. Infers stress level from sleep hours
    3. Maps dish to ingredients
    4. Calculates base nutrients
    5. Applies bioavailability adjustments
    6. Returns nutritional analysis with recommendations
    """
    try:
        logger.info(f"Processing meal analysis for dish: {request.dish_name}")
        
        # Step 1: Infer stress level from sleep hours
        stress_level = infer_stress_level(request.sleep_hours)
        logger.info(f"Inferred stress level: {stress_level} from {request.sleep_hours} hours of sleep")
        
        # Step 2: Map dish to ingredients
        ingredients = map_dish_to_ingredients(request.dish_name, request.quantity_g)
        logger.info(f"Mapped {len(ingredients)} ingredients for {request.dish_name}")
        
        # Step 3 & 4: Calculate base and bioavailable nutrients
        nutrient_result = bioavailability_engine.compute_bioavailable_nutrients(
            ingredients=ingredients,
            cooking_method=request.cooking_method,
            stress_level=stress_level,
            age=request.age,
            post_workout=request.post_workout
        )
        
        # Step 5: Generate recommendations (placeholder for now)
        recommendations = []
        
        # Prepare response
        response = MealAnalysisResponse(
            dish_name=request.dish_name,
            quantity_g=request.quantity_g,
            stress_level=stress_level,
            ingredients_count=len(ingredients),
            base_nutrients=nutrient_result.get("base_nutrients", {}),
            adjusted_nutrients=nutrient_result.get("adjusted_nutrients", {}),
            rda_coverage={},  # Will be populated in Part 5
            recommendations=recommendations
        )
        
        logger.info("Meal analysis completed successfully")
        return response
        
    except Exception as e:
        logger.error(f"Error processing meal analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
