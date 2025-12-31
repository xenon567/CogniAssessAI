"""
Google Gemini Text-to-Speech Service
Using Google Cloud Text-to-Speech API
"""

import os
import logging
from typing import Optional, Dict
import base64

try:
    from google.cloud import texttospeech
    GOOGLE_TTS_AVAILABLE = True
except ImportError:
    GOOGLE_TTS_AVAILABLE = False
    texttospeech = None

logger = logging.getLogger(__name__)


class GeminiTTS:
    """Google Cloud Text-to-Speech service for voice interviewer"""
    
    def __init__(self, credentials_path: Optional[str] = None):
        """
        Initialize Google TTS
        
        Args:
            credentials_path: Path to Google Cloud credentials JSON file
        """
        if not GOOGLE_TTS_AVAILABLE:
            logger.error("google-cloud-texttospeech not installed. Run: pip install google-cloud-texttospeech")
            self.client = None
            return
        
        # Set credentials path
        if credentials_path:
            os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = credentials_path
        elif os.getenv("GOOGLE_APPLICATION_CREDENTIALS"):
            credentials_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
        else:
            logger.warning("Google Cloud credentials not found. TTS will not be available.")
            self.client = None
            return
        
        try:
            self.client = texttospeech.TextToSpeechClient()
            logger.info("Google TTS client initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Google TTS client: {e}")
            self.client = None
        
        # Voice configurations
        self.voices = {
            "en-US-Neural2-A": "Male, deep, authoritative",
            "en-US-Neural2-C": "Female, warm, professional",
            "en-US-Neural2-D": "Male, calm, trustworthy",
            "en-US-Neural2-E": "Female, young, energetic",
            "en-US-Neural2-F": "Female, empathetic, soothing",
            "en-US-Neural2-G": "Female, friendly, conversational",
            "en-US-Neural2-H": "Female, soft, nurturing",
            "en-US-Neural2-I": "Male, friendly, approachable",
            "en-US-Neural2-J": "Male, professional, clear"
        }
        
        # Default voice (warm, empathetic female)
        self.default_voice = "en-US-Neural2-F"
    
    def generate_speech(
        self,
        text: str,
        voice_name: str = "en-US-Neural2-F",
        language_code: str = "en-US",
        speaking_rate: float = 1.0,
        pitch: float = 0.0,
        volume_gain_db: float = 0.0
    ) -> Optional[bytes]:
        """
        Generate speech audio from text
        
        Args:
            text: Text to convert to speech
            voice_name: Google voice name (e.g., "en-US-Neural2-F")
            language_code: Language code (e.g., "en-US")
            speaking_rate: Speed (0.25 to 4.0, default 1.0)
            pitch: Pitch adjustment (-20.0 to 20.0, default 0.0)
            volume_gain_db: Volume adjustment (-96.0 to 16.0, default 0.0)
            
        Returns:
            Audio bytes (MP3 format) or None if failed
        """
        if not self.client:
            logger.error("Cannot generate speech: Google TTS client not initialized")
            return None
        
        try:
            # Set the text input
            synthesis_input = texttospeech.SynthesisInput(text=text)
            
            # Build voice configuration
            voice = texttospeech.VoiceSelectionParams(
                language_code=language_code,
                name=voice_name
            )
            
            # Select audio format and settings
            audio_config = texttospeech.AudioConfig(
                audio_encoding=texttospeech.AudioEncoding.MP3,
                speaking_rate=speaking_rate,
                pitch=pitch,
                volume_gain_db=volume_gain_db
            )
            
            logger.info(f"Generating speech for text (length: {len(text)} chars, voice: {voice_name})")
            
            # Perform the text-to-speech request
            response = self.client.synthesize_speech(
                input=synthesis_input,
                voice=voice,
                audio_config=audio_config
            )
            
            audio_bytes = response.audio_content
            logger.info(f"Generated audio: {len(audio_bytes)} bytes")
            return audio_bytes
            
        except Exception as e:
            logger.error(f"Speech generation failed: {e}", exc_info=True)
            return None
    
    def generate_question_audio(
        self,
        question_text: str,
        question_type: str = "baseline",
        save_path: Optional[str] = None
    ) -> Optional[bytes]:
        """
        Generate audio for interview question with appropriate voice settings
        
        Args:
            question_text: Question text
            question_type: Type of question (baseline, positive, negative, stress, cognitive, adaptability)
            save_path: Optional path to save audio file
            
        Returns:
            Audio bytes or None
        """
        # Configure voice settings based on question type
        voice_settings = {
            "baseline": {
                "voice": "en-US-Neural2-F",  # Female, empathetic
                "rate": 0.95,
                "pitch": 0.0,
                "volume": 0.0,
                "description": "Warm, welcoming tone"
            },
            "positive": {
                "voice": "en-US-Neural2-E",  # Female, young, energetic
                "rate": 1.0,
                "pitch": 2.0,  # Slightly higher pitch for positive energy
                "volume": 2.0,  # Slightly louder
                "description": "Encouraging, positive tone"
            },
            "negative": {
                "voice": "en-US-Neural2-F",  # Female, empathetic
                "rate": 0.90,
                "pitch": -1.0,  # Slightly lower pitch
                "volume": -2.0,  # Slightly softer
                "description": "Empathetic, patient tone"
            },
            "stress": {
                "voice": "en-US-Neural2-A",  # Male, authoritative
                "rate": 1.1,  # Faster for urgency
                "pitch": 1.0,
                "volume": 3.0,  # Louder for stress induction
                "description": "Slightly urgent, focused tone"
            },
            "cognitive": {
                "voice": "en-US-Neural2-D",  # Male, calm
                "rate": 0.95,
                "pitch": 0.0,
                "volume": 0.0,
                "description": "Curious, interested tone"
            },
            "adaptability": {
                "voice": "en-US-Neural2-G",  # Female, friendly
                "rate": 0.95,
                "pitch": 0.0,
                "volume": 0.0,
                "description": "Thoughtful, open tone"
            }
        }
        
        settings = voice_settings.get(question_type, voice_settings["baseline"])
        
        logger.info(f"Generating audio for {question_type} question with {settings['description']}")
        
        audio_bytes = self.generate_speech(
            text=question_text,
            voice_name=settings["voice"],
            speaking_rate=settings["rate"],
            pitch=settings["pitch"],
            volume_gain_db=settings["volume"]
        )
        
        if audio_bytes and save_path:
            try:
                with open(save_path, "wb") as f:
                    f.write(audio_bytes)
                logger.info(f"Saved audio to {save_path}")
            except Exception as e:
                logger.error(f"Failed to save audio: {e}")
        
        return audio_bytes
    
    def generate_acknowledgment_audio(
        self,
        acknowledgment_text: str,
        save_path: Optional[str] = None
    ) -> Optional[bytes]:
        """
        Generate audio for acknowledgment/thank you message
        
        Args:
            acknowledgment_text: Acknowledgment text
            save_path: Optional path to save audio file
            
        Returns:
            Audio bytes or None
        """
        logger.info("Generating acknowledgment audio")
        
        audio_bytes = self.generate_speech(
            text=acknowledgment_text,
            voice_name="en-US-Neural2-F",  # Warm female voice
            speaking_rate=0.95,
            pitch=0.0,
            volume_gain_db=0.0
        )
        
        if audio_bytes and save_path:
            try:
                with open(save_path, "wb") as f:
                    f.write(audio_bytes)
                logger.info(f"Saved acknowledgment audio to {save_path}")
            except Exception as e:
                logger.error(f"Failed to save acknowledgment audio: {e}")
        
        return audio_bytes


def test_gemini_tts() -> bool:
    """
    Test Google TTS connection
    
    Returns:
        True if connection successful, False otherwise
    """
    tts = GeminiTTS()
    
    if not tts.client:
        logger.error("Google TTS client not initialized")
        return False
    
    # Test with simple text
    audio = tts.generate_speech("Hello, this is a test.", voice_name="en-US-Neural2-F")
    
    if audio:
        logger.info("✅ Google TTS is working")
        return True
    else:
        logger.error("❌ Google TTS connection failed")
        return False
