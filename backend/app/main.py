from fastapi import FastAPI, File, UploadFile, Form, HTTPException, BackgroundTasks, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.exceptions import RequestValidationError
from typing import Optional
import os
from dotenv import load_dotenv
from pydantic import BaseModel
import json
import logging

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="CogniAssess AI API",
    description="AI-powered cognitive and emotional assessment system",
    version="1.0.0"
)

# Add validation error handler
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    logger.error(f"Validation error for {request.url}: {exc.errors()}")
    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors(), "body": str(exc.body) if hasattr(exc, 'body') else None}
    )

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    import torch
    from app.database import init_db
    init_db()
    
    # Log GPU availability
    if torch.cuda.is_available():
        logger.info(f"🚀 GPU ENABLED: {torch.cuda.get_device_name(0)}")
        logger.info(f"   CUDA Version: {torch.version.cuda}")
        logger.info(f"   GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f} GB")
    else:
        logger.warning("⚠️  GPU NOT AVAILABLE - Running on CPU (slow)")
    
    # Pre-load models to GPU in background
    logger.info("🔄 Starting background model pre-loading to GPU...")
    from app.services.ml_models.huggingface_loader import model_manager
    logger.info(f"   Using device: {model_manager.device}")
    
    # Load models in background thread (lazy loading for faster startup)
    import threading
    def load_models_background():
        try:
            logger.info("   📥 Models configured for lazy-loading...")
            
            # All models load on-demand to avoid GPU OOM
            # Model 1: Speech emotion (CPU - ~300MB, avoid GPU OOM)
            logger.info("   ✓ Speech emotion model (CPU, lazy-load)")
            
            # Model 2: Faster-Whisper TINY (GPU - 75MB, auto-loaded)
            logger.info("   ✓ Faster-Whisper TINY (GPU, lazy-load)")
            
            # Model 3: VADER sentiment (instant, no loading needed)
            logger.info("   ✓ VADER sentiment (rule-based)")
            
            # Model 4: MediaPipe face detection (CPU, lazy loads on first use)
            logger.info("   ✓ MediaPipe (CPU, lazy-load)")
            
            logger.info("✅ OPTIMIZED: Lazy-loading config (avoids GPU OOM)")
        except Exception as e:
            logger.error(f"❌ Model setup failed: {e}")
            logger.info("   Models will load on first request")
    
    # Start background loading (non-blocking)
    threading.Thread(target=load_models_background, daemon=True).start()
    logger.info("   Backend starting - models loading asynchronously...")

# Configure CORS - Allow both 3000 and 3001
origins = [
    "http://localhost:3000",
    "http://localhost:3001",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:3001"
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"]
)

# Create upload directory
UPLOAD_DIR = os.getenv("UPLOAD_DIR", "./uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(f"{UPLOAD_DIR}/audio", exist_ok=True)
os.makedirs(f"{UPLOAD_DIR}/video", exist_ok=True)


# Pydantic models
class AnalysisRequest(BaseModel):
    session_id: str
    question_id: str
    transcript: str
    duration: float


class CognitiveScore(BaseModel):
    analytical_reasoning: float
    critical_thinking: float
    communication: float
    emotional_intelligence: float
    adaptability: float
    overall_score: float


class AudioFeatures(BaseModel):
    pitch_mean: float
    pitch_std: float
    energy: float
    speaking_rate: float
    pause_ratio: float
    voice_quality: float


class AssessmentReport(BaseModel):
    session_id: str
    timestamp: int
    scores: CognitiveScore
    audio_features: AudioFeatures
    qualitative_feedback: str
    overall_state: str
    recommendations: list[str]


@app.get("/")
async def root():
    return {
        "message": "CogniAssess AI API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


@app.get("/api/questions")
async def get_interview_questions():
    """
    Get structured interview questions
    
    Returns 6 scientifically validated questions designed to evoke:
    - Emotional expressions
    - Vocal stress markers
    - Cognitive load
    - Reasoning patterns
    - Adaptability
    - Communication clarity
    """
    from app.services.interview_questions import get_all_questions, get_interview_metadata
    
    return {
        "questions": get_all_questions(),
        "metadata": get_interview_metadata()
    }


@app.get("/api/questions/{question_id}")
async def get_question_by_id_endpoint(question_id: str):
    """Get specific question by ID"""
    from app.services.interview_questions import get_question_by_id
    
    question = get_question_by_id(question_id)
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")
    
    return question


@app.get("/api/acknowledgment/{order}")
async def get_acknowledgment_endpoint(order: int):
    """Get acknowledgment message after user response"""
    from app.services.interview_questions import get_acknowledgment as get_ack_msg
    
    if order < 1 or order > 6:
        raise HTTPException(status_code=400, detail="Order must be between 1 and 6")
    
    return {"acknowledgment": get_ack_msg(order)}


@app.get("/api/tts/question/{question_id}")
async def generate_question_audio(question_id: str):
    """
    Generate audio for interview question using ElevenLabs TTS
    
    Returns MP3 audio file
    """
    from app.services.interview_questions import get_question_by_id
    from app.services.gemini_tts import GeminiTTS
    from fastapi.responses import Response
    
    # Get question
    question = get_question_by_id(question_id)
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")
    
    # Extract question type from ID (e.g., "q1_baseline" -> "baseline")
    question_type = question_id.split('_')[1] if '_' in question_id else "baseline"
    
    # Generate audio with Google TTS
    tts = GeminiTTS()
    audio_bytes = tts.generate_question_audio(
        question_text=question['text'],
        question_type=question_type
    )
    
    if not audio_bytes:
        raise HTTPException(status_code=500, detail="Failed to generate audio")
    
    return Response(
        content=audio_bytes,
        media_type="audio/mpeg",
        headers={
            "Content-Disposition": f"attachment; filename=question_{question_id}.mp3"
        }
    )


@app.get("/api/tts/acknowledgment/{order}")
async def generate_acknowledgment_audio(order: int):
    """
    Generate audio for acknowledgment message using ElevenLabs TTS
    
    Returns MP3 audio file
    """
    from app.services.interview_questions import get_acknowledgment as get_ack_msg
    from app.services.gemini_tts import GeminiTTS
    from fastapi.responses import Response
    
    if order < 1 or order > 6:
        raise HTTPException(status_code=400, detail="Order must be between 1 and 6")
    
    # Get acknowledgment text
    ack_text = get_ack_msg(order)
    
    # Generate audio with Google TTS
    tts = GeminiTTS()
    audio_bytes = tts.generate_acknowledgment_audio(ack_text)
    
    if not audio_bytes:
        raise HTTPException(status_code=500, detail="Failed to generate audio")
    
    return Response(
        content=audio_bytes,
        media_type="audio/mpeg",
        headers={
            "Content-Disposition": f"attachment; filename=acknowledgment_{order}.mp3"
        }
    )


@app.get("/api/tts/test")
async def test_tts():
    """Test Google Cloud TTS (Gemini) connection"""
    from app.services.gemini_tts import test_gemini_tts
    
    success = test_gemini_tts()
    
    if success:
        return {"status": "success", "message": "Google Cloud TTS is working", "provider": "Google Gemini"}
    else:
        return {"status": "error", "message": "Google Cloud TTS connection failed. Check credentials."}


class SessionCreate(BaseModel):
    name: str
    age: int
    occupation: str


@app.post("/api/session")
async def create_session(session_data: SessionCreate):
    """Create a new assessment session with demographic information"""
    from app.database import SessionLocal, Session
    import time
    
    # Validate inputs
    if not session_data.name or len(session_data.name.strip()) == 0:
        raise HTTPException(status_code=400, detail="Name is required")
    if session_data.age < 1 or session_data.age > 120:
        raise HTTPException(status_code=400, detail="Age must be between 1 and 120")
    if not session_data.occupation or len(session_data.occupation.strip()) == 0:
        raise HTTPException(status_code=400, detail="Occupation is required")
    
    session_id = f"session-{int(time.time())}"
    
    # Save to database
    db = SessionLocal()
    try:
        db_session = Session(
            session_id=session_id,
            name=session_data.name.strip(),
            age=session_data.age,
            occupation=session_data.occupation.strip()
        )
        db.add(db_session)
        db.commit()
        db.refresh(db_session)
        
        logger.info(f"Created session {session_id} for {session_data.name}, age {session_data.age}, occupation: {session_data.occupation}")
        
        return {
            "session_id": session_id,
            "created_at": int(time.time()),
            "name": session_data.name,
            "age": session_data.age,
            "occupation": session_data.occupation
        }
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to create session: {e}")
        raise HTTPException(status_code=500, detail="Failed to create session")
    finally:
        db.close()


@app.post("/api/analyze")
async def analyze_response(
    background_tasks: BackgroundTasks,
    session_id: str = Form(...),
    question_id: str = Form(...),
    transcript: str = Form(""),  # Allow empty transcript
    duration: str = Form(...),  # Changed to str, will convert manually
    audio: UploadFile = File(...),
    video: UploadFile = File(...),
):
    """
    Analyze a single question response
    Processes audio, video, and transcript data
    """
    try:
        # Convert duration to float
        try:
            duration_float = float(duration)
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Invalid duration value: {duration}")
        
        logger.info(f"Analyzing response - Session: {session_id}, Question: {question_id}, Duration: {duration_float}s")
        # Input validation
        MAX_FILE_SIZE = 100 * 1024 * 1024  # 100MB
        ALLOWED_AUDIO_TYPES = ["audio/webm", "audio/mpeg", "audio/mp3", "audio/wav", "audio/ogg"]
        ALLOWED_VIDEO_TYPES = ["video/webm", "video/mp4", "video/mpeg"]
        
        # Validate audio file
        if audio.content_type not in ALLOWED_AUDIO_TYPES:
            raise HTTPException(status_code=400, detail=f"Invalid audio format. Allowed: {', '.join(ALLOWED_AUDIO_TYPES)}")
        
        # Validate video file
        if video.content_type not in ALLOWED_VIDEO_TYPES:
            raise HTTPException(status_code=400, detail=f"Invalid video format. Allowed: {', '.join(ALLOWED_VIDEO_TYPES)}")
        
        # Sanitize filenames to prevent directory traversal
        safe_session_id = session_id.replace("..", "").replace("/", "").replace("\\", "")
        safe_question_id = question_id.replace("..", "").replace("/", "").replace("\\", "")
        
        # Save uploaded files
        audio_path = f"{UPLOAD_DIR}/audio/{safe_session_id}_{safe_question_id}.webm"
        video_path = f"{UPLOAD_DIR}/video/{safe_session_id}_{safe_question_id}.webm"
        
        with open(audio_path, "wb") as f:
            content = await audio.read()
            f.write(content)
        
        with open(video_path, "wb") as f:
            content = await video.read()
            f.write(content)
        
        # Import analysis services
        from app.services.audio_analyzer import analyze_audio
        from app.services.video_analyzer import analyze_video
        from app.services.text_analyzer import analyze_text
        from app.services.transcription_service import transcribe_with_timestamps
        import asyncio
        import time as time_module
        
        # OPTIMIZED: Maximum parallelization for speed
        start_time = time_module.time()
        logger.info("⏱️  Starting OPTIMIZED parallel analysis...")
        
        # Run ALL analyses in parallel (transcription + audio + video + text placeholder)
        # Text analysis runs with frontend transcript initially, updated after transcription
        audio_features, emotions, transcription_data, semantic_analysis = await asyncio.gather(
            analyze_audio(audio_path),
            analyze_video(video_path),
            transcribe_with_timestamps(audio_path),
            analyze_text(transcript),  # Start with frontend transcript
            return_exceptions=True  # Don't fail if one analysis errors
        )
        
        # Handle any exceptions
        if isinstance(audio_features, Exception):
            logger.error(f"Audio analysis failed: {audio_features}")
            audio_features = {"status": "fallback", "confidence": 0.0, "data": {}}
        if isinstance(emotions, Exception):
            logger.error(f"Video analysis failed: {emotions}")
            emotions = {"status": "fallback", "confidence": 0.0, "data": []}
        if isinstance(transcription_data, Exception):
            logger.error(f"Transcription failed: {transcription_data}")
            transcription_data = {"status": "fallback", "confidence": 0.0, "data": {"transcript": ""}}
        if isinstance(semantic_analysis, Exception):
            logger.error(f"Text analysis failed: {semantic_analysis}")
            semantic_analysis = {"status": "fallback", "confidence": 0.0, "data": {}}
        
        # Use Whisper transcript if better (re-analyze text only if significantly different)
        whisper_transcript = transcription_data.get("data", {}).get("transcript", "")
        if whisper_transcript and len(whisper_transcript) > len(transcript) + 5:
            logger.info(f"Re-analyzing text with Whisper transcript: {len(whisper_transcript)} chars")
            semantic_analysis = await analyze_text(whisper_transcript)
            transcript = whisper_transcript
        elif whisper_transcript:
            transcript = whisper_transcript
        
        analysis_time = time_module.time() - start_time
        logger.info(f"✅ OPTIMIZED analysis complete in {analysis_time:.2f}s")
        logger.info(f"   📊 Breakdown: Audio={audio_features.get('status','?')}, Video={emotions.get('status','?')}, Transcription={transcription_data.get('status','?')}, Text={semantic_analysis.get('status','?')}")

        # Persist analysis to database
        from app.database import SessionLocal, Analysis
        db = SessionLocal()
        try:
            analysis_row = Analysis(
                session_id=session_id,
                question_id=question_id,
                transcript=transcript,
                duration=duration_float,
                audio_features=audio_features,
                transcription_data=transcription_data,
                emotions=emotions,
                semantic_analysis=semantic_analysis,
            )
            db.add(analysis_row)
            db.commit()
            db.refresh(analysis_row)
        finally:
            db.close()

        # Schedule uploaded file cleanup after response
        try:
            background_tasks.add_task(os.remove, audio_path)
            background_tasks.add_task(os.remove, video_path)
        except Exception:
            pass
        
        # Memory cleanup (force garbage collection after heavy analysis)
        import gc
        background_tasks.add_task(gc.collect)

        return JSONResponse({
            "status": "success",
            "audio_features": audio_features,
            "transcription_data": transcription_data,
            "emotions": emotions,
            "semantic_analysis": semantic_analysis,
            "message": "Analysis complete"
        }, background=background_tasks)
        
    except Exception as e:
        import traceback
        error_detail = traceback.format_exc()
        logger.error(f"❌ Analysis failed: {str(e)}")
        logger.error(f"Traceback: {error_detail}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/report/{session_id}", response_model=AssessmentReport)
async def generate_report(session_id: str):
    """
    Generate comprehensive assessment report
    Combines all analyses and generates cognitive scores
    """
    try:
        # Load analyses from DB and compute real aggregated scores
        from app.database import SessionLocal, Analysis, CognitiveScore as CognitiveScoreModel
        from app.services.scoring_engine import generate_cognitive_scores
        from app.services.text_analyzer import generate_overall_feedback

        db = SessionLocal()
        try:
            rows = db.query(Analysis).filter(Analysis.session_id == session_id).all()
        finally:
            db.close()

        if not rows:
            raise HTTPException(status_code=404, detail="No analyses found for this session")

        # Generate real cognitive scores using all integrated models and parameters
        final_scores = await generate_cognitive_scores(session_id)
        
        # Normalize score keys (ML models return 'communication_score', Pydantic expects 'communication')
        if 'communication_score' in final_scores:
            final_scores['communication'] = final_scores.pop('communication_score')
        if 'emotional_intelligence_score' in final_scores:
            final_scores['emotional_intelligence'] = final_scores.pop('emotional_intelligence_score')
        if 'analytical_reasoning_score' in final_scores:
            final_scores['analytical_reasoning'] = final_scores.pop('analytical_reasoning_score')
        if 'critical_thinking_score' in final_scores:
            final_scores['critical_thinking'] = final_scores.pop('critical_thinking_score')
        if 'adaptability_score' in final_scores:
            final_scores['adaptability'] = final_scores.pop('adaptability_score')

        # Generate qualitative feedback
        feedback = await generate_overall_feedback([r.semantic_analysis or {} for r in rows])

        # Persist final cognitive score (upsert)
        db = SessionLocal()
        try:
            existing = db.query(CognitiveScoreModel).filter(CognitiveScoreModel.session_id == session_id).first()
            if existing:
                # update
                existing.analytical_reasoning = final_scores.get("analytical_reasoning")
                existing.critical_thinking = final_scores.get("critical_thinking")
                existing.communication = final_scores.get("communication")
                existing.emotional_intelligence = final_scores.get("emotional_intelligence")
                existing.adaptability = final_scores.get("adaptability")
                existing.overall_score = final_scores.get("overall_score")
                existing.qualitative_feedback = feedback
                existing.overall_state = ("Excellent - High Performance" if final_scores.get("overall_score", 0) >= 90 else
                                         "Very Good - Strong Abilities" if final_scores.get("overall_score", 0) >= 80 else
                                         "Good - Stable & Competent" if final_scores.get("overall_score", 0) >= 70 else
                                         "Fair - Room for Development" if final_scores.get("overall_score", 0) >= 60 else
                                         "Needs Improvement")
                existing.recommendations = []
                db.add(existing)
            else:
                new_score = CognitiveScoreModel(
                    session_id=session_id,
                    analytical_reasoning=final_scores.get("analytical_reasoning"),
                    critical_thinking=final_scores.get("critical_thinking"),
                    communication=final_scores.get("communication"),
                    emotional_intelligence=final_scores.get("emotional_intelligence"),
                    adaptability=final_scores.get("adaptability"),
                    overall_score=final_scores.get("overall_score"),
                    qualitative_feedback=feedback,
                    overall_state=("Excellent - High Performance" if final_scores.get("overall_score", 0) >= 90 else
                                   "Very Good - Strong Abilities" if final_scores.get("overall_score", 0) >= 80 else
                                   "Good - Stable & Competent" if final_scores.get("overall_score", 0) >= 70 else
                                   "Fair - Room for Development" if final_scores.get("overall_score", 0) >= 60 else
                                   "Needs Improvement"),
                    recommendations=[]
                )
                db.add(new_score)
            db.commit()
        finally:
            db.close()

        # Build response
        # Extract audio features from the data wrapper
        audio_features_data = None
        if rows and rows[-1].audio_features:
            af = rows[-1].audio_features
            # Handle wrapper format: {"status": "success", "data": {...}}
            if isinstance(af, dict) and 'data' in af:
                audio_features_data = af['data']
            else:
                audio_features_data = af
        
        report = AssessmentReport(
            session_id=session_id,
            timestamp=int(__import__('time').time()),
            scores=final_scores,
            audio_features=AudioFeatures(**audio_features_data) if audio_features_data else AudioFeatures(
                pitch_mean=150.0,
                pitch_std=25.0,
                energy=0.7,
                speaking_rate=3.2,
                pause_ratio=0.15,
                voice_quality=0.85
            ),
            qualitative_feedback=feedback,
            overall_state=("Excellent - High Performance" if final_scores.get("overall_score", 0) >= 90 else
                           "Very Good - Strong Abilities" if final_scores.get("overall_score", 0) >= 80 else
                           "Good - Stable & Competent" if final_scores.get("overall_score", 0) >= 70 else
                           "Fair - Room for Development" if final_scores.get("overall_score", 0) >= 60 else
                           "Needs Improvement"),
            recommendations=[]
        )

        return report
        
    except Exception as e:
        import traceback
        error_detail = traceback.format_exc()
        logger.error(f"❌ Report generation failed: {str(e)}")
        logger.error(f"Traceback: {error_detail}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/results/{session_id}")
async def get_results(session_id: str):
    """
    Get assessment results for a session (used by results page)
    """
    try:
        from app.database import SessionLocal, Session as SessionModel, Analysis, CognitiveScore as CognitiveScoreModel
        
        db = SessionLocal()
        try:
            # Check if session exists
            session = db.query(SessionModel).filter(SessionModel.session_id == session_id).first()
            if not session:
                raise HTTPException(status_code=404, detail="Session not found")
            
            # Get cognitive scores
            cognitive_scores = db.query(CognitiveScoreModel).filter(
                CognitiveScoreModel.session_id == session_id
            ).first()
            
            if not cognitive_scores:
                raise HTTPException(status_code=404, detail="No assessment results found. Please complete the assessment first.")
            
            # Get analyses
            analyses = db.query(Analysis).filter(Analysis.session_id == session_id).all()
            
            # Extract audio features from last analysis
            audio_features = {}
            if analyses and analyses[-1].audio_features:
                af = analyses[-1].audio_features
                if isinstance(af, dict) and 'data' in af:
                    af = af['data']
                audio_features = af if isinstance(af, dict) else {}
            
            # Extract emotions
            emotions = []
            for analysis in analyses:
                if analysis.emotions:
                    em = analysis.emotions
                    if isinstance(em, dict) and 'data' in em:
                        em = em['data']
                    if isinstance(em, dict) and 'frames' in em:
                        emotions.extend(em['frames'])
            
            return {
                "session_id": session_id,
                "cognitive_scores": {
                    "analytical_reasoning": cognitive_scores.analytical_reasoning,
                    "critical_thinking": cognitive_scores.critical_thinking,
                    "communication": cognitive_scores.communication,
                    "emotional_intelligence": cognitive_scores.emotional_intelligence,
                    "adaptability": cognitive_scores.adaptability,
                    "overall_score": cognitive_scores.overall_score,
                    "qualitative_feedback": cognitive_scores.qualitative_feedback,
                    "overall_state": cognitive_scores.overall_state,
                    "recommendations": cognitive_scores.recommendations or []
                },
                "audio_features": audio_features,
                "emotions": emotions
            }
        finally:
            db.close()
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/report/{session_id}/pdf")
async def download_pdf_report(session_id: str):
    """
    Generate and download PDF report for a session
    """
    try:
        from app.database import SessionLocal, Session as SessionModel, Analysis, CognitiveScore as CognitiveScoreModel
        from app.services.pdf_report_generator import PDFReportGenerator
        
        # Fetch session data
        db = SessionLocal()
        try:
            session = db.query(SessionModel).filter(SessionModel.session_id == session_id).first()
            if not session:
                raise HTTPException(status_code=404, detail="Session not found")
            
            # Fetch cognitive scores
            cognitive_score = db.query(CognitiveScoreModel).filter(
                CognitiveScoreModel.session_id == session_id
            ).first()
            
            if not cognitive_score:
                raise HTTPException(
                    status_code=400, 
                    detail="Assessment not completed yet. Please complete all questions and submit responses before generating the report."
                )
            
            # Fetch all analyses
            analyses = db.query(Analysis).filter(Analysis.session_id == session_id).all()
            
            # Extract emotions from all analyses
            all_emotions = []
            for analysis in analyses:
                if analysis.emotions:
                    emotions_data = analysis.emotions
                    if isinstance(emotions_data, dict) and 'data' in emotions_data:
                        emotions_data = emotions_data['data']
                    if isinstance(emotions_data, list):
                        all_emotions.extend(emotions_data)
            
            # Get last audio features
            last_audio = {}
            if analyses:
                last_analysis = analyses[-1]
                if last_analysis.audio_features:
                    audio_data = last_analysis.audio_features
                    if isinstance(audio_data, dict) and 'data' in audio_data:
                        last_audio = audio_data['data']
                    else:
                        last_audio = audio_data
            
        finally:
            db.close()
        
        # Prepare report data
        report_data = {
            'session_id': session_id,
            'demographics': {
                'name': session.name or 'N/A',
                'age': session.age or 'N/A',
                'occupation': session.occupation or 'N/A'
            },
            'scores': {
                'analytical_reasoning': cognitive_score.analytical_reasoning or 0,
                'critical_thinking': cognitive_score.critical_thinking or 0,
                'communication': cognitive_score.communication or 0,
                'emotional_intelligence': cognitive_score.emotional_intelligence or 0,
                'adaptability': cognitive_score.adaptability or 0,
                'overall_score': cognitive_score.overall_score or 0
            },
            'audio_features': last_audio,
            'emotions': all_emotions,
            'qualitative_feedback': cognitive_score.qualitative_feedback or 'Assessment completed.',
            'overall_state': cognitive_score.overall_state or 'Assessment Complete',
            'recommendations': cognitive_score.recommendations or []
        }
        
        # Generate PDF
        pdf_dir = f"{UPLOAD_DIR}/reports"
        os.makedirs(pdf_dir, exist_ok=True)
        
        pdf_filename = f"CogniAssess_Report_{session_id}.pdf"
        pdf_path = os.path.join(pdf_dir, pdf_filename)
        
        generator = PDFReportGenerator()
        generator.generate_report(report_data, pdf_path)
        
        # Return PDF file
        return FileResponse(
            path=pdf_path,
            media_type='application/pdf',
            filename=pdf_filename,
            headers={
                "Content-Disposition": f"attachment; filename={pdf_filename}"
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"PDF generation failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to generate PDF: {str(e)}")


@app.delete("/api/session/{session_id}")
async def delete_session(session_id: str):
    """Delete session data"""
    try:
        import shutil
        # Clean up session files
        audio_dir = f"{UPLOAD_DIR}/audio"
        video_dir = f"{UPLOAD_DIR}/video"
        
        for filename in os.listdir(audio_dir):
            if filename.startswith(session_id):
                os.remove(os.path.join(audio_dir, filename))
        
        for filename in os.listdir(video_dir):
            if filename.startswith(session_id):
                os.remove(os.path.join(video_dir, filename))
        
        return {"message": "Session deleted successfully"}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    import sys
    from pathlib import Path
    
    # Add parent directory to path so 'app' module can be found
    backend_dir = Path(__file__).parent.parent
    sys.path.insert(0, str(backend_dir))
    
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
