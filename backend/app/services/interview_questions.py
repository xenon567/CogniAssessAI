"""
Advanced Cognitive Assessment Interview System

Based on cognitive ergonomics frameworks and validated assessment protocols:
- Rasmussen's Skill-Rule-Knowledge (SRK) Framework - Questions 1, 4, 5
- Baddeley's Working Memory Model - Questions 3, 5
- Wickens' Multiple Resource Theory - Question 6
- Gestalt Principles (Communication) - Questions 2, 4
- Emotional Intelligence Assessment - Questions 2, 3
- TSST (Trier Social Stress Test) adaptation - Question 4
"""

from typing import List, Dict
from enum import Enum

class QuestionType(str, Enum):
    """Question categories based on assessment target"""
    BASELINE = "baseline"
    POSITIVE_EMOTION = "positive_emotion"
    NEGATIVE_EMOTION = "negative_emotion"
    STRESS_COGNITIVE = "stress_cognitive"
    COGNITIVE_LOAD = "cognitive_load"
    ADAPTABILITY = "adaptability"

class InterviewQuestion:
    """Structured interview question with metadata"""
    
    def __init__(
        self,
        id: str,
        order: int,
        question_type: QuestionType,
        text: str,
        instruction: str,
        purpose: str,
        expected_markers: List[str],
        time_limit: int = 120  # seconds
    ):
        self.id = id
        self.order = order
        self.question_type = question_type
        self.text = text
        self.instruction = instruction
        self.purpose = purpose
        self.expected_markers = expected_markers
        self.time_limit = time_limit
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for API response"""
        return {
            "id": self.id,
            "order": self.order,
            "type": self.question_type,
            "text": self.text,
            "instruction": self.instruction,
            "purpose": self.purpose,
            "expected_markers": self.expected_markers,
            "time_limit": self.time_limit
        }


# THE 6 STRUCTURED QUESTIONS - SIMPLIFIED & EMOTIONALLY ENGAGING
INTERVIEW_QUESTIONS = [
    InterviewQuestion(
        id="q1_srk_skill",
        order=1,
        question_type=QuestionType.BASELINE,
        text="Tell me about your typical morning. What's the first thing you do, and what happens next?",
        instruction="Assess Skill-Based Behavior (SRK Framework) - natural routine description. Warm, conversational tone.",
        purpose="Establish baseline and assess automated behavioral patterns (Rasmussen's Skill-Based Behavior)",
        expected_markers=[
            "automatic vs. deliberate action distinction",
            "procedural memory indicators",
            "minimal cognitive load on routine tasks",
            "baseline vocal patterns",
            "conversational fluency"
        ],
        time_limit=60
    ),
    
    InterviewQuestion(
        id="q2_gestalt_communication",
        order=2,
        question_type=QuestionType.POSITIVE_EMOTION,
        text="Think of someone you deeply respect or admire. Describe what makes them special in a way that paints a clear picture.",
        instruction="Assess Gestalt Principles - clarity, organization, emotional expression. Listen for structured thinking.",
        purpose="Evaluate communication using Gestalt Principles: clear main ideas, logical flow, and complete expression with positive emotion",
        expected_markers=[
            "logical idea organization (proximity/continuity)",
            "clear main points vs supporting details (figure-ground)",
            "complete thought units (closure)",
            "coherent flow",
            "positive emotional expression"
        ],
        time_limit=75
    ),
    
    InterviewQuestion(
        id="q3_working_memory",
        order=3,
        question_type=QuestionType.NEGATIVE_EMOTION,
        text="Recall a time when you felt overwhelmed by too many things happening at once. What were you juggling, and how did you handle it?",
        instruction="Assess Baddeley's Working Memory - how they organize multiple demands. Empathetic tone, allow emotional processing.",
        purpose="Evaluate Working Memory Model: central executive (managing multiple tasks), episodic buffer (integrating experience), emotional regulation under cognitive load",
        expected_markers=[
            "chunking strategy (central executive)",
            "logical grouping (episodic buffer)",
            "task prioritization",
            "emotional regulation",
            "stress response patterns"
        ],
        time_limit=90
    ),
    
    InterviewQuestion(
        id="q4_srk_rule_based",
        order=4,
        question_type=QuestionType.STRESS_COGNITIVE,
        text="Quick decision: Your phone battery is at 5% and you need it for an important call in one hour. You can charge it now but stay where you are, or head to your destination and hope to find a charger there. What do you do and why?",
        instruction="Assess Rule-Based Behavior (SRK Framework) - quick pattern recognition under pressure. Slightly urgent tone.",
        purpose="Evaluate Rasmussen's Rule-Based Behavior: rapid pattern recognition and applying decision rules under time pressure",
        expected_markers=[
            "rule-based decision pattern",
            "pattern recognition ability",
            "risk-benefit analysis",
            "prior experience application",
            "quick decision-making under stress"
        ],
        time_limit=60
    ),
    
    InterviewQuestion(
        id="q5_srk_knowledge_based",
        order=5,
        question_type=QuestionType.COGNITIVE_LOAD,
        text="Imagine you're teaching someone to swim, but they're terrified of water. You've never taught anyone before and there's no manual. How would you approach this from scratch?",
        instruction="Assess Knowledge-Based Behavior (SRK Framework) - novel problem solving from first principles with empathy component.",
        purpose="Evaluate Rasmussen's Knowledge-Based Behavior: reasoning from first principles in novel situations requiring creativity and emotional awareness",
        expected_markers=[
            "first principles reasoning",
            "creative problem solving",
            "novel solution generation",
            "empathy indicators",
            "analytical thinking",
            "systematic approach"
        ],
        time_limit=90
    ),
    
    InterviewQuestion(
        id="q6_multiple_resource_theory",
        order=6,
        question_type=QuestionType.ADAPTABILITY,
        text="Think about a hectic moment when you were cooking dinner while helping someone with homework and answering work messages. How did you balance all of that? What made it hard, what made it easier?",
        instruction="Assess Wickens' Multiple Resource Theory - multimodal integration in relatable scenario. Supportive tone.",
        purpose="Evaluate Wickens' Multiple Resource Theory: managing visual, auditory, and verbal channels simultaneously, resource allocation under real-world pressure",
        expected_markers=[
            "multimodal channel awareness",
            "task interference recognition",
            "resource allocation strategy",
            "practical adaptation",
            "stress management",
            "coordination of multiple demands"
        ],
        time_limit=75
    )
]


def get_all_questions() -> List[Dict]:
    """
    Get all interview questions in order
    
    Returns:
        List of question dictionaries
    """
    return [q.to_dict() for q in INTERVIEW_QUESTIONS]


def get_question_by_id(question_id: str) -> Dict:
    """
    Get specific question by ID
    
    Args:
        question_id: Question identifier
        
    Returns:
        Question dictionary or None
    """
    for q in INTERVIEW_QUESTIONS:
        if q.id == question_id:
            return q.to_dict()
    return None


def get_question_by_order(order: int) -> Dict:
    """
    Get question by order number (1-6)
    
    Args:
        order: Question order (1-6)
        
    Returns:
        Question dictionary or None
    """
    if 1 <= order <= 6:
        return INTERVIEW_QUESTIONS[order - 1].to_dict()
    return None


def get_acknowledgment(order: int) -> str:
    """
    Get appropriate acknowledgment after user response
    
    Args:
        order: Question order that was just answered
        
    Returns:
        Acknowledgment text
    """
    acknowledgments = {
        1: "Thank you for sharing that.",
        2: "That's wonderful. I appreciate you opening up.",
        3: "I can understand how that felt. Thank you for being honest.",
        4: "That makes sense. Good thinking under pressure.",
        5: "That's a really thoughtful approach. Thank you.",
        6: "I can relate to that. Thanks for sharing your experience."
    }
    return acknowledgments.get(order, "Thank you for your response.")


def get_session_end_message() -> str:
    """
    Get closing message after all questions completed
    
    Returns:
        Session end message
    """
    return "Thank you for sharing your responses. This concludes the assessment."


def get_interview_metadata() -> Dict:
    """
    Get metadata about the interview structure
    
    Returns:
        Interview metadata dictionary
    """
    return {
        "total_questions": len(INTERVIEW_QUESTIONS),
        "total_duration_estimate": sum(q.time_limit for q in INTERVIEW_QUESTIONS),  # ~450 seconds (~7.5 minutes)
        "question_types": list(set(q.question_type for q in INTERVIEW_QUESTIONS)),
        "assessment_domains": [
            "Analytical Reasoning (SRK Framework + Working Memory)",
            "Critical Thinking (Rule-Based Behavior)",
            "Communication (Gestalt Principles)",
            "Emotional Intelligence (Affective Processing)",
            "Adaptability (Multiple Resource Theory)"
        ],
        "frameworks": [
            "Rasmussen's Skill-Rule-Knowledge (SRK) Framework - Questions 1, 4, 5",
            "Baddeley's Working Memory Model - Question 3",
            "Wickens' Multiple Resource Theory - Question 6",
            "Gestalt Principles of Perception - Question 2",
            "Cognitive Ergonomics - All questions"
        ],
        "cognitive_load_progression": "Baseline (Q1) → Light (Q2) → Medium (Q3, Q4) → Moderate (Q5, Q6)",
        "assessment_depth": "Emotionally-engaging, scientifically-grounded cognitive assessment using validated frameworks, simplified for natural conversation"
    }
