#!/usr/bin/env python3
"""
Setup script to help configure the environment for the RAG AI Agent
"""

import os
import shutil

def setup_environment():
    """Setup environment configuration"""
    print("🚀 Setting up RAG AI Agent environment...")
    
    # Check if .env exists
    if os.path.exists('.env'):
        print("✅ .env file already exists")
        return
    
    # Copy from env.example
    if os.path.exists('env.example'):
        shutil.copy('env.example', '.env')
        print("✅ Created .env file from env.example")
        print("📝 Please edit .env file and add your GROQ_API_KEY")
        print("💡 You can get a free Groq API key at: https://console.groq.com/")
    else:
        print("❌ env.example not found")
        return
    
    # Check for GROQ_API_KEY
    with open('.env', 'r') as f:
        content = f.read()
        if 'your_groq_api_key_here' in content:
            print("⚠️  Remember to replace 'your_groq_api_key_here' with your actual Groq API key")
        else:
            print("✅ GROQ_API_KEY appears to be configured")

if __name__ == "__main__":
    setup_environment()
