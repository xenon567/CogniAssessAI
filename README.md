# 🧠 AI Cognitive Assessment System

Voice + Face + Language–Driven Cognitive and Emotional State Analyzer

## 🎯 Purpose

An AI-powered system that evaluates a person's cognitive agility, emotional balance, and communication clarity using voice, facial expressions, and linguistic responses.

## 🧩 Core Features

- **Voice-Interactive Platform**: Natural AI conversations for cognitive assessment
- **Multi-Modal Analysis**: Audio, video, and text analysis
- **Real-Time Processing**: Immediate feedback and scoring
- **Cognitive Profiling**: Comprehensive cognitive and emotional state reports

## 🧰 Tech Stack

### Frontend
- **Next.js 14** with App Router
- **TypeScript** for type safety
- **Tailwind CSS** for styling
- **face-api.js** for facial emotion detection
- **Web Speech API** for speech recognition
- **OpenAI TTS** for voice question delivery
- **Recharts** for data visualization

### Backend
- **FastAPI** (Python 3.10+)
- **librosa** for audio analysis
- **OpenAI GPT-4** for semantic analysis
- **DeepFace** for facial emotion recognition
- **pyAudioAnalysis** for voice feature extraction

## 📁 Project Structure

```
CogniAssessAI/
├── frontend/               # Next.js application
│   ├── src/
│   │   ├── app/           # App router pages
│   │   ├── components/    # React components
│   │   ├── lib/           # Utility functions
│   │   └── types/         # TypeScript types
│   └── public/            # Static assets
├── backend/               # FastAPI application
│   ├── app/
│   │   ├── api/          # API routes
│   │   ├── services/     # Business logic
│   │   ├── models/       # Data models
│   │   └── utils/        # Utility functions
│   └── requirements.txt
└── README.md
```

## 🚀 Getting Started

### Quick Start (Recommended)

**Automated Setup (Windows PowerShell):**
```powershell
.\setup.ps1              # Run automated setup
.\verify-setup.ps1       # Verify installation
```

Then add your OpenAI API key to:
- `frontend/.env.local`
- `backend/.env`

**Start the application:**
```powershell
# Terminal 1 - Backend
cd backend
.\start-backend.ps1

# Terminal 2 - Frontend  
cd frontend
.\start-frontend.ps1
```

Open http://localhost:3000 in your browser!

### Manual Setup

See **[QUICKSTART.md](QUICKSTART.md)** for detailed manual setup instructions.

### Prerequisites

- Node.js 18+ and npm
- Python 3.10+
- OpenAI API key ([Get one here](https://platform.openai.com/api-keys))

## 🧬 Cognitive Dimensions Evaluated

1. **Analytical Reasoning** - Logic, problem-solving, structured thought
2. **Critical Thinking** - Depth of reasoning, pattern recognition
3. **Communication** - Fluency, articulation, coherence
4. **Emotional Intelligence** - Calmness, empathy, composure
5. **Adaptability** - Reaction to changes and hypothetical scenarios

## 📈 System Workflow

1. **Session Setup** - Initialize user session
2. **Question Delivery** - AI delivers questions via voice
3. **Voice + Face Capture** - Record audio and video
4. **Data Pipeline** - Process data through backend
5. **Feature Extraction** - Extract voice and facial features
6. **Analysis & Scoring** - Generate cognitive scores
7. **Report Generation** - Output comprehensive report

## 🔐 Environment Variables

### Frontend (.env.local)
```
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_OPENAI_API_KEY=your_openai_key
```

### Backend (.env)
```
OPENAI_API_KEY=your_openai_key
CORS_ORIGINS=http://localhost:3000
```

## 🚢 Deployment

### Frontend (Vercel)
```bash
cd frontend
vercel deploy
```

### Backend (Render/Railway)
- Push code to GitHub
- Connect repository to Render/Railway
- Set environment variables
- Deploy

## 📊 API Endpoints

- `POST /api/analyze` - Analyze audio, video, and text data
- `GET /api/report/{session_id}` - Get cognitive assessment report
- `POST /api/session` - Create new assessment session

## 💡 Future Enhancements

- Adaptive question generation using LangChain
- Longitudinal mood timeline visualization
- Peer comparison using demographic filters
- PDF export of personalized reports
- Fine-tuned emotion recognition models

## � Documentation

- **[QUICKSTART.md](QUICKSTART.md)** - 5-minute setup guide
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - System architecture and design
- **[DEPLOYMENT.md](DEPLOYMENT.md)** - Production deployment guide
- **[TROUBLESHOOTING.md](TROUBLESHOOTING.md)** - Common issues and solutions
- **[PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)** - Complete project overview
- **[DOCUMENTATION_INDEX.md](DOCUMENTATION_INDEX.md)** - Full documentation index
- **[frontend/README.md](frontend/README.md)** - Frontend documentation
- **[backend/README.md](backend/README.md)** - Backend documentation

## 🎯 Features

### ✅ Implemented
- Multi-modal assessment (audio + video + text)
- Real-time speech-to-text transcription
- Facial emotion detection (7 emotions)
- Audio feature extraction (pitch, tone, energy)
- AI-powered semantic analysis (GPT-4)
- Comprehensive cognitive scoring
- Interactive results visualization
- Responsive modern UI

### 🚀 Coming Soon
- User authentication and profiles
- Database integration for history
- PDF report generation
- Email notifications
- Admin dashboard
- Mobile app version

## �📄 License

MIT License - see [LICENSE](LICENSE) file for details.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 🆘 Support

Having issues? Check these resources:
1. [TROUBLESHOOTING.md](TROUBLESHOOTING.md) - Common problems and solutions
2. [QUICKSTART.md](QUICKSTART.md) - Setup instructions
3. API Docs - http://localhost:8000/docs (when backend running)

## ⭐ Acknowledgments

Built with:
- [Next.js](https://nextjs.org/) - React framework
- [FastAPI](https://fastapi.tiangolo.com/) - Python web framework
- [OpenAI](https://openai.com/) - GPT-4 API
- [librosa](https://librosa.org/) - Audio analysis
- [DeepFace](https://github.com/serengil/deepface) - Facial recognition
