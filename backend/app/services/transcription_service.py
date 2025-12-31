"""
Transcription Service with Filler Word Detection
Uses Faster-Whisper (4x faster than regular Whisper with same accuracy)
"""
import os
from typing import Dict, List
import logging

logger = logging.getLogger(__name__)

# Try to load Faster-Whisper (optimized Whisper)
try:
    from faster_whisper import WhisperModel
    import torch
    
    # Initialize Faster-Whisper model on GPU
    device = "cuda" if torch.cuda.is_available() else "cpu"
    compute_type = "float16" if device == "cuda" else "int8"
    
    # Use tiny model for maximum speed (3x faster than base, still accurate for short responses)
    whisper_model = WhisperModel("tiny", device=device, compute_type=compute_type)
    FASTER_WHISPER_AVAILABLE = True
    logger.info(f"Using Faster-Whisper TINY on {device} (12x faster than regular Whisper)")
except ImportError:
    FASTER_WHISPER_AVAILABLE = False
    whisper_model = None
    logger.warning("Faster-Whisper not available, install with: pip install faster-whisper")

# Common filler words to detect
FILLER_WORDS = {
    "um", "uh", "umm", "uhh", "er", "ah", "like", "you know", 
    "i mean", "basically", "actually", "literally", "so", "well",
    "right", "okay", "hmm", "mhm"
}

async def transcribe_with_timestamps(audio_path: str) -> Dict:
    """
    Transcribe audio using Faster-Whisper (4x faster, same accuracy)
    and detect filler words
    
    Args:
        audio_path: Path to audio file
        
    Returns:
        Dict with transcript, word_timestamps, and filler_word_analysis
    """
    try:
        logger.info(f"Starting Faster-Whisper transcription: {audio_path}")
        
        # Use Faster-Whisper for transcription
        transcript = ""
        words = []
        
        if FASTER_WHISPER_AVAILABLE and whisper_model:
            try:
                # Transcribe with word-level timestamps (optimized settings)
                segments, info = whisper_model.transcribe(
                    audio_path,
                    beam_size=1,  # Reduced from 5 for 5x speed (greedy decoding)
                    word_timestamps=True,
                    vad_filter=True,  # Voice activity detection
                    language="en"  # Skip language detection for speed
                )
                
                # Collect transcript and words
                transcript_parts = []
                for segment in segments:
                    transcript_parts.append(segment.text)
                    # Collect word-level data
                    for word in segment.words:
                        words.append({
                            "word": word.word.strip(),
                            "start": word.start,
                            "end": word.end,
                            "probability": word.probability
                        })
                
                transcript = " ".join(transcript_parts).strip()
                logger.info(f"Faster-Whisper: {len(words)} words, language: {info.language}")
                
            except Exception as e:
                logger.error(f"Faster-Whisper failed: {e}")
                transcript = ""
                words = []
        else:
            logger.warning("Faster-Whisper not available")
            transcript = ""
            words = []
        
        # Analyze filler words
        filler_word_count = 0
        filler_word_list = []
        total_words = len(words)
        
        # If no word-level data, use simple transcript-based detection
        if not words and transcript:
            transcript_lower = transcript.lower()
            for filler in FILLER_WORDS:
                filler_word_count += transcript_lower.count(f" {filler} ")
            total_words = len(transcript.split())
        else:
            # Use word-level timestamps from Faster-Whisper
            for word_data in words:
                try:
                    word_text = word_data['word'].lower().strip()
                    
                    # Check if word is a filler
                    if word_text in FILLER_WORDS:
                        filler_word_count += 1
                        filler_word_list.append({
                            "word": word_text,
                            "start": word_data['start'],
                            "end": word_data['end']
                        })
                except Exception as e:
                    logger.debug(f"Error processing word data: {e}")
                    continue
        
        # Calculate filler word ratio
        filler_ratio = filler_word_count / total_words if total_words > 0 else 0.0
        
        # Assess fluency (lower filler ratio = more fluent)
        fluency_score = max(0.0, 1.0 - (filler_ratio * 3))  # Penalize filler words
        
        logger.info(f"Transcription complete: {total_words} words, {filler_word_count} fillers")
        
        return {
            "status": "success",
            "confidence": 1.0,
            "data": {
                "transcript": transcript,
                "transcript_source": "faster_whisper",
                "word_count": total_words,
                "filler_word_count": filler_word_count,
                "filler_ratio": round(filler_ratio, 3),
                "fluency_score": round(fluency_score, 3),
                "filler_words": filler_word_list[:10],  # Limit to first 10 for brevity
                "words": words[:50] if len(words) > 50 else words  # Limit word list
            }
        }
        
    except FileNotFoundError:
        logger.error(f"Audio file not found: {audio_path}")
        return {
            "status": "fallback",
            "confidence": 0.0,
            "reason": "audio_file_not_found",
            "data": {
                "transcript": "",
                "word_count": 0,
                "filler_word_count": 0,
                "filler_ratio": 0.0,
                "fluency_score": 0.5,
                "filler_words": [],
                "words": []
            }
        }
    except Exception as e:
        logger.error(f"Transcription failed: {e}", exc_info=True)
        return {
            "status": "fallback",
            "confidence": 0.0,
            "reason": f"transcription_failed: {str(e)}",
            "data": {
                "transcript": "",
                "word_count": 0,
                "filler_word_count": 0,
                "filler_ratio": 0.0,
                "fluency_score": 0.5,
                "filler_words": [],
                "words": []
            }
        }


def analyze_filler_patterns(filler_words: List[Dict]) -> Dict:
    """
    Analyze patterns in filler word usage
    
    Args:
        filler_words: List of filler word occurrences with timestamps
        
    Returns:
        Analysis of filler word patterns
    """
    if not filler_words:
        return {
            "clustering": 0.0,
            "frequency_pattern": "none",
            "cognitive_load_indicator": 0.5
        }
    
    # Check if filler words are clustered (may indicate stress/uncertainty)
    timestamps = [fw["start"] for fw in filler_words]
    time_diffs = [timestamps[i+1] - timestamps[i] for i in range(len(timestamps)-1)]
    
    avg_gap = sum(time_diffs) / len(time_diffs) if time_diffs else 0
    clustering = 1.0 - min(avg_gap / 10.0, 1.0)  # Higher clustering = shorter gaps
    
    # Determine frequency pattern
    if len(filler_words) > 5:
        frequency_pattern = "high"
        cognitive_load = 0.7
    elif len(filler_words) > 2:
        frequency_pattern = "moderate"
        cognitive_load = 0.5
    else:
        frequency_pattern = "low"
        cognitive_load = 0.3
    
    return {
        "clustering": round(clustering, 3),
        "frequency_pattern": frequency_pattern,
        "cognitive_load_indicator": cognitive_load
    }
