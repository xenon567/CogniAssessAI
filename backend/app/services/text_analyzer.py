import os
from typing import Dict
from openai import AsyncOpenAI
import logging

logger = logging.getLogger(__name__)
client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Use VADER for fast sentiment analysis (100x faster than transformers)
try:
    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
    vader_analyzer = SentimentIntensityAnalyzer()
    VADER_AVAILABLE = True
    logger.info("Using VADER for text sentiment analysis (100x faster than HF)")
except ImportError:
    VADER_AVAILABLE = False
    vader_analyzer = None
    logger.info("VADER not available, using GPT-4o only")

async def analyze_text(transcript: str) -> Dict:
    try:
        # Accept even short transcripts (important for baseline questions)
        if not transcript or len(transcript.strip()) == 0:
            logger.warning("Empty transcript, using default values")
            return {
                "status": "fallback",
                "confidence": 0.0,
                "reason": "transcript_empty",
                "data": {
                    "domain": {"attention": 5, "memory": 5, "language": 5, "executive": 5, "visual": 5},
                    "indicators": {"coherence": 5, "complexity": 5, "relevance": 5}
                }
            }
        
        # Get VADER sentiment analysis (fast, rule-based)
        vader_sentiment = None
        vader_emotions = {}
        
        if VADER_AVAILABLE:
            try:
                scores = vader_analyzer.polarity_scores(transcript)
                
                # Map VADER scores to emotion categories
                compound = scores['compound']
                if compound >= 0.5:
                    dominant_emotion = 'joy'
                    vader_emotions = {'joy': 0.7, 'neutral': 0.2, 'sadness': 0.05, 'anger': 0.05}
                elif compound >= 0.1:
                    dominant_emotion = 'neutral'
                    vader_emotions = {'neutral': 0.6, 'joy': 0.2, 'sadness': 0.1, 'anger': 0.1}
                elif compound >= -0.1:
                    dominant_emotion = 'neutral'
                    vader_emotions = {'neutral': 0.5, 'sadness': 0.2, 'joy': 0.2, 'anger': 0.1}
                elif compound >= -0.5:
                    dominant_emotion = 'sadness'
                    vader_emotions = {'sadness': 0.5, 'neutral': 0.3, 'anger': 0.1, 'joy': 0.1}
                else:
                    dominant_emotion = 'anger'
                    vader_emotions = {'anger': 0.5, 'sadness': 0.3, 'neutral': 0.15, 'joy': 0.05}
                
                vader_sentiment = {
                    'label': 'positive' if compound > 0 else 'negative' if compound < 0 else 'neutral',
                    'score': abs(compound),
                    'compound': compound,
                    'positive': scores['pos'],
                    'negative': scores['neg'],
                    'neutral': scores['neu']
                }
                
                logger.info(f"VADER sentiment: {vader_sentiment['label']} ({compound:.2f}), emotion: {dominant_emotion}")
            except Exception as e:
                logger.warning(f"VADER sentiment analysis failed: {e}")
        
        # Get GPT-4o cognitive analysis (skip if API key missing)
        parsed = {
            "domain": {"attention": 5, "memory": 5, "language": 5, "executive": 5, "visual": 5},
            "indicators": {"coherence": 5, "complexity": 5, "relevance": 5}
        }
        
        if os.getenv("OPENAI_API_KEY"):
            try:
                response = await client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {
                            "role": "system",
                            "content": "You are an expert cognitive psychologist. Analyze this response and return JSON with 'domain' scores (attention, memory, language, executive, visual) and 'indicators' (coherence, complexity, relevance). Use 0-10 scale."
                        },
                        {
                            "role": "user",
                            "content": f"Response: {transcript}"
                        }
                    ],
                    response_format={"type": "json_object"},
                    temperature=0.3
                )
                
                result = response.choices[0].message.content
                import json
                parsed = json.loads(result)
                logger.info(f"GPT-4o analysis complete")
            except Exception as e:
                logger.warning(f"GPT-4o analysis failed: {e}, using defaults")
        
        # Add VADER sentiment data
        if vader_sentiment:
            parsed['vader_sentiment'] = vader_sentiment
            parsed['vader_emotions'] = vader_emotions
        
        logger.info(f"Text analysis completed")
        return {
            "status": "success",
            "confidence": 0.8 if vader_sentiment else 0.5,
            "data": parsed
        }
    except Exception as e:
        logger.error(f"Text analysis failed: {e}", exc_info=True)
        return {
            "status": "fallback",
            "confidence": 0.0,
            "reason": "gpt_analysis_failed",
            "data": {
                "domain": {"attention": 5, "memory": 5, "language": 5, "executive": 5, "visual": 5},
                "indicators": {"coherence": 5, "complexity": 5, "relevance": 5}
            }
        }

async def generate_overall_feedback(combined_scores: Dict) -> str:
    try:
        response = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": "You are a compassionate cognitive psychologist providing feedback."
                },
                {
                    "role": "user",
                    "content": f"Generate brief feedback for scores: {combined_scores}"
                }
            ],
            temperature=0.7,
            max_tokens=200
        )
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"Feedback generation failed: {e}", exc_info=True)
        return "Assessment completed. Please consult with a healthcare professional for detailed interpretation."
