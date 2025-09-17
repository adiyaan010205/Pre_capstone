"""
Setup script to help configure environment variables
"""

import os
from dotenv import load_dotenv

def setup_environment():
    """Setup environment variables for NutriTrack"""
    
    # Load existing .env file if it exists
    load_dotenv()
    
    # Check if GEMINI_API_KEY is set
    api_key = os.getenv("GEMINI_API_KEY")
    
    if api_key:
        print(f"✅ GEMINI_API_KEY is set: {api_key[:10]}...")
        return True
    else:
        print("❌ GEMINI_API_KEY not found")
        print("\nTo fix this, you have two options:")
        print("\nOption 1: Set environment variable in terminal")
        print("export GEMINI_API_KEY=\"your_api_key_here\"")
        print("\nOption 2: Create a .env file with:")
        print("GEMINI_API_KEY=your_api_key_here")
        print("\nNote: Remove the 'export' keyword from .env files!")
        return False

if __name__ == "__main__":
    setup_environment()
