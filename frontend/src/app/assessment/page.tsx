'use client'

import { useState, useEffect, useRef } from 'react'
import { Camera, Mic, MicOff, VideoOff, ArrowRight, CheckCircle } from 'lucide-react'
import { COGNITIVE_QUESTIONS } from '@/lib/questions'
import { AssessmentResponse, SessionData } from '@/types/assessment'
import { useSpeechRecognition } from '@/hooks/useSpeechRecognition'
import { useMediaRecorder } from '@/hooks/useMediaRecorder'
import QuestionCard from '@/components/QuestionCard'
import VideoPreview from '@/components/VideoPreview'
import TranscriptDisplay from '@/components/TranscriptDisplay'
import { useRouter } from 'next/navigation'

export default function AssessmentPage() {
  const router = useRouter()
  
  // Demographic form state
  const [showDemographicForm, setShowDemographicForm] = useState(true)
  const [name, setName] = useState('')
  const [age, setAge] = useState('')
  const [occupation, setOccupation] = useState('')
  
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0)
  const [responses, setResponses] = useState<AssessmentResponse[]>([])
  const [isRecording, setIsRecording] = useState(false)
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [stream, setStream] = useState<MediaStream | null>(null)
  const [sessionId, setSessionId] = useState<string>('')
  const [recordingStartTime, setRecordingStartTime] = useState<number>(0)
  
  const audioChunksRef = useRef<Blob[]>([])
  const videoChunksRef = useRef<Blob[]>([])
  const audioRecorderRef = useRef<MediaRecorder | null>(null)

  const {
    transcript,
    interimTranscript,
    startListening,
    stopListening,
    resetTranscript,
    isSupported: speechSupported,
  } = useSpeechRecognition()

  const {
    startRecording: startVideoRecording,
    stopRecording: stopVideoRecording,
  } = useMediaRecorder({
    onDataAvailable: (blob) => {
      videoChunksRef.current.push(blob)
    },
  })

  // Handle demographic form submission
  const handleStartAssessment = async () => {
    // Validate inputs
    if (!name.trim()) {
      alert('Please enter your name')
      return
    }
    if (!age || parseInt(age) < 1 || parseInt(age) > 120) {
      alert('Please enter a valid age (1-120)')
      return
    }
    if (!occupation.trim()) {
      alert('Please enter your occupation')
      return
    }

    try {
      // Create session with demographic data
      const response = await fetch('http://localhost:8000/api/session', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          name: name.trim(),
          age: parseInt(age),
          occupation: occupation.trim(),
        }),
      })

      if (!response.ok) {
        throw new Error('Failed to create session')
      }

      const data = await response.json()
      setSessionId(data.session_id)
      setShowDemographicForm(false)
      
      // Initialize media after form submission
      initMedia()
    } catch (error) {
      console.error('Error creating session:', error)
      alert('Failed to start assessment. Please try again.')
    }
  }

  const initMedia = async () => {
    try {
      const mediaStream = await navigator.mediaDevices.getUserMedia({
        video: { width: 1280, height: 720 },
        audio: {
          echoCancellation: true,
          noiseSuppression: true,
          sampleRate: 44100,
        },
      })
      setStream(mediaStream)
    } catch (error) {
      console.error('Error accessing media devices:', error)
      alert('Please allow camera and microphone access to continue with the assessment.')
    }
  }

  // Cleanup media stream on unmount
  useEffect(() => {
    return () => {
      if (stream) {
        stream.getTracks().forEach((track) => track.stop())
      }
    }
  }, [stream])

  const handleStartRecording = async () => {
    if (!stream) return

    setIsRecording(true)
    setRecordingStartTime(Date.now())
    audioChunksRef.current = []
    videoChunksRef.current = []
    
    // Start audio recording
    const audioStream = new MediaStream(stream.getAudioTracks())
    const audioRecorder = new MediaRecorder(audioStream, {
      mimeType: 'audio/webm;codecs=opus'
    })
    
    audioRecorder.ondataavailable = (event) => {
      if (event.data.size > 0) {
        audioChunksRef.current.push(event.data)
      }
    }
    
    audioRecorder.start(1000) // Collect data every second
    audioRecorderRef.current = audioRecorder
    
    resetTranscript()
    startListening()
    await startVideoRecording(stream)
  }

  const handleStopRecording = async () => {
    if (!isRecording) return

    setIsRecording(false)
    stopListening()
    stopVideoRecording()
    
    // Stop audio recording
    if (audioRecorderRef.current && audioRecorderRef.current.state !== 'inactive') {
      audioRecorderRef.current.stop()
    }

    const duration = Date.now() - recordingStartTime

    // Wait a bit for final chunks to be collected
    await new Promise(resolve => setTimeout(resolve, 100))

    const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/webm' })
    const videoBlob = new Blob(videoChunksRef.current, { type: 'video/webm' })

    console.log('Recording stopped:', {
      audioBlobSize: audioBlob.size,
      videoBlobSize: videoBlob.size,
      duration,
      transcriptLength: transcript.length,
    })

    const response: AssessmentResponse = {
      questionId: COGNITIVE_QUESTIONS[currentQuestionIndex].id,
      audioBlob,
      videoBlob,
      transcript: transcript,
      duration,
      timestamp: Date.now(),
    }

    setResponses([...responses, response])
  }

  const handleSubmitResponse = async () => {
    console.log('handleSubmitResponse called:', {
      responsesLength: responses.length,
      currentQuestionIndex,
      hasResponses: responses.length > currentQuestionIndex
    })
    
    if (responses.length <= currentQuestionIndex) {
      alert('No recording found. Please record your response first.')
      return
    }
    
    const response = responses[currentQuestionIndex]
    
    // Validate that we have the necessary data
    if (!response.audioBlob || !response.videoBlob) {
      alert('Recording data is missing. Please try recording again.')
      return
    }
    
    console.log('Submitting response:', {
      session_id: sessionId,
      question_id: response.questionId,
      transcript_length: response.transcript.length,
      duration: response.duration,
      audio_size: response.audioBlob.size,
      video_size: response.videoBlob.size,
    })
    
    const formData = new FormData()
    formData.append('session_id', sessionId)
    formData.append('question_id', response.questionId)
    formData.append('transcript', response.transcript)
    formData.append('duration', response.duration.toString())
    formData.append('audio', response.audioBlob, 'audio.webm')
    formData.append('video', response.videoBlob, 'video.webm')

    try {
      const res = await fetch('http://127.0.0.1:8000/api/analyze', {
        method: 'POST',
        body: formData,
      })

      if (!res.ok) {
        const errorText = await res.text()
        console.error('Server error:', errorText)
        throw new Error(`Failed to submit response: ${res.status}`)
      }

      // Mark as submitted and show next button
      setIsSubmitting(false)
    } catch (error) {
      console.error('Error submitting response:', error)
      alert('Failed to submit response. Please try again.')
    }
  }

  const handleNextQuestion = async () => {
    // Submit the current response before moving to next question
    if (responses.length > currentQuestionIndex) {
      const response = responses[currentQuestionIndex]
      
      if (response.audioBlob && response.videoBlob) {
        setIsSubmitting(true) // Show loading state
        
        const formData = new FormData()
        formData.append('session_id', sessionId)
        formData.append('question_id', response.questionId)
        formData.append('transcript', response.transcript)
        formData.append('duration', response.duration.toString())
        formData.append('audio', response.audioBlob, 'audio.webm')
        formData.append('video', response.videoBlob, 'video.webm')

        try {
          const res = await fetch('http://127.0.0.1:8000/api/analyze', {
            method: 'POST',
            body: formData,
          })

          if (!res.ok) {
            const errorText = await res.text()
            console.error('Server error:', errorText)
            setIsSubmitting(false)
            alert(`Failed to submit response: ${res.status}. Please try again.`)
            return
          }
          
          console.log('Response submitted successfully')
        } catch (error) {
          console.error('Error submitting response:', error)
          setIsSubmitting(false)
          alert('Failed to submit response. Please check your connection and try again.')
          return
        }
      }
    }
    
    // Move to next question or complete assessment
    if (currentQuestionIndex < COGNITIVE_QUESTIONS.length - 1) {
      setCurrentQuestionIndex(currentQuestionIndex + 1)
      setIsSubmitting(false)
      resetTranscript()
    } else {
      // Assessment complete, generate report and navigate to results
      handleCompleteAssessment()
    }
  }

  const handleCompleteAssessment = async () => {
    try {
      setIsSubmitting(true)
      
      // Generate report with timeout
      const controller = new AbortController()
      const timeoutId = setTimeout(() => controller.abort(), 60000) // 60 second timeout
      
      const reportRes = await fetch(`http://127.0.0.1:8000/api/report/${sessionId}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        signal: controller.signal
      })
      
      clearTimeout(timeoutId)

      if (!reportRes.ok) {
        const errorText = await reportRes.text()
        console.error('Report generation failed:', errorText)
        throw new Error(`Failed to generate report: ${reportRes.status}`)
      }

      // Navigate to results page
      router.push(`/results?session=${sessionId}`)
    } catch (error) {
      setIsSubmitting(false)
      console.error('Error completing assessment:', error)
      if (error.name === 'AbortError') {
        alert('Report generation is taking longer than expected. The system is processing your responses. Please wait and try viewing results in a moment.')
      } else {
        alert('Failed to complete assessment. Please try again.')
      }
    }
  }

  const currentQuestion = COGNITIVE_QUESTIONS[currentQuestionIndex]
  const progress = ((currentQuestionIndex + 1) / COGNITIVE_QUESTIONS.length) * 100

  return (
    <main className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900">
      {showDemographicForm ? (
        /* Demographic Information Form */
        <div className="container mx-auto px-6 py-20">
          <div className="max-w-md mx-auto bg-white/10 backdrop-blur-lg rounded-xl p-8">
            <h1 className="text-3xl font-bold text-white mb-6 text-center">
              Before We Begin
            </h1>
            <p className="text-gray-300 mb-8 text-center">
              Please provide some basic information to personalize your assessment
            </p>
            
            <div className="space-y-6">
              {/* Name Input */}
              <div>
                <label htmlFor="name" className="block text-white text-sm font-medium mb-2">
                  Full Name *
                </label>
                <input
                  id="name"
                  type="text"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  placeholder="Enter your full name"
                  className="w-full px-4 py-3 bg-white/20 border border-white/30 rounded-lg text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-purple-500"
                  required
                />
              </div>

              {/* Age Input */}
              <div>
                <label htmlFor="age" className="block text-white text-sm font-medium mb-2">
                  Age *
                </label>
                <input
                  id="age"
                  type="number"
                  value={age}
                  onChange={(e) => setAge(e.target.value)}
                  placeholder="Enter your age"
                  min="1"
                  max="120"
                  className="w-full px-4 py-3 bg-white/20 border border-white/30 rounded-lg text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-purple-500"
                  required
                />
              </div>

              {/* Occupation Input */}
              <div>
                <label htmlFor="occupation" className="block text-white text-sm font-medium mb-2">
                  Occupation *
                </label>
                <input
                  id="occupation"
                  type="text"
                  value={occupation}
                  onChange={(e) => setOccupation(e.target.value)}
                  placeholder="e.g., Software Engineer, Student, Teacher"
                  className="w-full px-4 py-3 bg-white/20 border border-white/30 rounded-lg text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-purple-500"
                  required
                />
              </div>

              {/* Submit Button */}
              <button
                onClick={handleStartAssessment}
                className="w-full bg-gradient-to-r from-purple-500 to-pink-500 text-white px-6 py-4 rounded-lg font-semibold hover:shadow-lg transition-all flex items-center justify-center gap-2"
              >
                <ArrowRight className="w-5 h-5" />
                Start Assessment
              </button>
            </div>
          </div>
        </div>
      ) : (
        /* Assessment Interface */
        <div>
          {/* Header */}
          <div className="container mx-auto px-6 py-6">
            <div className="flex items-center justify-between">
              <h1 className="text-2xl font-bold text-white">Cognitive Assessment</h1>
              <div className="text-white">
                Question {currentQuestionIndex + 1} of {COGNITIVE_QUESTIONS.length}
              </div>
            </div>
            
            {/* Progress Bar */}
            <div className="mt-4 bg-slate-700 rounded-full h-2 overflow-hidden">
              <div
                className="bg-gradient-to-r from-purple-500 to-pink-500 h-full transition-all duration-500"
                style={{ width: `${progress}%` }}
              />
            </div>
          </div>

      {/* Main Content */}
      <div className="container mx-auto px-6 py-8">
        <div className="grid lg:grid-cols-2 gap-8">
          {/* Left Column: Question and Video */}
          <div className="space-y-6">
            <QuestionCard question={currentQuestion} />
            
            <div className="bg-white/10 backdrop-blur-lg rounded-xl p-6">
              <h3 className="text-white text-lg font-semibold mb-4 flex items-center gap-2">
                <Camera className="w-5 h-5" />
                Video Preview
              </h3>
              <VideoPreview stream={stream} isRecording={isRecording} />
            </div>
          </div>

          {/* Right Column: Controls and Transcript */}
          <div className="space-y-6">
            {/* Recording Controls */}
            <div className="bg-white/10 backdrop-blur-lg rounded-xl p-6">
              <h3 className="text-white text-lg font-semibold mb-4">Recording Controls</h3>
              
              <div className="flex flex-col gap-4">
                {!isRecording ? (
                  <button
                    onClick={handleStartRecording}
                    disabled={!stream}
                    className="bg-gradient-to-r from-purple-500 to-pink-500 text-white px-6 py-4 rounded-lg font-semibold hover:shadow-lg transition-all disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
                  >
                    <Mic className="w-5 h-5" />
                    Start Recording Response
                  </button>
                ) : (
                  <button
                    onClick={handleStopRecording}
                    className="bg-red-500 text-white px-6 py-4 rounded-lg font-semibold hover:shadow-lg transition-all flex items-center justify-center gap-2 recording-indicator"
                  >
                    <MicOff className="w-5 h-5" />
                    Stop Recording
                  </button>
                )}

                {!isRecording && responses.length > currentQuestionIndex && (
                  <button
                    onClick={handleNextQuestion}
                    disabled={isSubmitting}
                    className="bg-green-500 text-white px-6 py-4 rounded-lg font-semibold hover:shadow-lg transition-all flex items-center justify-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    {isSubmitting ? (
                      <>
                        <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white"></div>
                        Analyzing...
                      </>
                    ) : currentQuestionIndex < COGNITIVE_QUESTIONS.length - 1 ? (
                      <>
                        Next Question
                        <ArrowRight className="w-5 h-5" />
                      </>
                    ) : (
                      <>
                        Complete Assessment
                        <CheckCircle className="w-5 h-5" />
                      </>
                    )}
                  </button>
                )}
              </div>

              {!speechSupported && (
                <p className="text-yellow-400 text-sm mt-4">
                  ⚠️ Speech recognition is not supported in your browser. Transcription will be unavailable.
                </p>
              )}
            </div>

            {/* Transcript Display */}
            <TranscriptDisplay
              transcript={transcript}
              interimTranscript={interimTranscript}
              isRecording={isRecording}
            />

            {/* Session Info */}
            <div className="bg-white/10 backdrop-blur-lg rounded-xl p-4">
              <div className="text-gray-300 text-sm space-y-1">
                <div>Session ID: {sessionId}</div>
                <div>Responses Recorded: {responses.length}</div>
                {isRecording && (
                  <div className="text-green-400 flex items-center gap-2">
                    <span className="w-2 h-2 bg-green-400 rounded-full animate-pulse" />
                    Recording in progress...
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
          </div>
        </div>
      )}
    </main>
  )
}
