"use client";

import React, { useEffect, useState, useCallback } from 'react';
import { Volume2, VolumeX, RotateCcw, Pause, Play } from 'lucide-react';

interface VoiceInterviewerProps {
  text: string;
  questionType?: 'baseline' | 'positive' | 'negative' | 'stress' | 'cognitive' | 'adaptability';
  autoPlay?: boolean;
  onSpeakingStart?: () => void;
  onSpeakingEnd?: () => void;
}

export default function VoiceInterviewer({
  text,
  questionType = 'baseline',
  autoPlay = true,
  onSpeakingStart,
  onSpeakingEnd
}: VoiceInterviewerProps) {
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [isPaused, setIsPaused] = useState(false);
  const [isMuted, setIsMuted] = useState(false);
  const [voices, setVoices] = useState<SpeechSynthesisVoice[]>([]);
  const [selectedVoice, setSelectedVoice] = useState<SpeechSynthesisVoice | null>(null);
  const [volume, setVolume] = useState(1.0);
  const [isSupported, setIsSupported] = useState(true);

  // Load available voices
  useEffect(() => {
    if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
      const loadVoices = () => {
        const availableVoices = window.speechSynthesis.getVoices();
        setVoices(availableVoices);

        // Select best voice based on question type
        const preferredVoice = selectVoiceForQuestionType(availableVoices, questionType);
        setSelectedVoice(preferredVoice);
      };

      loadVoices();
      window.speechSynthesis.onvoiceschanged = loadVoices;
    } else {
      setIsSupported(false);
    }
  }, [questionType]);

  // Voice selection logic based on question type
  const selectVoiceForQuestionType = (
    availableVoices: SpeechSynthesisVoice[],
    type: string
  ): SpeechSynthesisVoice | null => {
    if (availableVoices.length === 0) return null;

    // Prefer English voices
    const englishVoices = availableVoices.filter(v => v.lang.startsWith('en'));
    
    // Voice preferences by question type
    const preferences = {
      baseline: { gender: 'female', keywords: ['natural', 'friendly', 'default'] },
      positive: { gender: 'female', keywords: ['cheerful', 'happy', 'bright'] },
      negative: { gender: 'female', keywords: ['empathetic', 'soft', 'calm'] },
      stress: { gender: 'male', keywords: ['clear', 'professional', 'default'] },
      cognitive: { gender: 'male', keywords: ['professional', 'clear', 'default'] },
      adaptability: { gender: 'female', keywords: ['natural', 'friendly', 'default'] }
    };

    const pref = preferences[type as keyof typeof preferences] || preferences.baseline;

    // Try to find a voice matching preferences
    let voice = englishVoices.find(v => 
      v.name.toLowerCase().includes(pref.gender) &&
      pref.keywords.some(kw => v.name.toLowerCase().includes(kw))
    );

    // Fallback to any English voice with gender preference
    if (!voice) {
      voice = englishVoices.find(v => v.name.toLowerCase().includes(pref.gender));
    }

    // Final fallback to first English voice or first available voice
    return voice || englishVoices[0] || availableVoices[0];
  };

  // Get speech settings based on question type
  const getSpeechSettings = (type: string) => {
    const settings = {
      baseline: { rate: 0.95, pitch: 1.0, volume: 1.0 },
      positive: { rate: 1.0, pitch: 1.2, volume: 1.0 },
      negative: { rate: 0.9, pitch: 0.9, volume: 0.8 },
      stress: { rate: 1.1, pitch: 1.0, volume: 1.0 },
      cognitive: { rate: 0.95, pitch: 1.0, volume: 0.9 },
      adaptability: { rate: 0.95, pitch: 1.0, volume: 0.9 }
    };

    return settings[type as keyof typeof settings] || settings.baseline;
  };

  // Speak the text
  const speak = useCallback(() => {
    if (!isSupported || !text) return;

    // Cancel any ongoing speech
    window.speechSynthesis.cancel();

    const utterance = new SpeechSynthesisUtterance(text);
    const settings = getSpeechSettings(questionType);

    // Apply settings
    utterance.rate = settings.rate;
    utterance.pitch = settings.pitch;
    utterance.volume = isMuted ? 0 : volume * settings.volume;

    if (selectedVoice) {
      utterance.voice = selectedVoice;
    }

    // Event handlers
    utterance.onstart = () => {
      setIsSpeaking(true);
      setIsPaused(false);
      onSpeakingStart?.();
    };

    utterance.onend = () => {
      setIsSpeaking(false);
      setIsPaused(false);
      onSpeakingEnd?.();
    };

    utterance.onerror = (event) => {
      console.error('Speech synthesis error:', event);
      setIsSpeaking(false);
      setIsPaused(false);
    };

    window.speechSynthesis.speak(utterance);
  }, [text, questionType, selectedVoice, volume, isMuted, isSupported, onSpeakingStart, onSpeakingEnd]);

  // Auto-play on mount or text change
  useEffect(() => {
    if (autoPlay && text && selectedVoice) {
      const timer = setTimeout(() => speak(), 300);
      return () => clearTimeout(timer);
    }
  }, [text, selectedVoice, autoPlay, speak]);

  // Pause/Resume
  const togglePause = () => {
    if (isSpeaking) {
      if (isPaused) {
        window.speechSynthesis.resume();
        setIsPaused(false);
      } else {
        window.speechSynthesis.pause();
        setIsPaused(true);
      }
    }
  };

  // Stop speaking
  const stop = () => {
    window.speechSynthesis.cancel();
    setIsSpeaking(false);
    setIsPaused(false);
  };

  // Replay
  const replay = () => {
    stop();
    setTimeout(() => speak(), 100);
  };

  // Toggle mute
  const toggleMute = () => {
    setIsMuted(!isMuted);
    if (isSpeaking) {
      // Restart with new volume
      replay();
    }
  };

  if (!isSupported) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-lg p-4 text-red-700">
        <p className="text-sm">
          ⚠️ Voice interviewer not supported in this browser. Please use Chrome, Edge, or Safari.
        </p>
      </div>
    );
  }

  return (
    <div className="bg-gradient-to-r from-blue-50 to-purple-50 border border-blue-200 rounded-lg p-4 shadow-sm">
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-2">
          <div className={`w-3 h-3 rounded-full ${isSpeaking && !isPaused ? 'bg-green-500 animate-pulse' : 'bg-gray-300'}`} />
          <span className="text-sm font-medium text-gray-700">
            {isSpeaking && !isPaused ? 'Speaking...' : isPaused ? 'Paused' : 'Ready'}
          </span>
        </div>

        <div className="flex items-center gap-2">
          {/* Volume Control */}
          <button
            onClick={toggleMute}
            className="p-2 hover:bg-white rounded-lg transition-colors"
            title={isMuted ? 'Unmute' : 'Mute'}
          >
            {isMuted ? (
              <VolumeX className="w-5 h-5 text-gray-600" />
            ) : (
              <Volume2 className="w-5 h-5 text-gray-600" />
            )}
          </button>

          {/* Volume Slider */}
          <input
            type="range"
            min="0"
            max="1"
            step="0.1"
            value={volume}
            onChange={(e) => setVolume(parseFloat(e.target.value))}
            className="w-20 h-2 bg-gray-300 rounded-lg appearance-none cursor-pointer"
            title="Volume"
          />

          {/* Pause/Resume */}
          {isSpeaking && (
            <button
              onClick={togglePause}
              className="p-2 hover:bg-white rounded-lg transition-colors"
              title={isPaused ? 'Resume' : 'Pause'}
            >
              {isPaused ? (
                <Play className="w-5 h-5 text-gray-600" />
              ) : (
                <Pause className="w-5 h-5 text-gray-600" />
              )}
            </button>
          )}

          {/* Replay */}
          <button
            onClick={replay}
            className="p-2 hover:bg-white rounded-lg transition-colors"
            title="Replay"
            disabled={!text}
          >
            <RotateCcw className="w-5 h-5 text-gray-600" />
          </button>
        </div>
      </div>

      {/* Text Display */}
      <div className="text-sm text-gray-600 bg-white bg-opacity-50 rounded p-3">
        {text || 'No question loaded'}
      </div>

      {/* Voice Selection */}
      <div className="mt-3 flex items-center gap-2">
        <label className="text-xs text-gray-500">Voice:</label>
        <select
          value={selectedVoice?.name || ''}
          onChange={(e) => {
            const voice = voices.find(v => v.name === e.target.value);
            setSelectedVoice(voice || null);
          }}
          className="text-xs bg-white border border-gray-300 rounded px-2 py-1 text-gray-700"
        >
          {voices.filter(v => v.lang.startsWith('en')).map(voice => (
            <option key={voice.name} value={voice.name}>
              {voice.name} ({voice.lang})
            </option>
          ))}
        </select>
      </div>
    </div>
  );
}
