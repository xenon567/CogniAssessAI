'use client'

import { FileText } from 'lucide-react'

interface TranscriptDisplayProps {
  transcript: string
  interimTranscript: string
  isRecording: boolean
}

export default function TranscriptDisplay({
  transcript,
  interimTranscript,
  isRecording,
}: TranscriptDisplayProps) {
  return (
    <div className="bg-white/10 backdrop-blur-lg rounded-xl p-6">
      <h3 className="text-white text-lg font-semibold mb-4 flex items-center gap-2">
        <FileText className="w-5 h-5" />
        Live Transcript
      </h3>

      <div className="bg-slate-800 rounded-lg p-4 min-h-[200px] max-h-[400px] overflow-y-auto">
        {transcript || interimTranscript ? (
          <div className="text-gray-300 space-y-2">
            <p className="leading-relaxed">{transcript}</p>
            {interimTranscript && (
              <p className="text-gray-500 italic">{interimTranscript}</p>
            )}
          </div>
        ) : (
          <div className="flex flex-col items-center justify-center h-[180px] text-gray-500">
            {isRecording ? (
              <>
                <div className="flex items-center gap-2 mb-2">
                  <span className="w-3 h-3 bg-green-400 rounded-full animate-pulse" />
                  <span>Listening...</span>
                </div>
                <p className="text-sm">Start speaking to see your transcript</p>
              </>
            ) : (
              <p className="text-sm">Start recording to begin transcription</p>
            )}
          </div>
        )}
      </div>

      {transcript && (
        <div className="mt-3 text-right text-sm text-gray-400">
          {transcript.split(' ').length} words
        </div>
      )}
    </div>
  )
}
