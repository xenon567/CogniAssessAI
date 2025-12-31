'use client'

import { useState } from 'react'
import { Brain, Mic, Video, Activity } from 'lucide-react'
import Link from 'next/link'
import { motion } from 'framer-motion'

export default function Home() {
  return (
    <main className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900">
      {/* Header */}
      <nav className="container mx-auto px-6 py-8">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <Brain className="w-8 h-8 text-purple-400" />
            <span className="text-2xl font-bold text-white">CogniAssess AI</span>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <div className="container mx-auto px-6 py-20">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8 }}
          className="text-center"
        >
          <h1 className="text-6xl font-bold text-white mb-6">
            AI-Powered Cognitive
            <span className="text-transparent bg-clip-text bg-gradient-to-r from-purple-400 to-pink-600">
              {' '}Assessment
            </span>
          </h1>
          <p className="text-xl text-gray-300 mb-12 max-w-3xl mx-auto">
            Voice + Face + Language–Driven Cognitive and Emotional State Analyzer.
            Evaluate cognitive agility, emotional balance, and communication clarity
            through natural AI conversations.
          </p>

          <Link href="/assessment">
            <motion.button
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              className="bg-gradient-to-r from-purple-500 to-pink-500 text-white px-8 py-4 rounded-full text-lg font-semibold hover:shadow-2xl transition-all duration-300"
            >
              Start Assessment
            </motion.button>
          </Link>
        </motion.div>

        {/* Features Grid */}
        <motion.div
          initial={{ opacity: 0, y: 40 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.3 }}
          className="grid md:grid-cols-3 gap-8 mt-20"
        >
          <FeatureCard
            icon={<Mic className="w-12 h-12" />}
            title="Voice Analysis"
            description="Advanced audio processing to analyze tone, pitch, rhythm, and speech patterns for cognitive insights."
          />
          <FeatureCard
            icon={<Video className="w-12 h-12" />}
            title="Facial Emotion Detection"
            description="Real-time facial expression analysis to understand emotional state and micro-expressions."
          />
          <FeatureCard
            icon={<Activity className="w-12 h-12" />}
            title="Cognitive Scoring"
            description="Multi-dimensional analysis across analytical reasoning, communication, and emotional intelligence."
          />
        </motion.div>

        {/* Cognitive Dimensions */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.8, delay: 0.6 }}
          className="mt-20"
        >
          <h2 className="text-4xl font-bold text-white text-center mb-12">
            Cognitive Dimensions Evaluated
          </h2>
          <div className="grid md:grid-cols-5 gap-6">
            <DimensionCard
              title="Analytical Reasoning"
              color="bg-blue-500"
              description="Logic & Problem Solving"
            />
            <DimensionCard
              title="Critical Thinking"
              color="bg-purple-500"
              description="Pattern Recognition"
            />
            <DimensionCard
              title="Communication"
              color="bg-green-500"
              description="Fluency & Coherence"
            />
            <DimensionCard
              title="Emotional Intelligence"
              color="bg-amber-500"
              description="Composure & Empathy"
            />
            <DimensionCard
              title="Adaptability"
              color="bg-red-500"
              description="Change Response"
            />
          </div>
        </motion.div>
      </div>
    </main>
  )
}

function FeatureCard({
  icon,
  title,
  description,
}: {
  icon: React.ReactNode
  title: string
  description: string
}) {
  return (
    <motion.div
      whileHover={{ scale: 1.05 }}
      className="bg-white/10 backdrop-blur-lg rounded-xl p-8 hover:bg-white/15 transition-all duration-300"
    >
      <div className="text-purple-400 mb-4">{icon}</div>
      <h3 className="text-xl font-semibold text-white mb-3">{title}</h3>
      <p className="text-gray-300">{description}</p>
    </motion.div>
  )
}

function DimensionCard({
  title,
  color,
  description,
}: {
  title: string
  color: string
  description: string
}) {
  return (
    <div className="text-center">
      <div
        className={`${color} rounded-full w-20 h-20 flex items-center justify-center mx-auto mb-4`}
      >
        <span className="text-3xl font-bold text-white">
          {title.charAt(0)}
        </span>
      </div>
      <h4 className="text-white font-semibold mb-2">{title}</h4>
      <p className="text-gray-400 text-sm">{description}</p>
    </div>
  )
}
