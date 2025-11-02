#!/bin/bash

# Setup script for AI Trip Planner
echo "Setting up AI Trip Planner..."

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "Node.js is not installed. Please install Node.js 18 or later."
    exit 1
fi

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Python is not installed. Please install Python 3.9 or later."
    exit 1
fi

# Check if gcloud is installed
if ! command -v gcloud &> /dev/null; then
    echo "Google Cloud SDK is not installed. Please install gcloud CLI."
    exit 1
fi

# Check if Firebase CLI is installed
if ! command -v firebase &> /dev/null; then
    echo "Firebase CLI is not installed. Installing..."
    npm install -g firebase-tools
fi

# Setup Backend
echo "Setting up backend..."
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows use: venv\Scripts\activate
pip install -r requirements.txt
cd ..

# Setup Frontend
echo "Setting up frontend..."
cd frontend
npm install
cd ..

# Initialize Firebase
echo "Initializing Firebase..."
firebase login
firebase init

# Create .env files
echo "Creating environment files..."
cp .env.example .env
cp frontend/.env.example frontend/.env

echo ""
echo "Setup complete!"
echo ""
echo "Next steps:"
echo "1. Update .env and frontend/.env with your API keys and configuration"
echo "2. Set up a service account key in backend/"
echo "3. Run 'npm run dev' in frontend/ to start the frontend"
echo "4. Run 'uvicorn main:app --reload' in backend/ to start the backend"
echo "5. Run './deploy.sh' to deploy to GCP"
