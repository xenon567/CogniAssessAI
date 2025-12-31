# Backend Setup Guide

## Prerequisites

- Python 3.10 or higher
- pip (Python package manager)
- OpenAI API key

## Installation Steps

### 1. Create Virtual Environment

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 2. Install Dependencies

```powershell
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Copy the example environment file:

```powershell
Copy-Item .env.example .env
```

Edit `.env` and add your configuration:

```
OPENAI_API_KEY=your_openai_api_key_here
CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
UPLOAD_DIR=./uploads
MAX_FILE_SIZE=104857600
```

### 4. Run Development Server

```powershell
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Or use the shortcut:

```powershell
python app/main.py
```

The API will be available at `http://localhost:8000`

API documentation: `http://localhost:8000/docs`

## Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                # FastAPI application entry point
│   └── services/              # Analysis services
│       ├── __init__.py
│       ├── audio_analyzer.py  # Audio feature extraction
│       ├── video_analyzer.py  # Facial emotion detection
│       ├── text_analyzer.py   # LLM semantic analysis
│       └── scoring_engine.py  # Cognitive score calculation
├── uploads/                   # Uploaded files (created automatically)
│   ├── audio/
│   └── video/
├── requirements.txt
└── .env
```

## API Endpoints

### Health Check
```
GET /health
```
Returns server health status

### Create Session
```
POST /api/session
```
Creates a new assessment session and returns session ID

### Analyze Response
```
POST /api/analyze
Content-Type: multipart/form-data

Parameters:
- audio: Audio file (WebM format)
- video: Video file (WebM format)
- session_id: Session identifier
- question_id: Question identifier
- transcript: Text transcript
- duration: Response duration in seconds
```
Analyzes a single question response and returns:
- Audio features (pitch, energy, speaking rate, etc.)
- Facial emotions over time
- Semantic analysis from GPT

### Generate Report
```
POST /api/report/{session_id}
```
Generates comprehensive assessment report with:
- Cognitive scores across all dimensions
- Overall cognitive state
- Qualitative feedback
- Personalized recommendations

### Delete Session
```
DELETE /api/session/{session_id}
```
Removes session data and uploaded files

## Analysis Services

### Audio Analyzer (`audio_analyzer.py`)
Uses librosa to extract:
- **Pitch**: Mean and standard deviation
- **Energy**: Voice amplitude/volume
- **Speaking Rate**: Words per second estimation
- **Pause Ratio**: Percentage of silent periods
- **Voice Quality**: Spectral characteristics

### Video Analyzer (`video_analyzer.py`)
Uses DeepFace to detect:
- Facial emotions (neutral, happy, sad, angry, fear, disgust, surprise)
- Emotion variations over time
- Dominant emotional state
- Emotional stability metrics

### Text Analyzer (`text_analyzer.py`)
Uses OpenAI GPT-4 to evaluate:
- **Clarity**: How well-articulated the response is
- **Coherence**: Logical structure and flow
- **Depth**: Thoroughness of analysis
- **Relevance**: How on-topic the response is
- **Confidence**: Language patterns indicating confidence

### Scoring Engine (`scoring_engine.py`)
Combines all analyses to generate:
- Domain-specific scores (analytical, critical, communication, etc.)
- Overall cognitive score
- Cognitive state classification
- Personalized recommendations

## Key Technologies

- **FastAPI**: Modern async Python web framework
- **librosa**: Audio analysis library
- **DeepFace**: Facial emotion recognition
- **OpenCV**: Computer vision for video processing
- **OpenAI GPT-4**: Natural language understanding
- **Pydantic**: Data validation

## Development Tips

### Testing Endpoints

Use the interactive API docs at `http://localhost:8000/docs` to test endpoints.

### Processing Large Files

The default max file size is 100MB. Adjust `MAX_FILE_SIZE` in `.env` if needed.

### Model Downloads

On first run, DeepFace will download facial recognition models (~300MB). This happens automatically.

## Production Deployment

### Using Render

1. Create a new Web Service on Render
2. Connect your GitHub repository
3. Set build command: `pip install -r requirements.txt`
4. Set start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. Add environment variables in Render dashboard

### Using Railway

1. Create a new project on Railway
2. Connect your GitHub repository
3. Railway auto-detects Python and uses requirements.txt
4. Add environment variables in Railway dashboard

### Docker (Optional)

Create a `Dockerfile`:

```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build and run:

```powershell
docker build -t cogniassess-backend .
docker run -p 8000:8000 --env-file .env cogniassess-backend
```

## Troubleshooting

### Import Errors
- Ensure virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt`

### OpenAI API Errors
- Verify OPENAI_API_KEY is set correctly
- Check API quota and billing status

### DeepFace/OpenCV Issues
- Install system dependencies for OpenCV
- On Windows, may need Visual C++ redistributables

### CORS Errors
- Verify CORS_ORIGINS includes your frontend URL
- Check that frontend is making requests to correct backend URL

### Upload Directory Errors
- Ensure write permissions for upload directory
- Directory is created automatically on first run
