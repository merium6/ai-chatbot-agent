#!/usr/bin/env python3
"""
Startup script for the RAG AI Agent backend
"""

import subprocess
import sys
import os

def main():
    """Start the FastAPI backend server"""
    print("🚀 Starting RAG AI Agent Backend...")
    
    # Check if we're in the right directory
    if not os.path.exists("backend/main.py"):
        print("❌ Error: Please run this script from the project root directory")
        sys.exit(1)
    
    # Change to backend directory
    os.chdir("backend")
    
    try:
        # Start the server
        subprocess.run([
            sys.executable, "-m", "uvicorn", 
            "main:app", 
            "--reload", 
            "--host", "0.0.0.0", 
            "--port", "8000"
        ])
    except KeyboardInterrupt:
        print("\n👋 Backend server stopped")
    except Exception as e:
        print(f"❌ Error starting backend: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
