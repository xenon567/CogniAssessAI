// Cognitive assessment types
export interface CognitiveQuestion {
  id: string
  question: string
  domain: CognitiveDomain
  expectedDuration: number // in seconds
  difficulty: 'easy' | 'medium' | 'hard'
  purpose?: string // Purpose of the question for assessment
  instruction?: string // Instruction for interviewer delivery
}

export type CognitiveDomain =
  | 'baseline'
  | 'analytical_reasoning'
  | 'critical_thinking'
  | 'communication'
  | 'emotional_intelligence'
  | 'adaptability'

export interface AssessmentResponse {
  questionId: string
  audioBlob: Blob
  videoBlob: Blob
  transcript: string
  duration: number
  timestamp: number
}

export interface CognitiveScore {
  analytical_reasoning: number
  critical_thinking: number
  communication: number
  emotional_intelligence: number
  adaptability: number
  overall_score: number
}

export interface EmotionData {
  timestamp: number
  emotions: {
    neutral: number
    happy: number
    sad: number
    angry: number
    fearful: number
    disgusted: number
    surprised: number
  }
  dominantEmotion: string
}

export interface AudioFeatures {
  pitch_mean: number
  pitch_std: number
  energy: number
  speaking_rate: number
  pause_ratio: number
  voice_quality: number
}

export interface AssessmentReport {
  sessionId: string
  userId?: string
  timestamp: number
  scores: CognitiveScore
  emotions: EmotionData[]
  audioFeatures: AudioFeatures
  qualitativeFeedback: string
  overallState: string
  recommendations: string[]
}

export interface SessionData {
  sessionId: string
  userId?: string
  startTime: number
  responses: AssessmentResponse[]
  currentQuestionIndex: number
  isComplete: boolean
}
