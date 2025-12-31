'use client'

import { useEffect, useRef } from 'react'
import { Video, VideoOff } from 'lucide-react'

interface VideoPreviewProps {
  stream: MediaStream | null
  isRecording: boolean
}

export default function VideoPreview({ stream, isRecording }: VideoPreviewProps) {
  const videoRef = useRef<HTMLVideoElement>(null)

  useEffect(() => {
    if (videoRef.current && stream) {
      videoRef.current.srcObject = stream
    }
  }, [stream])

  return (
    <div className="relative aspect-video bg-slate-800 rounded-lg overflow-hidden">
      {stream ? (
        <>
          <video
            ref={videoRef}
            autoPlay
            muted
            playsInline
            className="w-full h-full object-cover"
          />
          {isRecording && (
            <div className="absolute top-4 right-4 flex items-center gap-2 bg-red-500 px-3 py-1 rounded-full">
              <span className="w-2 h-2 bg-white rounded-full animate-pulse" />
              <span className="text-white text-sm font-semibold">REC</span>
            </div>
          )}
          <div className="absolute bottom-4 left-4 bg-black/50 backdrop-blur-sm px-3 py-1 rounded-full">
            <span className="text-white text-sm">Camera Active</span>
          </div>
        </>
      ) : (
        <div className="flex flex-col items-center justify-center h-full text-gray-400">
          <VideoOff className="w-12 h-12 mb-2" />
          <p className="text-sm">Camera not available</p>
        </div>
      )}
    </div>
  )
}
