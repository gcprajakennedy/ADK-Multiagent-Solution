# AI-Powered Personalized Trip Planner

An intelligent trip planning application powered by Google Cloud Platform AI technologies, featuring dynamic itinerary generation, real-time recommendations, and seamless booking capabilities.

## Features

- 🤖 **AI-Powered Planning**: Leverages Google Gemini AI for personalized itinerary generation
- 🗺️ **Smart Recommendations**: Integrates Google Maps API for locations, routes, and local insights
- 💰 **Budget Optimization**: Tailored suggestions based on user budget and preferences
- 🌍 **Multilingual Support**: Travel assistance across multiple Indian languages
- ⚡ **Real-time Adaptation**: Dynamic adjustments for weather, delays, and availability
- 💳 **Seamless Booking**: One-click booking with integrated payment gateway
- 📱 **Modern UI**: Responsive design inspired by EaseMyTrip

## Tech Stack

### Frontend
- React 18 with TypeScript
- TailwindCSS for styling
- shadcn/ui components
- Lucide React icons
- Firebase Authentication
- Google Maps JavaScript API

### Backend
- Python FastAPI
- Google Gemini AI (Vertex AI)
- Firebase Admin SDK
- BigQuery for analytics
- Google Maps Platform APIs

### Infrastructure
- Google Cloud Platform (Project: integral-accord-472414-t0)
- Firebase Hosting
- Cloud Functions
- Cloud Run
- BigQuery

## Project Structure

```
AI-Planner/
├── frontend/                 # React application
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── pages/           # Page components
│   │   ├── services/        # API services
│   │   ├── hooks/           # Custom hooks
│   │   └── utils/           # Utility functions
│   ├── public/
│   └── package.json
├── backend/                  # Python FastAPI backend
│   ├── app/
│   │   ├── api/            # API routes
│   │   ├── services/       # Business logic
│   │   ├── models/         # Data models
│   │   └── utils/          # Utilities
│   ├── requirements.txt
│   └── main.py
├── firebase/                 # Firebase configuration
├── .env.example             # Environment variables template
└── deployment/              # Deployment scripts
```

## Setup Instructions

### Prerequisites

1. Node.js 18+ and npm
2. Python 3.9+
3. Google Cloud SDK
4. Firebase CLI

### Environment Setup

1. **Clone and navigate to the project**
   ```bash
   cd "c:\Users\raraja\Documents\Hackathon GCP\Final\AI-Planner"
   ```

2. **Set up GCP Project**
   ```bash
   gcloud config set project integral-accord-472414-t0
   gcloud auth login
   gcloud auth application-default login
   ```

3. **Enable required APIs**
   ```bash
   gcloud services enable aiplatform.googleapis.com
   gcloud services enable maps-backend.googleapis.com
   gcloud services enable places-backend.googleapis.com
   gcloud services enable bigquery.googleapis.com
   gcloud services enable firestore.googleapis.com
   ```

4. **Create environment file**
   ```bash
   cp .env.example .env
   ```
   
   Update `.env` with your credentials:
   - GCP_PROJECT_ID
   - GOOGLE_MAPS_API_KEY
   - FIREBASE_CONFIG
   - GEMINI_API_KEY

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

The frontend will be available at `http://localhost:5173`

### Backend Setup

```bash
cd backend
python -m venv venv
venv\Scripts\activate  # On Windows
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The backend API will be available at `http://localhost:8000`

## Deployment

### Deploy to Firebase

1. **Build frontend**
   ```bash
   cd frontend
   npm run build
   ```

2. **Initialize Firebase**
   ```bash
   firebase login
   firebase init hosting
   ```

3. **Deploy**
   ```bash
   firebase deploy --only hosting
   ```

### Deploy Backend to Cloud Run

```bash
cd backend
gcloud run deploy trip-planner-api \
  --source . \
  --region asia-south1 \
  --allow-unauthenticated \
  --set-env-vars GCP_PROJECT_ID=integral-accord-472414-t0
```

## API Endpoints

### Trip Planning
- `POST /api/v1/trip/generate` - Generate personalized itinerary
- `GET /api/v1/trip/{trip_id}` - Get trip details
- `PUT /api/v1/trip/{trip_id}` - Update trip
- `POST /api/v1/trip/{trip_id}/optimize` - Optimize existing trip

### Booking
- `POST /api/v1/booking/create` - Create booking
- `POST /api/v1/booking/payment` - Process payment
- `GET /api/v1/booking/{booking_id}` - Get booking status

### Recommendations
- `POST /api/v1/recommendations/places` - Get place recommendations
- `POST /api/v1/recommendations/activities` - Get activity suggestions
- `GET /api/v1/recommendations/trending` - Get trending destinations

## Key Features Implementation

### 1. AI-Powered Itinerary Generation
Uses Google Gemini AI to create personalized trip plans based on:
- Budget constraints
- Trip duration
- Interests (heritage, adventure, nightlife, etc.)
- Travel dates
- Number of travelers

### 2. Real-time Adaptations
- Weather API integration
- Traffic and delay monitoring
- Dynamic rescheduling
- Alternative suggestions

### 3. Multilingual Support
Supports multiple Indian languages:
- Hindi
- Tamil
- Telugu
- Bengali
- Marathi
- And more...

### 4. Smart Booking
- Flight booking integration
- Hotel reservations
- Activity bookings
- Transport arrangements
- Bundle pricing

## Environment Variables

```env
# GCP Configuration
GCP_PROJECT_ID=integral-accord-472414-t0
GCP_LOCATION=asia-south1
GOOGLE_APPLICATION_CREDENTIALS=./service-account-key.json

# Google APIs
GOOGLE_MAPS_API_KEY=your_maps_api_key
GEMINI_API_KEY=your_gemini_api_key

# Firebase
FIREBASE_API_KEY=your_firebase_api_key
FIREBASE_AUTH_DOMAIN=your-project.firebaseapp.com
FIREBASE_PROJECT_ID=integral-accord-472414-t0
FIREBASE_STORAGE_BUCKET=your-project.appspot.com

# Backend
BACKEND_URL=http://localhost:8000
FRONTEND_URL=http://localhost:5173

# Payment Gateway
RAZORPAY_KEY_ID=your_razorpay_key
RAZORPAY_KEY_SECRET=your_razorpay_secret
```

## Testing

### Frontend Tests
```bash
cd frontend
npm run test
```

### Backend Tests
```bash
cd backend
pytest
```

## Contributing

1. Fork the repository
2. Create your feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## License

MIT License

## Support

For support and queries, please open an issue in the repository.
