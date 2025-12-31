'use client'

import { useEffect, useState, Suspense } from 'react'
import { useSearchParams, useRouter } from 'next/navigation'
import { Radar, RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, ResponsiveContainer } from 'recharts'
import { Brain, Download, Home, TrendingUp } from 'lucide-react'
import { CognitiveScore, AssessmentReport } from '@/types/assessment'
import { DOMAIN_LABELS } from '@/lib/questions'
import Link from 'next/link'

function ResultsContent() {
  const searchParams = useSearchParams()
  const router = useRouter()
  const sessionId = searchParams.get('session')
  const [report, setReport] = useState<AssessmentReport | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const fetchReport = async () => {
      if (!sessionId) {
        setLoading(false)
        return
      }

      try {
        const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
        const response = await fetch(`${API_URL}/api/results/${sessionId}`)
        
        if (!response.ok) {
          throw new Error('Failed to fetch results')
        }
        
        const data = await response.json()
        
        // Transform backend data to frontend format
        const reportData: AssessmentReport = {
          sessionId: data.session_id || sessionId,
          timestamp: Date.now(),
          scores: {
            analytical_reasoning: data.cognitive_scores?.analytical_reasoning || 0,
            critical_thinking: data.cognitive_scores?.critical_thinking || 0,
            communication: data.cognitive_scores?.communication || 0,
            emotional_intelligence: data.cognitive_scores?.emotional_intelligence || 0,
            adaptability: data.cognitive_scores?.adaptability || 0,
            overall_score: data.cognitive_scores?.overall_score || 0,
          },
          emotions: data.emotions || [],
          audioFeatures: data.audio_features || {
            pitch_mean: 0,
            pitch_std: 0,
            energy: 0,
            speaking_rate: 0,
            pause_ratio: 0,
            voice_quality: 0,
          },
          qualitativeFeedback: data.cognitive_scores?.qualitative_feedback || 'Assessment completed.',
          overallState: data.cognitive_scores?.overall_state || 'Assessment Complete',
          recommendations: data.cognitive_scores?.recommendations || [],
        }
        
        setReport(reportData)
      } catch (error) {
        console.error('Error fetching results:', error)
        // Keep loading false but report null to show error state
      } finally {
        setLoading(false)
      }
    }

    fetchReport()
  }, [sessionId])

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900">
        <Brain className="w-16 h-16 text-purple-400 animate-pulse mb-4" />
        <p className="text-white text-xl">Analyzing your cognitive performance...</p>
        <p className="text-gray-400 mt-2">This may take a few moments</p>
      </div>
    )
  }

  if (!report) {
    return (
      <div className="flex flex-col items-center justify-center min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900">
        <p className="text-white text-xl">No assessment data found</p>
        <Link href="/assessment">
          <button className="mt-4 bg-purple-500 text-white px-6 py-3 rounded-lg">
            Start New Assessment
          </button>
        </Link>
      </div>
    )
  }

  const radarData = [
    {
      domain: 'Analytical',
      score: report.scores.analytical_reasoning,
      fullMark: 100,
    },
    {
      domain: 'Critical',
      score: report.scores.critical_thinking,
      fullMark: 100,
    },
    {
      domain: 'Communication',
      score: report.scores.communication,
      fullMark: 100,
    },
    {
      domain: 'Emotional',
      score: report.scores.emotional_intelligence,
      fullMark: 100,
    },
    {
      domain: 'Adaptability',
      score: report.scores.adaptability,
      fullMark: 100,
    },
  ]

  return (
    <main className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900">
      {/* Header */}
      <nav className="container mx-auto px-6 py-8">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <Brain className="w-8 h-8 text-purple-400" />
            <span className="text-2xl font-bold text-white">CogniAssess AI</span>
          </div>
          <Link href="/">
            <button className="flex items-center gap-2 bg-white/10 backdrop-blur-lg text-white px-4 py-2 rounded-lg hover:bg-white/20 transition-all">
              <Home className="w-4 h-4" />
              Home
            </button>
          </Link>
        </div>
      </nav>

      {/* Main Content */}
      <div className="container mx-auto px-6 py-8">
        <div className="text-center mb-12">
          <h1 className="text-5xl font-bold text-white mb-4">Assessment Complete!</h1>
          <p className="text-xl text-gray-300">Here's your comprehensive cognitive profile</p>
        </div>

        {/* Overall Score Card */}
        <div className="bg-gradient-to-r from-purple-500 to-pink-500 rounded-2xl p-8 mb-8 text-center">
          <p className="text-white/80 text-lg mb-2">Overall Cognitive Score</p>
          <p className="text-7xl font-bold text-white mb-2">{Number(report.scores.overall_score).toFixed(2)}</p>
          <p className="text-2xl text-white/90">{report.overallState}</p>
        </div>

        <div className="grid lg:grid-cols-2 gap-8 mb-8">
          {/* Radar Chart */}
          <div className="bg-white/10 backdrop-blur-lg rounded-xl p-6">
            <h2 className="text-2xl font-bold text-white mb-6 flex items-center gap-2">
              <TrendingUp className="w-6 h-6" />
              Cognitive Dimensions
            </h2>
            <ResponsiveContainer width="100%" height={400}>
              <RadarChart data={radarData}>
                <PolarGrid stroke="#ffffff30" />
                <PolarAngleAxis dataKey="domain" tick={{ fill: '#fff', fontSize: 14 }} />
                <PolarRadiusAxis angle={90} domain={[0, 100]} tick={{ fill: '#fff' }} />
                <Radar
                  name="Score"
                  dataKey="score"
                  stroke="#a855f7"
                  fill="#a855f7"
                  fillOpacity={0.6}
                />
              </RadarChart>
            </ResponsiveContainer>
          </div>

          {/* Score Breakdown */}
          <div className="bg-white/10 backdrop-blur-lg rounded-xl p-6">
            <h2 className="text-2xl font-bold text-white mb-6">Score Breakdown</h2>
            <div className="space-y-4">
              {Object.entries(report.scores).map(
                ([key, value]) =>
                  key !== 'overall_score' && (
                    <ScoreBar
                      key={key}
                      label={DOMAIN_LABELS[key] || key}
                      score={value}
                    />
                  )
              )}
            </div>
          </div>
        </div>

        {/* Qualitative Feedback */}
        <div className="bg-white/10 backdrop-blur-lg rounded-xl p-8 mb-8">
          <h2 className="text-2xl font-bold text-white mb-4">Analysis</h2>
          <p className="text-gray-300 leading-relaxed text-lg">{report.qualitativeFeedback}</p>
        </div>

        {/* Recommendations */}
        <div className="bg-white/10 backdrop-blur-lg rounded-xl p-8 mb-8">
          <h2 className="text-2xl font-bold text-white mb-4">Recommendations</h2>
          <ul className="space-y-3">
            {report.recommendations.map((rec, index) => (
              <li key={index} className="text-gray-300 flex items-start gap-3">
                <span className="text-purple-400 font-bold">{index + 1}.</span>
                <span className="leading-relaxed">{rec}</span>
              </li>
            ))}
          </ul>
        </div>

        {/* Actions */}
        <div className="flex justify-center gap-4">
          <Link href="/assessment">
            <button className="bg-purple-500 text-white px-8 py-4 rounded-lg font-semibold hover:shadow-lg transition-all flex items-center gap-2">
              Take Another Assessment
            </button>
          </Link>
          <button 
            onClick={async () => {
              const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
              try {
                // Check if report is available first
                const checkResponse = await fetch(`${API_URL}/api/report/${sessionId}/pdf`)
                if (checkResponse.ok) {
                  window.open(`${API_URL}/api/report/${sessionId}/pdf`, '_blank')
                } else {
                  const errorData = await checkResponse.json()
                  alert(errorData.detail || 'Report not available. Please complete the assessment first.')
                }
              } catch (error) {
                console.error('PDF download error:', error)
                alert('Unable to download report. Please complete the assessment first.')
              }
            }}
            className="bg-white/10 backdrop-blur-lg text-white px-8 py-4 rounded-lg font-semibold hover:bg-white/20 transition-all flex items-center gap-2"
          >
            <Download className="w-5 h-5" />
            Download PDF Report
          </button>
        </div>
      </div>
    </main>
  )
}

function ScoreBar({ label, score }: { label: string; score: number }) {
  const getColorClass = (score: number) => {
    if (score >= 80) return 'bg-green-500'
    if (score >= 60) return 'bg-yellow-500'
    return 'bg-red-500'
  }

  return (
    <div>
      <div className="flex justify-between mb-2">
        <span className="text-white font-medium">{label}</span>
        <span className="text-white font-bold">{Number(score).toFixed(2)}/100</span>
      </div>
      <div className="bg-slate-700 rounded-full h-3 overflow-hidden">
        <div
          className={`${getColorClass(score)} h-full transition-all duration-1000 ease-out`}
          style={{ width: `${score}%` }}
        />
      </div>
    </div>
  )
}

export default function ResultsPage() {
  return (
    <Suspense fallback={
      <div className="flex items-center justify-center min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900">
        <Brain className="w-16 h-16 text-purple-400 animate-pulse" />
      </div>
    }>
      <ResultsContent />
    </Suspense>
  )
}
