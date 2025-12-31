import { CognitiveQuestion } from '@/types/assessment'

/**
 * Structured 6-Question Cognitive Assessment System
 * 
 * Based on cognitive ergonomics frameworks:
 * - Rasmussen's Skill-Rule-Knowledge (SRK) Framework
 * - Baddeley's Working Memory Model
 * - Wickens' Multiple Resource Theory (MRT)
 * - Gestalt Principles of Perception
 * 
 * Questions designed to be simple, emotionally engaging, and relatable
 * while targeting specific cognitive mechanisms.
 */
export const COGNITIVE_QUESTIONS: CognitiveQuestion[] = [
  {
    id: 'q1_baseline',
    question: "Tell me about your typical morning. What's the first thing you do, and what happens next?",
    domain: 'analytical_reasoning',
    expectedDuration: 60,
    difficulty: 'easy',
    purpose: 'Assess skill-based behavior and routine sequencing (Rasmussen SRK Framework)',
    instruction: 'Natural baseline conversation. Assess automated routines and procedural memory.'
  },
  {
    id: 'q2_positive',
    question: 'Think of someone you deeply respect or admire. Describe what makes them special in a way that paints a clear picture.',
    domain: 'communication',
    expectedDuration: 75,
    difficulty: 'easy',
    purpose: 'Trigger positive emotion (admiration/respect) and assess Gestalt communication principles',
    instruction: 'Encourage structured explanation. Assess logical organization and clarity.'
  },
  {
    id: 'q3_negative',
    question: 'Recall a time when you felt overwhelmed by too many things happening at once. What were you juggling, and how did you handle it?',
    domain: 'analytical_reasoning',
    expectedDuration: 90,
    difficulty: 'medium',
    purpose: 'Trigger negative emotion (overwhelm/stress) and assess working memory capacity (Baddeley)',
    instruction: 'Empathetic tone. Assess central executive control and information integration.'
  },
  {
    id: 'q4_stress',
    question: "Quick decision: Your phone battery is at 5% and you need it for an important call in one hour. You can charge it now but stay where you are, or head to your destination and hope to find a charger there. What do you do and why?",
    domain: 'critical_thinking',
    expectedDuration: 60,
    difficulty: 'medium',
    purpose: 'Trigger urgency/mild anxiety and assess rule-based behavior (Rasmussen SRK)',
    instruction: 'Deliver with slight urgency. Assess pattern recognition and rule application.'
  },
  {
    id: 'q5_cognitive',
    question: "Imagine you're teaching someone to swim, but they're terrified of water. You've never taught anyone before and there's no manual. How would you approach this from scratch?",
    domain: 'analytical_reasoning',
    expectedDuration: 90,
    difficulty: 'hard',
    purpose: 'Trigger empathy/creativity and assess knowledge-based behavior from first principles (Rasmussen SRK)',
    instruction: 'Assess novel problem-solving and first-principles reasoning.'
  },
  {
    id: 'q6_adaptability',
    question: 'Think about a hectic moment when you were cooking dinner while helping someone with homework and answering work messages. How did you balance all of that? What made it hard, what made it easier?',
    domain: 'adaptability',
    expectedDuration: 75,
    difficulty: 'medium',
    purpose: 'Trigger relatable stress and assess multimodal resource coordination (Wickens MRT)',
    instruction: 'Assess resource coordination across auditory/visual channels and verbal/spatial processing.'
  },
]

export const DOMAIN_LABELS: Record<string, string> = {
  baseline: 'Baseline',
  analytical_reasoning: 'Analytical Reasoning',
  critical_thinking: 'Critical Thinking',
  communication: 'Communication',
  emotional_intelligence: 'Emotional Intelligence',
  adaptability: 'Adaptability',
}

export const DOMAIN_DESCRIPTIONS: Record<string, string> = {
  baseline: 'Neutral baseline for facial and vocal patterns',
  analytical_reasoning: 'Logic, problem-solving, and structured thinking',
  critical_thinking: 'Depth of reasoning and pattern recognition',
  communication: 'Fluency, articulation, and coherence',
  emotional_intelligence: 'Calmness, empathy, and composure',
  adaptability: 'Response to change and hypothetical scenarios',
}

export const DOMAIN_COLORS: Record<string, string> = {
  baseline: '#94a3b8',
  analytical_reasoning: '#3b82f6',
  critical_thinking: '#8b5cf6',
  communication: '#10b981',
  emotional_intelligence: '#f59e0b',
  adaptability: '#ef4444',
}

// Question acknowledgments after user responds
export const ACKNOWLEDGMENTS: Record<string, string> = {
  'q1_baseline': 'Thank you for sharing that.',
  'q2_positive': "That's a wonderful description. Thank you.",
  'q3_negative': 'I appreciate you sharing that experience with me.',
  'q4_stress': 'Good thinking. Thank you.',
  'q5_cognitive': "That's a thoughtful approach. Thank you.",
  'q6_adaptability': 'Thank you for describing that.',
}

export const SESSION_END_MESSAGE = 'Thank you for sharing your responses. This concludes the assessment.'
