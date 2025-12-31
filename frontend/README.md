# Frontend Setup Guide

## Prerequisites

- Node.js 18+ and npm
- OpenAI API key

## Installation Steps

### 1. Install Dependencies

```powershell
cd frontend
npm install
```

### 2. Configure Environment Variables

Copy the example environment file:

```powershell
Copy-Item .env.example .env.local
```

Edit `.env.local` and add your API keys:

```
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_OPENAI_API_KEY=your_openai_api_key_here
```

### 3. Run Development Server

```powershell
npm run dev
```

The application will be available at `http://localhost:3000`

## Features

### Home Page (`/`)
- Introduction to the cognitive assessment system
- Overview of features and dimensions evaluated
- "Start Assessment" button

### Assessment Page (`/assessment`)
- Real-time video preview with webcam
- Audio recording with live transcription
- Question display with difficulty indicators
- Progress tracking
- Session management

### Results Page (`/results`)
- Comprehensive cognitive profile
- Radar chart visualization
- Score breakdown by dimension
- Qualitative feedback
- Personalized recommendations

## Project Structure

```
frontend/
├── src/
│   ├── app/                    # Next.js app router
│   │   ├── page.tsx           # Home page
│   │   ├── assessment/        # Assessment flow
│   │   │   └── page.tsx
│   │   ├── results/           # Results display
│   │   │   └── page.tsx
│   │   ├── layout.tsx         # Root layout
│   │   └── globals.css        # Global styles
│   ├── components/            # React components
│   │   ├── QuestionCard.tsx
│   │   ├── VideoPreview.tsx
│   │   └── TranscriptDisplay.tsx
│   ├── hooks/                 # Custom React hooks
│   │   ├── useMediaRecorder.ts
│   │   └── useSpeechRecognition.ts
│   ├── lib/                   # Utility functions
│   │   └── questions.ts
│   └── types/                 # TypeScript types
│       └── assessment.ts
├── public/                    # Static assets
├── package.json
├── tsconfig.json
├── tailwind.config.ts
└── next.config.js
```

## Key Technologies

- **Next.js 14**: React framework with App Router
- **TypeScript**: Type-safe development
- **Tailwind CSS**: Utility-first styling
- **Web APIs**:
  - MediaRecorder API for audio/video capture
  - Web Speech API for speech-to-text
  - getUserMedia for camera/microphone access
- **Recharts**: Data visualization
- **Framer Motion**: Animations

## Development Tips

### Testing Camera/Microphone Access

Make sure you're using HTTPS or localhost, as browsers require secure contexts for media access.

### Speech Recognition Compatibility

The Web Speech API is best supported in Chrome/Edge. For other browsers, you may need to implement a server-side solution.

### Building for Production

```powershell
npm run build
npm start
```

## Troubleshooting

### Camera/Microphone Not Working
- Ensure permissions are granted in browser settings
- Check if another application is using the devices
- Use HTTPS or localhost

### Speech Recognition Not Working
- Only works in Chrome/Edge browsers
- Requires microphone permissions
- Check browser console for errors

### API Connection Issues
- Verify NEXT_PUBLIC_API_URL is correct
- Ensure backend server is running
- Check CORS configuration in backend
