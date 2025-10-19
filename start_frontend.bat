@echo off
REM Startup script for the RAG AI Agent frontend

echo 🚀 Starting RAG AI Agent Frontend...

REM Check if we're in the right directory
if not exist "frontend" (
    echo ❌ Error: Please run this script from the project root directory
    exit /b 1
)

REM Change to frontend directory
cd frontend

REM Check if node_modules exists
if not exist "node_modules" (
    echo 📦 Installing dependencies...
    npm install
)

REM Start the development server
echo 🌐 Starting Next.js development server...
npm run dev
