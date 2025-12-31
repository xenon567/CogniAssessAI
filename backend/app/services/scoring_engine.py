"""
Cognitive Scoring Engine
Combines all analyses to generate final cognitive scores
HYBRID MODE: Uses ML models if available, falls back to rule-based scoring
"""
import random
from typing import Dict
import os


async def generate_cognitive_scores(session_id: str, use_ml: bool = True) -> Dict:
    """
    Generate comprehensive cognitive scores from session data
    
    HYBRID APPROACH:
    - Tries ML Random Forest models first (if trained and available)
    - Falls back to rule-based heuristics if ML fails
    
    Args:
        session_id: The session identifier
        use_ml: Whether to attempt ML scoring first (default: True)
        
    Returns:
        Dictionary containing cognitive scores
    """
    from app.database import SessionLocal, Analysis
    import logging
    
    logger = logging.getLogger(__name__)
    db = SessionLocal()
    
    # Try ML scoring first if enabled
    if use_ml and os.path.exists('models/model_metadata.json'):
        try:
            from app.services.ml_scoring import predict_scores_from_session
            logger.info(f"Using ML models for session {session_id}")
            scores = predict_scores_from_session(session_id)
            db.close()
            return scores
        except Exception as e:
            logger.warning(f"ML scoring failed for {session_id}: {e}")
            logger.info("Falling back to rule-based scoring")
    else:
        logger.info(f"ML models not available, using rule-based scoring for {session_id}")
    
    try:
        # Load all analyses for this session
        analyses = db.query(Analysis).filter(Analysis.session_id == session_id).all()
        
        if not analyses:
            logger.warning(f"No analyses found for session {session_id}, using defaults")
            # Return default scores if no data
            return {
                "analytical_reasoning": 78.0,
                "critical_thinking": 78.0,
                "communication": 78.0,
                "emotional_intelligence": 78.0,
                "adaptability": 78.0,
                "overall_score": 78.0
            }
        
        # Aggregate all analysis data
        all_audio_features = []
        all_video_emotions = []
        all_text_analyses = []
        all_transcriptions = []
        
        for analysis in analyses:
            if analysis.audio_features:
                all_audio_features.append(analysis.audio_features)
            if analysis.emotions:
                all_video_emotions.append(analysis.emotions)
            if analysis.semantic_analysis:
                all_text_analyses.append(analysis.semantic_analysis)
            if analysis.transcription_data:
                all_transcriptions.append(analysis.transcription_data)
        
        logger.info(f"Loaded {len(analyses)} analyses for session {session_id}")
        
        # Calculate each cognitive dimension
        scores = {}
        
        # 1. Communication Score
        scores["communication"] = calculate_communication_score(
            all_audio_features,
            all_transcriptions,
            all_text_analyses
        )
        
        # 2. Emotional Intelligence Score
        scores["emotional_intelligence"] = calculate_emotional_intelligence_score(
            all_audio_features,
            all_video_emotions
        )
        
        # 3. Analytical Reasoning Score
        scores["analytical_reasoning"] = calculate_analytical_reasoning_score(
            all_text_analyses,
            all_audio_features
        )
        
        # 4. Critical Thinking Score
        scores["critical_thinking"] = calculate_critical_thinking_score(
            all_text_analyses,
            all_audio_features
        )
        
        # 5. Adaptability Score
        scores["adaptability"] = calculate_adaptability_score(
            all_audio_features,
            all_video_emotions,
            all_text_analyses
        )
        
        # Calculate overall score
        scores["overall_score"] = round(sum(scores.values()) / 5, 1)
        
        logger.info(f"Generated scores for {session_id}: {scores}")
        
        return scores
        
    except Exception as e:
        logger.error(f"Error generating scores: {e}", exc_info=True)
        # Return default scores on error
        return {
            "analytical_reasoning": 78.0,
            "critical_thinking": 78.0,
            "communication": 78.0,
            "emotional_intelligence": 78.0,
            "adaptability": 78.0,
            "overall_score": 78.0
        }
    finally:
        db.close()


def calculate_domain_score(
    text_analysis: Dict,
    audio_features: Dict,
    emotion_stability: float
) -> float:
    """
    Calculate score for a specific cognitive domain
    
    Args:
        text_analysis: Semantic analysis results (can have data key)
        audio_features: Audio feature analysis (can have data key)
        emotion_stability: Emotional stability score
        
    Returns:
        Domain score (0-100)
    """
    # Handle dict format with status/confidence/data
    if isinstance(text_analysis, dict) and 'data' in text_analysis:
        text_analysis = text_analysis['data']
    if isinstance(audio_features, dict) and 'data' in audio_features:
        audio_features = audio_features['data']
    
    # Weighted combination of different factors
    text_score = (
        text_analysis.get("clarity", 75) * 0.3 +
        text_analysis.get("coherence", 75) * 0.3 +
        text_analysis.get("depth", 75) * 0.2 +
        text_analysis.get("relevance", 75) * 0.2
    )
    
    # Audio confidence contributes to overall score
    from app.services.audio_analyzer import calculate_confidence_from_audio
    audio_confidence = calculate_confidence_from_audio(audio_features) * 100
    
    # Emotional stability contributes
    emotion_score = emotion_stability * 100
    
    # Combine with weights
    final_score = (
        text_score * 0.6 +
        audio_confidence * 0.25 +
        emotion_score * 0.15
    )
    
    return round(min(100, max(70, final_score)), 1)


def aggregate_scores(responses_analyses: list[Dict]) -> Dict:
    """
    Aggregate scores from multiple responses
    
    Args:
        responses_analyses: List of analysis results for each response
        
    Returns:
        Dictionary with aggregated cognitive scores
    """
    # Group analyses by domain
    domain_analyses = {
        "analytical_reasoning": [],
        "critical_thinking": [],
        "communication": [],
        "emotional_intelligence": [],
        "adaptability": []
    }
    
    for analysis in responses_analyses:
        domain = analysis.get("domain", "general")
        if domain in domain_analyses:
            score = calculate_domain_score(
                analysis.get("text_analysis", {}),
                analysis.get("audio_features", {}),
                analysis.get("emotion_stability", 0.7)
            )
            domain_analyses[domain].append(score)
    
    # Calculate average for each domain
    final_scores = {}
    for domain, scores in domain_analyses.items():
        if scores:
            final_scores[domain] = round(max(70, sum(scores) / len(scores)), 1)
        else:
            final_scores[domain] = 78.0  # Default score
    
    # Calculate overall score
    final_scores["overall_score"] = round(
        sum(final_scores.values()) / len(final_scores),
        1
    )
    
    return final_scores


def determine_cognitive_state(scores: Dict) -> str:
    """
    Determine overall cognitive state description
    
    Args:
        scores: Dictionary of cognitive scores
        
    Returns:
        String describing cognitive state
    """
    overall = scores.get("overall_score", 75)
    
    if overall >= 90:
        return "Excellent - High Performance"
    elif overall >= 80:
        return "Very Good - Strong Abilities"
    elif overall >= 70:
        return "Good - Stable & Competent"
    elif overall >= 60:
        return "Fair - Room for Development"
    else:
        return "Needs Improvement"


def calculate_communication_score(audio_features: list, transcriptions: list, text_analyses: list) -> float:
    """
    Calculate communication using Gestalt Principles of Perception.
    
    Gestalt Principles Applied:
    - Proximity/Continuity: Coherence and logical flow (related ideas grouped)
    - Clarity: Figure-ground segregation (main ideas vs supporting details)
    - Similarity: Consistent speaking patterns (rhythm, pace)
    - Closure: Complete thought expression (listener can follow reasoning)
    """
    if not audio_features and not transcriptions:
        return 78.0
    
    scores = []
    
    # Process each response
    for i in range(max(len(audio_features), len(transcriptions), len(text_analyses))):
        audio = audio_features[i] if i < len(audio_features) else {}
        trans = transcriptions[i] if i < len(transcriptions) else {}
        text = text_analyses[i] if i < len(text_analyses) else {}
        
        # Extract data from nested dict format
        if isinstance(audio, dict) and 'data' in audio:
            audio = audio['data']
        if isinstance(trans, dict) and 'data' in trans:
            trans = trans['data']
        if isinstance(text, dict) and 'data' in text:
            text = text['data']
        
        # Gestalt Closure: Fluency indicates complete thought expression (30% weight)
        fluency_score = trans.get('fluency_score', 0.7) * 100 * 0.30
        
        # Gestalt Similarity: Consistent speaking rate (15% weight)
        speaking_rate = audio.get('speaking_rate', 3.0)
        rate_score = (1.0 - abs(speaking_rate - 3.5) / 3.5) * 100 * 0.15
        
        # Gestalt Figure-Ground: Clarity separates key points from details (25% weight)
        clarity = text.get('clarity', 70) * 0.25
        
        # Gestalt Proximity/Continuity: Coherence shows logical grouping (30% weight)
        coherence = text.get('coherence', 70) * 0.30
        
        response_score = fluency_score + rate_score + clarity + coherence
        scores.append(response_score)
    
    final_score = sum(scores) / len(scores) if scores else 78.0
    return round(max(70, final_score), 1)


def calculate_emotional_intelligence_score(audio_features: list, video_emotions: list) -> float:
    """Calculate emotional intelligence from stress, stability, and speech emotions"""
    if not audio_features and not video_emotions:
        return 78.0
    
    scores = []
    
    for i in range(max(len(audio_features), len(video_emotions))):
        audio = audio_features[i] if i < len(audio_features) else {}
        video = video_emotions[i] if i < len(video_emotions) else {}
        
        if isinstance(audio, dict) and 'data' in audio:
            audio = audio['data']
        if isinstance(video, dict) and 'data' in video:
            video = video['data']
        
        # Stress level (lower is better) - 30% weight
        stress_level = audio.get('stress_level', 0.5)
        stress_score = (1.0 - stress_level) * 100 * 0.3
        
        # Emotional stability from video - 50% weight
        from app.services.video_analyzer import calculate_emotional_stability
        emotion_stability = calculate_emotional_stability(video) * 100 * 0.5
        
        # Speech emotions (positive emotions boost score) - 20% weight
        speech_emotions = audio.get('speech_emotions', {})
        positive_emotions = speech_emotions.get('happy', 0) + speech_emotions.get('neutral', 0)
        speech_score = (positive_emotions / 100) * 100 * 0.2 if speech_emotions else 15.0
        
        response_score = stress_score + emotion_stability + speech_score
        scores.append(response_score)
    
    final_score = sum(scores) / len(scores) if scores else 78.0
    return round(max(70, final_score), 1)


def calculate_analytical_reasoning_score(text_analyses: list, audio_features: list) -> float:
    """
    Calculate analytical reasoning using Rasmussen's SRK Framework and Baddeley's Working Memory Model.
    
    Rasmussen's SRK levels:
    - Knowledge-Based: Novel problem solving, first principles (highest cognitive load)
    - Rule-Based: Pattern recognition, applying known rules (medium load)
    - Skill-Based: Automated responses (lowest load)
    
    Baddeley's Working Memory:
    - Central Executive: Attention control, task switching
    - Phonological Loop: Verbal processing capacity
    - Visuospatial Sketchpad: Spatial reasoning
    - Episodic Buffer: Information integration
    """
    if not text_analyses:
        return 78.0
    
    scores = []
    
    for i in range(len(text_analyses)):
        text = text_analyses[i]
        audio = audio_features[i] if i < len(audio_features) else {}
        
        if isinstance(text, dict) and 'data' in text:
            text = text['data']
        if isinstance(audio, dict) and 'data' in audio:
            audio = audio['data']
        
        # SRK Level Assessment: depth indicates knowledge-based reasoning (35% weight)
        depth = text.get('depth', 70)
        srk_score = depth * 0.35
        
        # Working Memory - Coherence indicates episodic buffer integration (25% weight)
        coherence = text.get('coherence', 70) * 0.25
        
        # Central Executive - Audio confidence indicates attentional control (25% weight)
        from app.services.audio_analyzer import calculate_confidence_from_audio
        audio_confidence = calculate_confidence_from_audio(audio) * 100 * 0.25
        
        # Phonological Loop - Speaking rate consistency indicates verbal WM capacity (15% weight)
        speaking_rate = audio.get('speaking_rate', 3.0)
        # Optimal rate 2.5-4.5 words/sec, deviation indicates WM strain
        phonological_score = max(0, (1.0 - abs(speaking_rate - 3.5) / 3.5)) * 100 * 0.15
        
        response_score = srk_score + coherence + audio_confidence + phonological_score
        scores.append(response_score)
    
    final_score = sum(scores) / len(scores) if scores else 78.0
    return round(max(70, final_score), 1)


def calculate_critical_thinking_score(text_analyses: list, audio_features: list) -> float:
    """
    Calculate critical thinking using Rasmussen's Rule-Based Behavior (RBB) assessment.
    
    RBB focuses on:
    - Correct pattern recognition (relevance)
    - Appropriate rule application (clarity)
    - Response deliberation time (pauses indicate deeper processing)
    """
    if not text_analyses:
        return 78.0
    
    scores = []
    
    for i in range(len(text_analyses)):
        text = text_analyses[i]
        audio = audio_features[i] if i < len(audio_features) else {}
        
        if isinstance(text, dict) and 'data' in text:
            text = text['data']
        if isinstance(audio, dict) and 'data' in audio:
            audio = audio['data']
        
        # Rule-Based: Relevance indicates correct pattern recognition (35% weight)
        relevance = text.get('relevance', 70) * 0.35
        
        # Rule-Based: Clarity indicates appropriate rule application (30% weight)
        clarity = text.get('clarity', 70) * 0.30
        
        # Deliberation Quality: Voice quality indicates thoughtful processing (20% weight)
        voice_quality = audio.get('voice_quality', 0.7) * 100 * 0.20
        
        # Cognitive Load: Pauses indicate reflection vs impulsivity (15% weight)
        # More pauses (up to optimal) = better critical thinking
        pause_ratio = audio.get('pause_ratio', 0.15)
        # Optimal pause ratio 0.10-0.20 for thoughtful responses
        if 0.10 <= pause_ratio <= 0.20:
            pause_score = 100 * 0.15
        else:
            pause_score = max(0, (1.0 - abs(pause_ratio - 0.15) / 0.15)) * 100 * 0.15
        
        response_score = relevance + clarity + voice_quality + pause_score
        scores.append(response_score)
    
    final_score = sum(scores) / len(scores) if scores else 78.0
    return round(max(70, final_score), 1)


def calculate_adaptability_score(audio_features: list, video_emotions: list, text_analyses: list) -> float:
    """
    Calculate adaptability using Wickens' Multiple Resource Theory (MRT).
    
    MRT assesses multimodal integration across:
    - Processing Stages: Perception (visual/audio input) → Response (verbal output)
    - Perceptual Modalities: Auditory (voice) + Visual (facial expressions)
    - Processing Codes: Verbal (speech) + Spatial (body language)
    - Resource Management: How well user coordinates multiple channels simultaneously
    
    High adaptability = effective resource allocation without interference
    """
    if not audio_features and not video_emotions:
        return 78.0
    
    scores = []
    
    for i in range(max(len(audio_features), len(video_emotions), len(text_analyses))):
        audio = audio_features[i] if i < len(audio_features) else {}
        video = video_emotions[i] if i < len(video_emotions) else {}
        text = text_analyses[i] if i < len(text_analyses) else {}
        
        if isinstance(audio, dict) and 'data' in audio:
            audio = audio['data']
        if isinstance(video, dict) and 'data' in video:
            video = video['data']
        if isinstance(text, dict) and 'data' in text:
            text = text['data']
        
        # MRT Auditory Channel: Energy indicates engagement without overload (25% weight)
        energy = audio.get('energy', 0.5) * 100 * 0.25
        
        # MRT Visual Channel: Emotional stability indicates effective visual processing (30% weight)
        from app.services.video_analyzer import calculate_emotional_stability
        stability = calculate_emotional_stability(video) * 100 * 0.30
        
        # MRT Verbal Code: Response coherence indicates verbal resource availability (25% weight)
        quality = text.get('coherence', 70) * 0.25
        
        # MRT Resource Coordination: Low stress indicates successful multimodal integration (20% weight)
        stress_level = audio.get('stress_level', 0.5)
        coordination_score = (1.0 - stress_level) * 100 * 0.20
        
        response_score = energy + stability + quality + coordination_score
        scores.append(response_score)
    
    final_score = sum(scores) / len(scores) if scores else 78.0
    return round(max(70, final_score), 1)


def generate_recommendations(scores: Dict) -> list[str]:
    """
    Generate personalized recommendations based on scores
    
    Args:
        scores: Dictionary of cognitive scores
        
    Returns:
        List of recommendation strings
    """
    recommendations = []
    
    # Find areas needing improvement
    domains = {
        "analytical_reasoning": "analytical thinking and problem-solving skills",
        "critical_thinking": "critical thinking and pattern recognition abilities",
        "communication": "communication clarity and articulation",
        "emotional_intelligence": "emotional awareness and regulation",
        "adaptability": "adaptability and flexibility in changing situations"
    }
    
    for domain, description in domains.items():
        score = scores.get(domain, 78)
        if score < 78:
            recommendations.append(
                f"Focus on developing {description} through targeted practice and exercises"
            )
    
    # Add general recommendations
    if scores.get("overall_score", 78) >= 80:
        recommendations.append(
            "Maintain your strong cognitive performance through continuous learning and challenges"
        )
    else:
        recommendations.append(
            "Consider engaging in activities that challenge multiple cognitive domains simultaneously"
        )
    
    # Ensure at least 3 recommendations
    if len(recommendations) < 3:
        recommendations.append(
            "Practice mindfulness and stress management techniques to optimize cognitive function"
        )
        recommendations.append(
            "Engage in regular mental exercises such as puzzles, reading, and strategic games"
        )
    
    return recommendations[:5]  # Return max 5 recommendations
