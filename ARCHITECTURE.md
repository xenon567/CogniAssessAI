# 🏗️ System Architecture

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER BROWSER                            │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │              Next.js Frontend (Port 3000)                  │ │
│  │                                                            │ │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐                │ │
│  │  │   Home   │  │Assessment│  │ Results  │                │ │
│  │  │   Page   │→ │   Page   │→ │   Page   │                │ │
│  │  └──────────┘  └──────────┘  └──────────┘                │ │
│  │                      ↓                                     │ │
│  │  ┌──────────────────────────────────────────────┐         │ │
│  │  │  Video Preview | Audio Recording | Speech    │         │ │
│  │  │  (WebRTC)     | (MediaRecorder)  | (Web API) │         │ │
│  │  └──────────────────────────────────────────────┘         │ │
│  └────────────────────┬──────────────────────────────────────┘ │
└────────────────────────┼─────────────────────────────────────────┘
                         │ HTTP/REST API
                         ↓
┌─────────────────────────────────────────────────────────────────┐
│              FastAPI Backend (Port 8000)                        │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │                     API Endpoints                          │ │
│  │  POST /api/analyze   POST /api/report/{session_id}        │ │
│  │  POST /api/session   DELETE /api/session/{session_id}     │ │
│  └───────────────────────┬───────────────────────────────────┘ │
│                          ↓                                      │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │                  Analysis Services                         │ │
│  │  ┌────────────┐  ┌────────────┐  ┌────────────┐          │ │
│  │  │   Audio    │  │   Video    │  │    Text    │          │ │
│  │  │  Analyzer  │  │  Analyzer  │  │  Analyzer  │          │ │
│  │  │ (librosa)  │  │ (DeepFace) │  │  (GPT-4)   │          │ │
│  │  └────────────┘  └────────────┘  └────────────┘          │ │
│  │         ↓                ↓                ↓                │ │
│  │  ┌───────────────────────────────────────────────────┐    │ │
│  │  │         Cognitive Scoring Engine                  │    │ │
│  │  │  (Weighted Algorithm + Score Aggregation)         │    │ │
│  │  └───────────────────────────────────────────────────┘    │ │
│  └───────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────────────┐
│                    External Services                            │
│  ┌──────────────┐                                              │
│  │  OpenAI API  │  (GPT-4 for text analysis)                   │
│  └──────────────┘                                              │
└─────────────────────────────────────────────────────────────────┘
```

## Data Flow Diagram

```
USER INTERACTION
     ↓
┌────────────────────────────────────────────────────┐
│ 1. Start Assessment → Create Session ID            │
└────────────────┬───────────────────────────────────┘
                 ↓
┌────────────────────────────────────────────────────┐
│ 2. Question Delivery                               │
│    - Display question via UI                       │
│    - (Optional) TTS voice delivery                 │
└────────────────┬───────────────────────────────────┘
                 ↓
┌────────────────────────────────────────────────────┐
│ 3. Multi-Modal Capture (Simultaneous)              │
│    ┌──────────────┐  ┌──────────────┐            │
│    │    Audio     │  │    Video     │            │
│    │  Recording   │  │  Recording   │            │
│    │ (WebM/Opus)  │  │  (WebM/VP9)  │            │
│    └──────────────┘  └──────────────┘            │
│    ┌──────────────────────────────┐              │
│    │  Live Speech Recognition     │              │
│    │  (Web Speech API)            │              │
│    └──────────────────────────────┘              │
└────────────────┬───────────────────────────────────┘
                 ↓
┌────────────────────────────────────────────────────┐
│ 4. Send to Backend (multipart/form-data)          │
│    - Audio file                                    │
│    - Video file                                    │
│    - Transcript text                               │
│    - Metadata (session_id, question_id, duration) │
└────────────────┬───────────────────────────────────┘
                 ↓
┌────────────────────────────────────────────────────┐
│ 5. Backend Processing (Parallel)                   │
│                                                     │
│    ┌─────────────────────────────────────────┐    │
│    │ Audio Analysis (librosa)                │    │
│    │ ├─ Pitch detection (F0 tracking)        │    │
│    │ ├─ Energy/amplitude analysis            │    │
│    │ ├─ Speaking rate (ZCR)                  │    │
│    │ ├─ Pause detection (silence)            │    │
│    │ └─ Voice quality (spectral centroid)    │    │
│    └─────────────────────────────────────────┘    │
│              ↓                                     │
│    Result: Audio Features Dict                     │
│    {pitch_mean, pitch_std, energy, speaking_rate,  │
│     pause_ratio, voice_quality}                    │
│                                                     │
│    ┌─────────────────────────────────────────┐    │
│    │ Video Analysis (DeepFace + OpenCV)      │    │
│    │ ├─ Frame extraction (every N frames)    │    │
│    │ ├─ Face detection                       │    │
│    │ ├─ Emotion classification (7 emotions)  │    │
│    │ ├─ Temporal aggregation                 │    │
│    │ └─ Dominant emotion identification      │    │
│    └─────────────────────────────────────────┘    │
│              ↓                                     │
│    Result: Emotions Over Time List                 │
│    [{timestamp, emotions, dominant_emotion}, ...]  │
│                                                     │
│    ┌─────────────────────────────────────────┐    │
│    │ Text Analysis (OpenAI GPT-4)            │    │
│    │ ├─ Semantic understanding               │    │
│    │ ├─ Clarity assessment                   │    │
│    │ ├─ Coherence evaluation                 │    │
│    │ ├─ Depth of reasoning                   │    │
│    │ ├─ Relevance check                      │    │
│    │ └─ Confidence detection                 │    │
│    └─────────────────────────────────────────┘    │
│              ↓                                     │
│    Result: Semantic Analysis Dict                  │
│    {clarity, coherence, depth, relevance,          │
│     confidence, assessment, domain}                │
└────────────────┬───────────────────────────────────┘
                 ↓
┌────────────────────────────────────────────────────┐
│ 6. Scoring Engine (Weighted Aggregation)          │
│                                                     │
│    For each response:                              │
│    ┌────────────────────────────────────────┐     │
│    │ Domain Score = (                       │     │
│    │   text_analysis * 0.60 +               │     │
│    │   audio_confidence * 0.25 +            │     │
│    │   emotion_stability * 0.15             │     │
│    │ )                                      │     │
│    └────────────────────────────────────────┘     │
│                                                     │
│    Aggregate across all questions:                 │
│    ┌────────────────────────────────────────┐     │
│    │ - Analytical Reasoning (Q1, Q2)        │     │
│    │ - Critical Thinking (Q2, Q6)           │     │
│    │ - Communication (Q3)                   │     │
│    │ - Emotional Intelligence (Q4)          │     │
│    │ - Adaptability (Q5)                    │     │
│    └────────────────────────────────────────┘     │
│                                                     │
│    Overall Score = Average of all dimensions       │
└────────────────┬───────────────────────────────────┘
                 ↓
┌────────────────────────────────────────────────────┐
│ 7. Report Generation                               │
│    ┌────────────────────────────────────────┐     │
│    │ - Cognitive scores (0-100)             │     │
│    │ - Overall cognitive state              │     │
│    │ - Qualitative feedback (GPT-generated) │     │
│    │ - Personalized recommendations         │     │
│    │ - Audio feature summary                │     │
│    │ - Emotion timeline                     │     │
│    └────────────────────────────────────────┘     │
└────────────────┬───────────────────────────────────┘
                 ↓
┌────────────────────────────────────────────────────┐
│ 8. Results Display (Frontend)                      │
│    ┌────────────────────────────────────────┐     │
│    │ - Radar chart (5 dimensions)           │     │
│    │ - Score bars with colors               │     │
│    │ - Overall score card                   │     │
│    │ - Analysis text                        │     │
│    │ - Recommendations list                 │     │
│    └────────────────────────────────────────┘     │
└────────────────────────────────────────────────────┘
```

## Data Visualization & Analytics Architecture

```
┌──────────────────────────────────────────────────────────────────┐
│                    RESULTS DASHBOARD VISUALIZATIONS               │
├──────────────────────────────────────────────────────────────────┤
│                                                                   │
│  A. COGNITIVE SCORE ANALYTICS                                     │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ 1. 🧠 Radar Chart (Spider Chart)                           │  │
│  │    Purpose: Multi-dimensional score visualization          │  │
│  │    ┌──────────────────────────────────────────────┐        │  │
│  │    │  Axes:                                        │        │  │
│  │    │  • Communication (0-100)                      │        │  │
│  │    │  • Emotional Intelligence (0-100)             │        │  │
│  │    │  • Analytical Reasoning (0-100)               │        │  │
│  │    │  • Critical Thinking (0-100)                  │        │  │
│  │    │  • Adaptability (0-100)                       │        │  │
│  │    │                                               │        │  │
│  │    │  Display Options:                             │        │  │
│  │    │  - Single user session view                   │        │  │
│  │    │  - Average across multiple sessions           │        │  │
│  │    │  - Comparison overlay (multiple users)        │        │  │
│  │    │                                               │        │  │
│  │    │  Implementation:                              │        │  │
│  │    │  - Library: Recharts RadarChart              │        │  │
│  │    │  - Color: Gradient fill for visual appeal    │        │  │
│  │    │  - Interactive: Hover tooltips               │        │  │
│  │    └──────────────────────────────────────────────┘        │  │
│  │                                                              │  │
│  │ 2. 📦 Score Distribution Histogram                          │  │
│  │    Purpose: Population-level score analysis                 │  │
│  │    ┌──────────────────────────────────────────────┐        │  │
│  │    │  Chart Type: Grouped Histogram                │        │  │
│  │    │  X-axis: Score ranges (0-20, 20-40, ..., 80-100)│     │  │
│  │    │  Y-axis: Frequency (number of users)          │        │  │
│  │    │                                               │        │  │
│  │    │  Groups (5 bars per range):                   │        │  │
│  │    │  - Communication scores                       │        │  │
│  │    │  - Emotional Intelligence scores              │        │  │
│  │    │  - Analytical Reasoning scores                │        │  │
│  │    │  - Critical Thinking scores                   │        │  │
│  │    │  - Adaptability scores                        │        │  │
│  │    │                                               │        │  │
│  │    │  Use Case: Identify score distributions       │        │  │
│  │    │  across user population                       │        │  │
│  │    │                                               │        │  │
│  │    │  Implementation:                              │        │  │
│  │    │  - Library: Recharts BarChart                 │        │  │
│  │    │  - Color coding per dimension                 │        │  │
│  │    │  - Legend with dimension names                │        │  │
│  │    └──────────────────────────────────────────────┘        │  │
│  │                                                              │  │
│  │ 3. 📤 Score Correlation Matrix Heatmap                      │  │
│  │    Purpose: Identify relationships between dimensions       │  │
│  │    ┌──────────────────────────────────────────────┐        │  │
│  │    │  Chart Type: Heatmap                          │        │  │
│  │    │  Size: 5x5 grid                               │        │  │
│  │    │                                               │        │  │
│  │    │  Correlations Displayed:                      │        │  │
│  │    │  • Communication ↔ Emotional Intelligence     │        │  │
│  │    │  • Emotional Intelligence ↔ Adaptability      │        │  │
│  │    │  • Analytical ↔ Critical Thinking             │        │  │
│  │    │  • All pairwise correlations                  │        │  │
│  │    │                                               │        │  │
│  │    │  Color Scale:                                 │        │  │
│  │    │  - Red (-1.0): Strong negative correlation    │        │  │
│  │    │  - White (0.0): No correlation                │        │  │
│  │    │  - Green (+1.0): Strong positive correlation  │        │  │
│  │    │                                               │        │  │
│  │    │  Insights Example:                            │        │  │
│  │    │  "Users with high EI typically score          │        │  │
│  │    │   15% higher in Adaptability"                 │        │  │
│  │    │                                               │        │  │
│  │    │  Implementation:                              │        │  │
│  │    │  - Library: Recharts or D3.js heatmap         │        │  │
│  │    │  - Calculation: Pearson correlation           │        │  │
│  │    │  - Requires: Multiple user dataset            │        │  │
│  │    └──────────────────────────────────────────────┘        │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                   │
│  B. TEMPORAL SCORE TRENDS                                         │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ 4. 📈 Score Progression Line Chart                         │  │
│  │    Purpose: Track cognitive improvement over time          │  │
│  │    ┌──────────────────────────────────────────────┐        │  │
│  │    │  Chart Type: Multi-line chart                 │        │  │
│  │    │  X-axis: Assessment date/session number       │        │  │
│  │    │  Y-axis: Score (0-100)                        │        │  │
│  │    │                                               │        │  │
│  │    │  Lines (5 colored lines):                     │        │  │
│  │    │  - Communication score trend                  │        │  │
│  │    │  - Emotional Intelligence trend               │        │  │
│  │    │  - Analytical Reasoning trend                 │        │  │
│  │    │  - Critical Thinking trend                    │        │  │
│  │    │  - Adaptability trend                         │        │  │
│  │    │                                               │        │  │
│  │    │  Features:                                    │        │  │
│  │    │  - Trend indicators (↑ improving, ↓ declining)│        │  │
│  │    │  - Confidence intervals (if multiple tests)   │        │  │
│  │    │  - Milestone markers                          │        │  │
│  │    │                                               │        │  │
│  │    │  Use Case: Longitudinal cognitive monitoring  │        │  │
│  │    │  (e.g., therapy progress, training effect)    │        │  │
│  │    └──────────────────────────────────────────────┘        │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                   │
│  C. NLP/TEXT ANALYTICS VISUALIZATIONS                             │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ 5. 📝 Filler Word Frequency Bar Chart                      │  │
│  │    Purpose: Analyze speech disfluencies                    │  │
│  │    ┌──────────────────────────────────────────────┐        │  │
│  │    │  Chart Type: Horizontal bar chart             │        │  │
│  │    │  Y-axis: Filler words ("um", "uh", "like",    │        │  │
│  │    │          "you know", "so", "actually")        │        │  │
│  │    │  X-axis: Frequency count                      │        │  │
│  │    │                                               │        │  │
│  │    │  Aggregation Options:                         │        │  │
│  │    │  - Per question breakdown                     │        │  │
│  │    │  - Entire session total                       │        │  │
│  │    │  - Per user comparison                        │        │  │
│  │    │                                               │        │  │
│  │    │  Color Coding:                                │        │  │
│  │    │  - Green: Low filler usage (<5%)              │        │  │
│  │    │  - Yellow: Moderate (5-10%)                   │        │  │
│  │    │  - Red: High (>10%)                           │        │  │
│  │    │                                               │        │  │
│  │    │  Additional Metric:                           │        │  │
│  │    │  - Filler ratio = fillers / total words       │        │  │
│  │    │  - Display as percentage badge                │        │  │
│  │    └──────────────────────────────────────────────┘        │  │
│  │                                                              │  │
│  │ 6. 📏 Linguistic Complexity Line Chart                      │  │
│  │    Purpose: Track language sophistication                   │  │
│  │    ┌──────────────────────────────────────────────┐        │  │
│  │    │  Chart Type: Dual-axis line chart             │        │  │
│  │    │  X-axis: Question number (Q1-Q6)              │        │  │
│  │    │  Y-axis (left): Average sentence length       │        │  │
│  │    │  Y-axis (right): Lexical density (0-1)        │        │  │
│  │    │                                               │        │  │
│  │    │  Metrics Plotted:                             │        │  │
│  │    │  Line 1: Avg sentence length (words)          │        │  │
│  │    │  Line 2: Lexical density                      │        │  │
│  │    │         = (unique words / total words)        │        │  │
│  │    │  Line 3: Type-Token Ratio (TTR)               │        │  │
│  │    │                                               │        │  │
│  │    │  Interpretation:                              │        │  │
│  │    │  - Higher values = more complex language      │        │  │
│  │    │  - Tracks cognitive engagement per question   │        │  │
│  │    │                                               │        │  │
│  │    │  Implementation:                              │        │  │
│  │    │  - Library: Recharts ComposedChart            │        │  │
│  │    │  - Calculation: NLTK tokenization             │        │  │
│  │    └──────────────────────────────────────────────┘        │  │
│  │                                                              │  │
│  │ 7. 📊 Sentiment Over Time Line Plot                         │  │
│  │    Purpose: Track emotional tone of responses               │  │
│  │    ┌──────────────────────────────────────────────┐        │  │
│  │    │  Chart Type: Area chart with overlay          │        │  │
│  │    │  X-axis: Question number (Q1-Q6)              │        │  │
│  │    │  Y-axis: Sentiment polarity (-1 to +1)        │        │  │
│  │    │                                               │        │  │
│  │    │  Layers:                                      │        │  │
│  │    │  1. Primary: VADER sentiment (text-based)     │        │  │
│  │    │     - Compound score per response             │        │  │
│  │    │     - Color: Green (positive), Red (negative) │        │  │
│  │    │                                               │        │  │
│  │    │  2. Overlay: Emotion neutrality (video-based) │        │  │
│  │    │     - % of neutral facial expressions         │        │  │
│  │    │     - Dotted line for comparison              │        │  │
│  │    │                                               │        │  │
│  │    │  Insights:                                    │        │  │
│  │    │  - Detect emotional shifts during assessment  │        │  │
│  │    │  - Identify stressful questions               │        │  │
│  │    │  - Correlate sentiment with performance       │        │  │
│  │    │                                               │        │  │
│  │    │  Implementation:                              │        │  │
│  │    │  - Library: Recharts AreaChart + LineChart    │        │  │
│  │    │  - Data: VADER scores + video emotion %       │        │  │
│  │    └──────────────────────────────────────────────┘        │  │
│  │                                                              │  │
│  │ 8. 💬 Word Cloud                                            │  │
│  │    Purpose: Visualize frequently used words                 │  │
│  │    ┌──────────────────────────────────────────────┐        │  │
│  │    │  Chart Type: Word cloud                       │        │  │
│  │    │  Size: Proportional to word frequency         │        │  │
│  │    │  Color: Based on sentiment (green/red)        │        │  │
│  │    │                                               │        │  │
│  │    │  Filters:                                     │        │  │
│  │    │  - Remove stop words                          │        │  │
│  │    │  - Remove filler words                        │        │  │
│  │    │  - Lemmatization applied                      │        │  │
│  │    │                                               │        │  │
│  │    │  Use Case: Quick thematic overview            │        │  │
│  │    │  of user's vocabulary                         │        │  │
│  │    │                                               │        │  │
│  │    │  Implementation:                              │        │  │
│  │    │  - Library: react-wordcloud                   │        │  │
│  │    │  - Processing: Python nltk backend            │        │  │
│  │    └──────────────────────────────────────────────┘        │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                   │
│  D. VIDEO/EMOTION ANALYTICS VISUALIZATIONS                        │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ 9. 📈 Emotion Neutrality Over Time Line Graph              │  │
│  │    Purpose: Detect attention/comfort levels                │  │
│  │    ┌──────────────────────────────────────────────┐        │  │
│  │    │  Chart Type: Smoothed line chart              │        │  │
│  │    │  X-axis: Time (seconds) or Question number    │        │  │
│  │    │  Y-axis: % of frames with neutral face        │        │  │
│  │    │                                               │        │  │
│  │    │  Calculation:                                 │        │  │
│  │    │  neutrality = (neutral_frames / total_frames) │        │  │
│  │    │               * 100                            │        │  │
│  │    │                                               │        │  │
│  │    │  Interpretation:                              │        │  │
│  │    │  - High neutrality (>70%): Calm, focused      │        │  │
│  │    │  - Decreasing trend: Discomfort/frustration   │        │  │
│  │    │  - Spikes: Emotional reactions to questions   │        │  │
│  │    │                                               │        │  │
│  │    │  Additional Features:                         │        │  │
│  │    │  - Threshold lines (comfort zones)            │        │  │
│  │    │  - Question markers (vertical lines)          │        │  │
│  │    │  - Anomaly highlighting                       │        │  │
│  │    │                                               │        │  │
│  │    │  Implementation:                              │        │  │
│  │    │  - Library: Recharts LineChart                │        │  │
│  │    │  - Smoothing: Moving average (5-frame window) │        │  │
│  │    └──────────────────────────────────────────────┘        │  │
│  │                                                              │  │
│  │ 10. 🎭 Emotion Timeline (Stacked Area/Bar Chart)           │  │
│  │     Purpose: Track emotional state distribution            │  │
│  │     ┌──────────────────────────────────────────────┐       │  │
│  │     │  Chart Type: Stacked area or bar chart        │       │  │
│  │     │  X-axis: Time (seconds) or Question number    │       │  │
│  │     │  Y-axis: Percentage (0-100%)                  │       │  │
│  │     │                                               │       │  │
│  │     │  Emotion Categories (stacked layers):         │       │  │
│  │     │  - 😊 Happy (green)                           │       │  │
│  │     │  - 😢 Sad (blue)                              │       │  │
│  │     │  - 😠 Angry (red)                             │       │  │
│  │     │  - 😨 Fear (purple)                           │       │  │
│  │     │  - 😮 Surprise (orange)                       │       │  │
│  │     │  - 😐 Neutral (gray)                          │       │  │
│  │     │                                               │       │  │
│  │     │  At each time point, the stack shows          │       │  │
│  │     │  the distribution of emotions (totals 100%)   │       │  │
│  │     │                                               │       │  │
│  │     │  Use Cases:                                   │       │  │
│  │     │  - Identify emotional patterns per question   │       │  │
│  │     │  - Detect stress/anxiety during assessment    │       │  │
│  │     │  - Validate emotional intelligence scores     │       │  │
│  │     │                                               │       │  │
│  │     │  Implementation:                              │       │  │
│  │     │  - Library: Recharts AreaChart (stacked)      │       │  │
│  │     │  - Data: DeepFace emotion probabilities       │       │  │
│  │     │  - Interactive: Click to see exact values     │       │  │
│  │     └──────────────────────────────────────────────┘       │  │
│  │                                                              │  │
│  │ 11. 😃 Emotion Pie Chart (Per Question)                    │  │
│  │     Purpose: Snapshot of dominant emotions                  │  │
│  │     ┌──────────────────────────────────────────────┐       │  │
│  │     │  Chart Type: Donut/Pie chart                  │       │  │
│  │     │  Slices: 6 emotion categories                 │       │  │
│  │     │  Size: Proportional to % of time              │       │  │
│  │     │                                               │       │  │
│  │     │  Display: 6 pie charts (one per question)     │       │  │
│  │     │  arranged in 2x3 grid                         │       │  │
│  │     │                                               │       │  │
│  │     │  Insights:                                    │       │  │
│  │     │  - Which questions trigger specific emotions? │       │  │
│  │     │  - Emotion consistency across assessment      │       │  │
│  │     └──────────────────────────────────────────────┘       │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                   │
│  E. AUDIO FEATURE VISUALIZATIONS                                  │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ 12. 🎵 Pitch Variation Line Chart                          │  │
│  │     Purpose: Analyze vocal prosody                         │  │
│  │     ┌──────────────────────────────────────────────┐       │  │
│  │     │  Chart Type: Line chart with range shading    │       │  │
│  │     │  X-axis: Time (seconds) or Question number    │       │  │
│  │     │  Y-axis: Frequency (Hz)                       │       │  │
│  │     │                                               │       │  │
│  │     │  Displays:                                    │       │  │
│  │     │  - Mean pitch (center line)                   │       │  │
│  │     │  - Pitch range (shaded area: min-max)         │       │  │
│  │     │  - Reference lines (male/female avg pitch)    │       │  │
│  │     │                                               │       │  │
│  │     │  Interpretation:                              │       │  │
│  │     │  - Wide variation: Expressive speech          │       │  │
│  │     │  - Monotone: Low engagement/depression        │       │  │
│  │     │  - Rising trend: Increasing stress/anxiety    │       │  │
│  │     └──────────────────────────────────────────────┘       │  │
│  │                                                              │  │
│  │ 13. 📊 Speaking Rate & Pause Analysis                      │  │
│  │     Purpose: Measure fluency and cognitive load            │  │
│  │     ┌──────────────────────────────────────────────┐       │  │
│  │     │  Chart Type: Combo chart (bars + line)        │       │  │
│  │     │  X-axis: Question number (Q1-Q6)              │       │  │
│  │     │  Y-axis (left): Speaking rate (words/sec)     │       │  │
│  │     │  Y-axis (right): Pause ratio (%)              │       │  │
│  │     │                                               │       │  │
│  │     │  Elements:                                    │       │  │
│  │     │  - Bars: Speaking rate per question           │       │  │
│  │     │  - Line: Pause ratio trend                    │       │  │
│  │     │  - Reference line: Optimal speaking rate      │       │  │
│  │     │    (2.5-3.0 words/sec)                        │       │  │
│  │     │                                               │       │  │
│  │     │  Insights:                                    │       │  │
│  │     │  - High pauses + slow rate = difficulty       │       │  │
│  │     │  - Very fast rate = anxiety/excitement        │       │  │
│  │     │  - Optimal rate = confidence/clarity          │       │  │
│  │     └──────────────────────────────────────────────┘       │  │
│  │                                                              │  │
│  │ 14. 🔊 Energy & Voice Quality Gauge                        │  │
│  │     Purpose: Assess vocal confidence and stress            │  │
│  │     ┌──────────────────────────────────────────────┐       │  │
│  │     │  Chart Type: Radial gauge/meter                │       │  │
│  │     │  Metrics:                                     │       │  │
│  │     │  1. Energy Level (0-100)                      │       │  │
│  │     │     - Derived from RMS amplitude              │       │  │
│  │     │  2. Voice Quality Score (0-100)               │       │  │
│  │     │     - Based on jitter & shimmer               │       │  │
│  │     │                                               │       │  │
│  │     │  Color Zones:                                 │       │  │
│  │     │  - Red (0-30): Low confidence/fatigue         │       │  │
│  │     │  - Yellow (30-70): Moderate                   │       │  │
│  │     │  - Green (70-100): Strong/healthy voice       │       │  │
│  │     │                                               │       │  │
│  │     │  Display: 2 gauges side-by-side               │       │  │
│  │     │  or as average across all questions           │       │  │
│  │     └──────────────────────────────────────────────┘       │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                   │
│  F. COMPARATIVE & ADVANCED ANALYTICS                              │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ 15. 📊 Multi-User Comparison Parallel Coordinates          │  │
│  │     Purpose: Compare multiple users across dimensions      │  │
│  │     ┌──────────────────────────────────────────────┐       │  │
│  │     │  Chart Type: Parallel coordinates plot        │       │  │
│  │     │  Axes (vertical): 5 cognitive dimensions      │       │  │
│  │     │  Lines: Each user represented by a line       │       │  │
│  │     │         connecting their scores across axes   │       │  │
│  │     │                                               │       │  │
│  │     │  Color Coding:                                │       │  │
│  │     │  - By overall score (gradient)                │       │  │
│  │     │  - By user group (demographic)                │       │  │
│  │     │                                               │       │  │
│  │     │  Interactive:                                 │       │  │
│  │     │  - Brush/filter on axes to highlight users    │       │  │
│  │     │  - Hover to see individual user details       │       │  │
│  │     │                                               │       │  │
│  │     │  Use Case: Admin dashboard for viewing        │       │  │
│  │     │  population trends and outliers               │       │  │
│  │     └──────────────────────────────────────────────┘       │  │
│  │                                                              │  │
│  │ 16. 🎯 Performance vs Expectation Gap Analysis             │  │
│  │     Purpose: Show deviation from benchmarks                 │  │
│  │     ┌──────────────────────────────────────────────┐       │  │
│  │     │  Chart Type: Bullet chart                     │       │  │
│  │     │  Elements per dimension:                      │       │  │
│  │     │  - Background: Expected range (gray)          │       │  │
│  │     │  - Bar: Actual score (colored)                │       │  │
│  │     │  - Marker: Benchmark/target (vertical line)   │       │  │
│  │     │                                               │       │  │
│  │     │  5 bullet charts stacked vertically           │       │  │
│  │     │  (one per cognitive dimension)                │       │  │
│  │     │                                               │       │  │
│  │     │  Color:                                       │       │  │
│  │     │  - Green: Above expectation                   │       │  │
│  │     │  - Yellow: Within range                       │       │  │
│  │     │  - Red: Below expectation                     │       │  │
│  │     │                                               │       │  │
│  │     │  Use Case: Professional assessments with      │       │  │
│  │     │  role-specific benchmarks                     │       │  │
│  │     └──────────────────────────────────────────────┘       │  │
│  │                                                              │  │
│  │ 17. 📉 Score Variance Box Plot                             │  │
│  │     Purpose: Show score consistency and outliers           │  │
│  │     ┌──────────────────────────────────────────────┐       │  │
│  │     │  Chart Type: Box-and-whisker plot             │       │  │
│  │     │  X-axis: 5 cognitive dimensions               │       │  │
│  │     │  Y-axis: Score (0-100)                        │       │  │
│  │     │                                               │       │  │
│  │     │  For each dimension:                          │       │  │
│  │     │  - Box: Q1 (25th) to Q3 (75th percentile)    │       │  │
│  │     │  - Line inside box: Median                    │       │  │
│  │     │  - Whiskers: Min/max (within 1.5×IQR)        │       │  │
│  │     │  - Dots: Outliers                             │       │  │
│  │     │                                               │       │  │
│  │     │  Use Case: Population-level analysis showing  │       │  │
│  │     │  score distribution and identifying anomalies │       │  │
│  │     │                                               │       │  │
│  │     │  Requires: Multiple user dataset              │       │  │
│  │     └──────────────────────────────────────────────┘       │  │
│  └────────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────┘
```

## Visualization Implementation Stack

```
┌─────────────────────────────────────────────────────────────┐
│              FRONTEND VISUALIZATION LIBRARIES                │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Primary: Recharts 2.x                                      │
│  ├─ RadarChart → Cognitive score spider chart               │
│  ├─ BarChart → Filler words, score distribution             │
│  ├─ LineChart → Sentiment, pitch, temporal trends           │
│  ├─ AreaChart → Emotion timeline (stacked)                  │
│  ├─ ComposedChart → Speaking rate + pause (combo)           │
│  ├─ PieChart → Emotion distribution per question            │
│  └─ ScatterPlot → Correlation visualization                 │
│                                                              │
│  Secondary: Chart.js 4.x (alternative/backup)               │
│  └─ For heatmap and specialized charts                      │
│                                                              │
│  Specialized:                                                │
│  ├─ react-wordcloud → Word frequency visualization          │
│  ├─ D3.js → Custom heatmaps and parallel coordinates        │
│  └─ victory-chart → Bullet charts                           │
│                                                              │
│  UI Components:                                              │
│  ├─ shadcn/ui Tabs → Switch between chart views             │
│  ├─ shadcn/ui Select → Filter by question/user              │
│  └─ Custom tooltips → Rich hover information                │
│                                                              │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│              BACKEND DATA PROCESSING                         │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Statistical Analysis:                                       │
│  ├─ NumPy → Array operations, aggregations                  │
│  ├─ Pandas → Data manipulation, grouping                    │
│  └─ SciPy → Correlation calculations (Pearson/Spearman)     │
│                                                              │
│  NLP Processing:                                             │
│  ├─ NLTK → Tokenization, lexical analysis                   │
│  ├─ spaCy → Advanced text processing                        │
│  └─ VADER → Sentiment analysis (already integrated)         │
│                                                              │
│  Time Series:                                                │
│  ├─ Smoothing algorithms (moving average)                   │
│  ├─ Interpolation for missing data points                   │
│  └─ Trend analysis (linear regression)                      │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

## API Endpoints for Visualization Data

```
┌─────────────────────────────────────────────────────────────┐
│              NEW ANALYTICS API ENDPOINTS                     │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  GET /api/analytics/session/{session_id}                    │
│  └─ Returns: Complete analytics package for charts          │
│     {                                                        │
│       "cognitive_scores": {...},                            │
│       "text_analytics": {                                   │
│         "filler_words": [...],                              │
│         "linguistic_complexity": [...],                     │
│         "sentiment_timeline": [...]                         │
│       },                                                     │
│       "audio_features": {                                   │
│         "pitch_timeline": [...],                            │
│         "speaking_rate": [...],                             │
│         "energy_levels": [...]                              │
│       },                                                     │
│       "video_emotions": {                                   │
│         "emotion_timeline": [...],                          │
│         "neutrality_trend": [...],                          │
│         "emotion_distribution": [...]                       │
│       }                                                      │
│     }                                                        │
│                                                              │
│  GET /api/analytics/population/distribution                 │
│  └─ Returns: Score distribution across all users            │
│     Query params: ?dimension=communication&bins=5           │
│                                                              │
│  GET /api/analytics/population/correlation                  │
│  └─ Returns: 5x5 correlation matrix                         │
│     Pearson correlation coefficients between dimensions     │
│                                                              │
│  GET /api/analytics/user/{user_id}/history                  │
│  └─ Returns: Score progression across multiple sessions     │
│     For longitudinal tracking                               │
│                                                              │
│  GET /api/analytics/comparison                              │
│  └─ Returns: Multi-user comparison data                     │
│     Query params: ?users=id1,id2,id3                        │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

## Component Interaction Flow

```
Frontend Components:
┌──────────────────────────────────────────────────────┐
│ AssessmentPage (Main Container)                      │
│  │                                                    │
│  ├─→ QuestionCard                                    │
│  │    - Displays current question                    │
│  │    - Shows domain and difficulty                  │
│  │                                                    │
│  ├─→ VideoPreview                                    │
│  │    - Shows webcam feed                            │
│  │    - Recording indicator                          │
│  │    - Uses: useRef for video element               │
│  │                                                    │
│  ├─→ TranscriptDisplay                               │
│  │    - Live transcript                              │
│  │    - Word count                                   │
│  │    - Listening indicator                          │
│  │                                                    │
│  └─→ Custom Hooks:                                   │
│       ├─ useMediaRecorder                            │
│       │   - Manages audio/video recording            │
│       │   - State: isRecording, isPaused             │
│       │   - Methods: start, stop, pause, resume      │
│       │                                               │
│       └─ useSpeechRecognition                        │
│           - Manages speech-to-text                   │
│           - State: transcript, isListening           │
│           - Uses: Web Speech API                     │
└──────────────────────────────────────────────────────┘

Backend Services:
┌──────────────────────────────────────────────────────┐
│ main.py (FastAPI App)                                │
│  │                                                    │
│  ├─→ /api/analyze endpoint                           │
│  │    - Receives multipart/form-data                 │
│  │    - Saves files to uploads/                      │
│  │    - Calls analysis services                      │
│  │                                                    │
│  └─→ Analysis Services:                              │
│       │                                               │
│       ├─ audio_analyzer.py                           │
│       │   - analyze_audio(path) → features           │
│       │   - Uses: librosa                            │
│       │   - Returns: pitch, energy, rate, etc.       │
│       │                                               │
│       ├─ video_analyzer.py                           │
│       │   - analyze_video(path) → emotions           │
│       │   - Uses: DeepFace, OpenCV                   │
│       │   - Returns: emotion timeline                │
│       │                                               │
│       ├─ text_analyzer.py                            │
│       │   - analyze_text(transcript) → analysis      │
│       │   - Uses: OpenAI GPT-4 API                   │
│       │   - Returns: clarity, coherence, depth, etc. │
│       │                                               │
│       └─ scoring_engine.py                           │
│           - generate_cognitive_scores() → scores     │
│           - Combines all analyses                    │
│           - Applies weighted formulas                │
│           - Returns: final scores + feedback         │
└──────────────────────────────────────────────────────┘
```

## Technology Stack Breakdown

```
┌─────────────────── FRONTEND ───────────────────┐
│                                                 │
│  Framework:                                     │
│  └─ Next.js 14 (React 18)                      │
│      └─ App Router                              │
│      └─ Server Components + Client Components  │
│                                                 │
│  Language:                                      │
│  └─ TypeScript 5.3                              │
│      └─ Strict type checking                    │
│                                                 │
│  Styling:                                       │
│  └─ Tailwind CSS 3.4                            │
│      └─ Custom color palette                    │
│      └─ Responsive utilities                    │
│                                                 │
│  UI Libraries:                                  │
│  ├─ Lucide React (icons)                        │
│  ├─ Recharts (data visualization)               │
│  └─ Framer Motion (animations)                  │
│                                                 │
│  Web APIs:                                      │
│  ├─ MediaRecorder API (recording)               │
│  ├─ Web Speech API (STT)                        │
│  ├─ getUserMedia (camera/mic access)            │
│  └─ Fetch API (HTTP requests)                   │
│                                                 │
└─────────────────────────────────────────────────┘

┌─────────────────── BACKEND ────────────────────┐
│                                                 │
│  Framework:                                     │
│  └─ FastAPI 0.109                               │
│      └─ Async/await support                     │
│      └─ Automatic OpenAPI docs                  │
│                                                 │
│  Language:                                      │
│  └─ Python 3.10+                                │
│      └─ Type hints                              │
│                                                 │
│  Audio Processing:                              │
│  └─ librosa 0.10                                │
│      ├─ Pitch tracking (piptrack)               │
│      ├─ Energy analysis (RMS)                   │
│      ├─ Zero-crossing rate                      │
│      └─ Spectral features                       │
│                                                 │
│  Video Processing:                              │
│  ├─ OpenCV 4.9                                  │
│  │   └─ Frame extraction & manipulation         │
│  └─ DeepFace 0.0.87                             │
│      └─ Emotion detection models                │
│                                                 │
│  AI/ML:                                         │
│  └─ OpenAI API                                  │
│      └─ GPT-4o-mini (text analysis)             │
│                                                 │
│  Data Validation:                               │
│  └─ Pydantic 2.5                                │
│      └─ Request/response models                 │
│                                                 │
│  Server:                                        │
│  └─ Uvicorn (ASGI server)                       │
│      └─ Auto-reload in development              │
│                                                 │
└─────────────────────────────────────────────────┘
```

## Deployment Architecture

```
┌───────────────── PRODUCTION SETUP ─────────────────┐
│                                                     │
│  Frontend:                                          │
│  ┌──────────────────────────────────────────────┐  │
│  │         Vercel (Free Tier)                   │  │
│  │  - Global CDN                                │  │
│  │  - Automatic HTTPS                           │  │
│  │  - Edge Functions                            │  │
│  │  - Environment Variables                     │  │
│  │  - GitHub integration                        │  │
│  └──────────────────────────────────────────────┘  │
│                      ↓ HTTPS                        │
│                                                     │
│  Backend:                                           │
│  ┌──────────────────────────────────────────────┐  │
│  │      Render / Railway (Free Tier)            │  │
│  │  - Managed Python runtime                    │  │
│  │  - Automatic SSL                             │  │
│  │  - Environment Variables                     │  │
│  │  - Auto-deploy from GitHub                   │  │
│  │  - Health checks                             │  │
│  └──────────────────────────────────────────────┘  │
│                      ↓ API calls                    │
│                                                     │
│  External Services:                                 │
│  ┌──────────────────────────────────────────────┐  │
│  │            OpenAI API                        │  │
│  │  - GPT-4 text analysis                       │  │
│  │  - Pay-as-you-go                             │  │
│  └──────────────────────────────────────────────┘  │
│                                                     │
│  Storage (Optional):                                │
│  ┌──────────────────────────────────────────────┐  │
│  │         AWS S3 / Cloud Storage               │  │
│  │  - Audio/video file storage                  │  │
│  │  - CDN integration                           │  │
│  └──────────────────────────────────────────────┘  │
│                                                     │
└─────────────────────────────────────────────────────┘
```

## File Storage Structure

```
uploads/
├── audio/
│   ├── session-123_q1.webm
│   ├── session-123_q2.webm
│   ├── session-123_q3.webm
│   └── ...
└── video/
    ├── session-123_q1.webm
    ├── session-123_q2.webm
    ├── session-123_q3.webm
    └── ...

Note: Files are temporary and can be cleaned up after processing.
In production, consider moving to cloud storage (S3, GCS, etc.)
```

## Scoring Algorithm Detail

```
For each response:

1. Text Analysis Score (60% weight):
   ┌────────────────────────────────────────┐
   │ clarity * 0.30                         │
   │ coherence * 0.30                       │
   │ depth * 0.20                           │
   │ relevance * 0.20                       │
   └────────────────────────────────────────┘
   
2. Audio Confidence Score (25% weight):
   ┌────────────────────────────────────────┐
   │ energy * 0.30                          │
   │ pitch_consistency * 0.30               │
   │ speaking_rate_optimal * 0.20           │
   │ pause_fluency * 0.20                   │
   └────────────────────────────────────────┘
   
3. Emotional Stability Score (15% weight):
   ┌────────────────────────────────────────┐
   │ 1.0 - (emotion_variance / 7.0)        │
   │ - (negative_emotion_ratio * 0.5)      │
   └────────────────────────────────────────┘

Final Domain Score = 
   text_score * 0.60 + 
   audio_score * 0.25 + 
   emotion_score * 0.15

Overall Score = Average of all domain scores
```

---

This architecture is designed for:
- **Scalability**: Can be easily scaled horizontally
- **Modularity**: Each component is independent
- **Maintainability**: Clear separation of concerns
- **Performance**: Parallel processing where possible
- **Cost-Efficiency**: Uses free tiers effectively
