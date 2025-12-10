#!/usr/bin/env python
"""
Quick Start Guide - Organization Management Service

This script helps you get started with the Organization Management Service
in just a few minutes.

Usage:
    python QUICK_START.py

This will:
1. Verify all dependencies are installed
2. Check MongoDB connection
3. Start the FastAPI server
"""

import os
import sys
import subprocess
import time
from pathlib import Path

def print_section(title):
    """Print a formatted section title"""
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70 + "\n")

def check_python():
    """Check Python version"""
    print("Checking Python version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} - OK")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor} - Need Python 3.8+")
        return False

def check_dependencies():
    """Check if required packages are installed"""
    print("Checking dependencies...")
    required = [
        "fastapi",
        "uvicorn",
        "motor",
        "passlib",
        "PyJWT",
        "pydantic",
    ]
    
    missing = []
    for package in required:
        try:
            __import__(package)
            print(f"  ✅ {package}")
        except ImportError:
            print(f"  ❌ {package} - MISSING")
            missing.append(package)
    
    if missing:
        print(f"\n⚠️  Missing packages: {', '.join(missing)}")
        print("\nTo install missing dependencies, run:")
        print("  pip install -r requirements.txt")
        return False
    
    return True

def check_mongodb():
    """Check MongoDB connection"""
    print("Checking MongoDB connection...")
    try:
        from motor.motor_asyncio import AsyncIOMotorClient
        import asyncio
        
        async def test_connection():
            uri = os.getenv("MONGO_URI", "<REDACTED_MONGODB_URI>
            try:
                client = AsyncIOMotorClient(uri, serverSelectionTimeoutMS=2000)
                await client.admin.command("ping")
                return True
            except Exception as e:
                print(f"  ❌ Cannot connect to MongoDB at {uri}")
                print(f"     Error: {str(e)}")
                return False
        
        result = asyncio.run(test_connection())
        if result:
            print("  ✅ MongoDB connection successful")
        return result
    except Exception as e:
        print(f"  ⚠️  Could not test MongoDB: {str(e)}")
        print("     Make sure MongoDB is running on localhost:27017")
        return False

def print_next_steps():
    """Print instructions for next steps"""
    print_section("🚀 Next Steps")
    
    print("1. START THE API SERVER:")
    print("   uvicorn app.main:app --reload --port 8000")
    print()
    
    print("2. OPEN THE API DOCUMENTATION:")
    print("   http://localhost:8000/docs")
    print()
    
    print("3. TRY AN API REQUEST (in another terminal):")
    print("   curl -X POST http://localhost:8000/org/create \\")
    print('     -H "Content-Type: application/json" \\')
    print('     -d \'{"organization_name": "test-org", "email": "admin@test.com", "password": "TestPass123!"}\'')
    print()
    
    print("4. READ THE DOCUMENTATION:")
    print("   - README.md - Main project documentation")
    print("   - ARCHITECTURE.md - System design and scalability")
    print("   - DESIGN_DECISIONS.md - Why certain choices were made")
    print("   - API_TESTING.py - Example API requests")
    print()
    
    print("5. USING DOCKER (Alternative):")
    print("   docker-compose up -d")
    print("   # API will be available at http://localhost:8000")
    print()

def main():
    """Main function"""
    print_section("Organization Management Service - Quick Start")
    
    # Check Python
    if not check_python():
        print("\n❌ Please install Python 3.8 or later")
        return False
    
    print()
    
    # Check dependencies
    if not check_dependencies():
        print("\n❌ Please install missing dependencies:")
        print("   pip install -r requirements.txt")
        return False
    
    print()
    
    # Check MongoDB
    mongodb_ok = check_mongodb()
    
    if not mongodb_ok:
        print("\n⚠️  MongoDB is not available")
        print("   Starting MongoDB is optional for the setup check")
        print("   But you'll need it to run the API")
        print()
        print("   To start MongoDB:")
        print("   - Windows: net start MongoDB (if installed as service)")
        print("   - Docker: docker run -d -p 27017:27017 --name mongodb mongo:latest")
        print("   - Manual: mongod")
    
    print()
    print_section("✅ Setup Check Complete!")
    
    if not mongodb_ok:
        print("\n⚠️  Note: MongoDB is required to run the API")
        print("   Please start MongoDB before running the server")
    
    print_next_steps()
    
    print("="*70)
    print("For more information, see README.md")
    print("="*70 + "\n")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
