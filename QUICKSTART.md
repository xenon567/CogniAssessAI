# Quick Start Guide

## 🚀 Getting Started in 5 Minutes

### Prerequisites
- Node.js 18+ 
- Python 3.10+
- OpenAI API Key ([Get one here](https://platform.openai.com/api-keys))

### Step 1: Clone or Navigate to Project

```powershell
cd CogniAssessAI
```

### Step 2: Setup Frontend

```powershell
# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Create environment file
Copy-Item .env.example .env.local

# Edit .env.local and add your OpenAI API key
# NEXT_PUBLIC_OPENAI_API_KEY=your_key_here

# Start development server
npm run dev
```

Frontend will be running at **http://localhost:3000**

### Step 3: Setup Backend (New Terminal)

```powershell
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Create environment file
Copy-Item .env.example .env

# Edit .env and add your OpenAI API key
# OPENAI_API_KEY=your_key_here

# Start backend server
python app/main.py
```

Backend API will be running at **http://localhost:8000**

### Step 4: Use the Application

1. Open **http://localhost:3000** in your browser
2. Click **"Start Assessment"**
3. Allow camera and microphone permissions
4. Answer the questions (speak naturally!)
5. View your cognitive assessment results

## 📋 What Each Component Does

### Frontend (Next.js)
- Beautiful, responsive UI
- Real-time video preview
- Live speech transcription
- Audio/video recording
- Results visualization with radar charts

### Backend (FastAPI)
- Audio feature extraction (pitch, tone, rhythm)
- Facial emotion detection from video
- AI-powered text analysis with GPT-4
- Cognitive scoring algorithm
- Report generation

## 🎯 Assessment Flow

1. **Session Start** → Creates unique session ID
2. **Question Delivery** → AI presents cognitive questions
3. **Recording** → Captures audio, video, and speech
4. **Analysis** → Processes all data through AI models
5. **Scoring** → Generates cognitive dimension scores
6. **Report** → Displays comprehensive results

## 🧬 Cognitive Dimensions Evaluated

| Dimension | What It Measures |
|-----------|------------------|
| **Analytical Reasoning** | Logic, problem-solving, structured thinking |
| **Critical Thinking** | Depth of reasoning, pattern recognition |
| **Communication** | Fluency, articulation, coherence |
| **Emotional Intelligence** | Calmness, empathy, composure |
| **Adaptability** | Response to change, flexibility |

## 🔧 Troubleshooting

### Camera/Microphone Not Working
- **Chrome/Edge**: Click the camera icon in address bar → Allow
- **Firefox**: Click the shield icon → Permissions → Allow
- Make sure you're on `localhost` or `https://`

### Speech Recognition Not Working
- Only works in **Chrome** and **Edge** browsers
- Ensure microphone permissions are granted
- Check that you're speaking clearly

### Backend Connection Errors
- Make sure backend is running on port 8000
- Check that `NEXT_PUBLIC_API_URL=http://localhost:8000` in frontend `.env.local`
- Verify CORS is configured in backend `.env`

### "Module Not Found" Errors (Backend)
- Ensure virtual environment is activated: `.\venv\Scripts\Activate.ps1`
- Reinstall dependencies: `pip install -r requirements.txt`

## 📊 Sample Output

After completing the assessment, you'll receive:

✅ **Overall Cognitive Score** (0-100)  
✅ **Radar Chart** showing all 5 dimensions  
✅ **Detailed Score Breakdown** by category  
✅ **Qualitative Feedback** from AI analysis  
✅ **Personalized Recommendations** for improvement

## 🎓 Example Questions

The system asks 5-6 adaptive questions like:

- **Analytical**: "You have 50 marbles, remove 10, add 5, then remove half. How many remain?"
- **Critical Thinking**: "Your team's productivity dropped. What factors would you analyze?"
- **Communication**: "Explain a complex concept to someone with no background in it."
- **Emotional**: "Describe a stressful situation and how you managed your emotions."
- **Adaptability**: "Project requirements changed last minute. How do you adapt?"

## 🔐 Privacy & Data

- All processing happens on your machine (local development)
- Audio/video files are stored in `backend/uploads/` directory
- No data is shared externally (except OpenAI API calls for text analysis)
- You can delete session data anytime

## 🌟 Next Steps

### For Development
- Customize questions in `frontend/src/lib/questions.ts`
- Adjust scoring weights in `backend/app/services/scoring_engine.py`
- Add more cognitive dimensions
- Implement database for persistent storage

### For Production
- Follow `DEPLOYMENT.md` for Vercel + Render deployment
- Set up proper database (PostgreSQL, MongoDB)
- Implement user authentication
- Add longitudinal tracking features
- Enable PDF report exports

## 📚 Learn More

- **Frontend Code**: `frontend/src/`
- **Backend Code**: `backend/app/`
- **API Documentation**: http://localhost:8000/docs (when backend is running)
- **Full README**: See main `README.md` for complete details

## 🤝 Need Help?

- Check the comprehensive READMEs in `frontend/` and `backend/` directories
- Review `DEPLOYMENT.md` for production setup
- Check API docs at http://localhost:8000/docs
- Look for error messages in browser console and terminal

---

**Happy Assessing! 🧠✨**
