'use client'

import { CognitiveQuestion } from '@/types/assessment'
import { DOMAIN_LABELS, DOMAIN_DESCRIPTIONS } from '@/lib/questions'
import { Brain, Clock } from 'lucide-react'

interface QuestionCardProps {
  question: CognitiveQuestion
}

export default function QuestionCard({ question }: QuestionCardProps) {
  const getDifficultyColor = (difficulty: string) => {
    switch (difficulty) {
      case 'easy':
        return 'bg-green-500'
      case 'medium':
        return 'bg-yellow-500'
      case 'hard':
        return 'bg-red-500'
      default:
        return 'bg-gray-500'
    }
  }

  return (
    <div className="bg-white/10 backdrop-blur-lg rounded-xl p-6 space-y-4">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Brain className="w-5 h-5 text-purple-400" />
          <span className="text-purple-300 font-medium">
            {DOMAIN_LABELS[question.domain]}
          </span>
        </div>
        <div className="flex items-center gap-3">
          <span className={`${getDifficultyColor(question.difficulty)} px-3 py-1 rounded-full text-white text-xs font-semibold uppercase`}>
            {question.difficulty}
          </span>
        </div>
      </div>

      <p className="text-gray-400 text-sm">{DOMAIN_DESCRIPTIONS[question.domain]}</p>

      <div className="pt-4 border-t border-white/10">
        <p className="text-white text-lg leading-relaxed">{question.question}</p>
      </div>
    </div>
  )
}
