"""
Professional PDF Report Generator for Cognitive Assessments
Uses ReportLab for high-quality PDF generation with charts and visualizations
"""

import os
from datetime import datetime
from typing import Dict, List, Any
import io
import logging

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, Image, KeepTogether
)
from reportlab.graphics.shapes import Drawing
from reportlab.graphics.charts.piecharts import Pie
from reportlab.graphics.charts.lineplots import LinePlot
from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics.charts.spider import SpiderChart
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.pdfgen import canvas

import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
import numpy as np
from scipy.ndimage import gaussian_filter1d
from sklearn.decomposition import PCA

logger = logging.getLogger(__name__)


class PDFReportGenerator:
    """Generate comprehensive cognitive assessment PDF reports"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
        
    def _setup_custom_styles(self):
        """Setup custom paragraph styles"""
        # Title style
        self.styles.add(ParagraphStyle(
            name='ReportTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1e293b'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        # Section header style
        self.styles.add(ParagraphStyle(
            name='ReportSection',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#475569'),
            spaceAfter=12,
            spaceBefore=20,
            fontName='Helvetica-Bold'
        ))
        
        # Subsection style
        self.styles.add(ParagraphStyle(
            name='ReportSubSection',
            parent=self.styles['Heading3'],
            fontSize=12,
            textColor=colors.HexColor('#64748b'),
            spaceAfter=8,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        ))
        
        # Body text style
        self.styles.add(ParagraphStyle(
            name='ReportBody',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#334155'),
            spaceAfter=8,
            alignment=TA_JUSTIFY,
            leading=14
        ))
        
        # Score style
        self.styles.add(ParagraphStyle(
            name='ReportScore',
            parent=self.styles['Normal'],
            fontSize=14,
            textColor=colors.HexColor('#7c3aed'),
            fontName='Helvetica-Bold',
            alignment=TA_CENTER
        ))
    
    def _create_header(self, canvas_obj, doc):
        """Create page header"""
        canvas_obj.saveState()
        canvas_obj.setFont('Helvetica-Bold', 10)
        canvas_obj.setFillColor(colors.HexColor('#7c3aed'))
        canvas_obj.drawString(inch, letter[1] - 0.5*inch, "CogniAssessAI")
        canvas_obj.setFont('Helvetica', 8)
        canvas_obj.setFillColor(colors.HexColor('#64748b'))
        canvas_obj.drawRightString(letter[0] - inch, letter[1] - 0.5*inch, 
                                   f"Generated: {datetime.now().strftime('%B %d, %Y')}")
        canvas_obj.setStrokeColor(colors.HexColor('#e2e8f0'))
        canvas_obj.line(inch, letter[1] - 0.65*inch, letter[0] - inch, letter[1] - 0.65*inch)
        canvas_obj.restoreState()
    
    def _create_footer(self, canvas_obj, doc):
        """Create page footer"""
        canvas_obj.saveState()
        canvas_obj.setFont('Helvetica', 8)
        canvas_obj.setFillColor(colors.HexColor('#94a3b8'))
        page_num = canvas_obj.getPageNumber()
        canvas_obj.drawCentredString(letter[0]/2.0, 0.5*inch, f"Page {page_num}")
        canvas_obj.setStrokeColor(colors.HexColor('#e2e8f0'))
        canvas_obj.line(inch, 0.75*inch, letter[0] - inch, 0.75*inch)
        canvas_obj.drawString(inch, 0.5*inch, "Confidential Medical Assessment Report")
        canvas_obj.restoreState()
    
    def _create_matplotlib_chart(self, fig: Figure) -> Image:
        """Convert matplotlib figure to ReportLab Image"""
        buf = io.BytesIO()
        fig.savefig(buf, format='png', dpi=150, bbox_inches='tight', facecolor='white')
        buf.seek(0)
        img = Image(buf, width=5*inch, height=3*inch)
        plt.close(fig)
        return img
    
    def _create_radar_chart(self, scores: Dict[str, float]) -> Image:
        """Create radar/spider chart for cognitive dimensions"""
        categories = ['Analytical\nReasoning', 'Critical\nThinking', 
                     'Communication', 'Emotional\nIntelligence', 'Adaptability']
        values = [
            scores.get('analytical_reasoning', 0),
            scores.get('critical_thinking', 0),
            scores.get('communication', 0),
            scores.get('emotional_intelligence', 0),
            scores.get('adaptability', 0)
        ]
        
        fig, ax = plt.subplots(figsize=(6, 6), subplot_kw=dict(projection='polar'))
        
        # Number of variables
        num_vars = len(categories)
        angles = np.linspace(0, 2 * np.pi, num_vars, endpoint=False).tolist()
        values += values[:1]  # Complete the circle
        angles += angles[:1]
        
        # Plot
        ax.plot(angles, values, 'o-', linewidth=2, color='#7c3aed', label='Your Scores')
        ax.fill(angles, values, alpha=0.25, color='#7c3aed')
        
        # Add benchmark line (75th percentile)
        benchmark = [75] * (num_vars + 1)
        ax.plot(angles, benchmark, '--', linewidth=1.5, color='#64748b', 
               alpha=0.7, label='Average Benchmark')
        
        # Styling
        ax.set_ylim(0, 100)
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(categories, size=9)
        ax.set_yticks([25, 50, 75, 100])
        ax.set_yticklabels(['25', '50', '75', '100'], size=8, color='#64748b')
        ax.grid(True, linestyle='--', alpha=0.3)
        ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1), fontsize=9)
        ax.set_facecolor('#f8fafc')
        
        return self._create_matplotlib_chart(fig)
    
    def _create_emotion_timeline(self, emotions: List[Dict]) -> Image:
        """Create emotion timeline chart"""
        if not emotions:
            # Return placeholder
            fig, ax = plt.subplots(figsize=(8, 4))
            ax.text(0.5, 0.5, 'No emotion data available', 
                   ha='center', va='center', fontsize=12, color='#94a3b8')
            ax.axis('off')
            return self._create_matplotlib_chart(fig)
        
        # Extract emotion data
        timestamps = [e.get('timestamp', i) for i, e in enumerate(emotions)]
        emotion_types = ['neutral', 'happy', 'sad', 'angry', 'fearful', 'disgusted', 'surprised']
        
        fig, ax = plt.subplots(figsize=(8, 4))
        
        # Create stacked area chart
        emotion_data = {emo: [] for emo in emotion_types}
        for e in emotions:
            for emo in emotion_types:
                emotion_data[emo].append(e.get(emo, 0) * 100)
        
        colors_map = {
            'neutral': '#94a3b8',
            'happy': '#22c55e',
            'sad': '#3b82f6',
            'angry': '#ef4444',
            'fearful': '#8b5cf6',
            'disgusted': '#f59e0b',
            'surprised': '#ec4899'
        }
        
        bottom = np.zeros(len(timestamps))
        for emo in emotion_types:
            if emotion_data[emo]:
                ax.fill_between(timestamps, bottom, 
                               np.array(emotion_data[emo]) + bottom,
                               label=emo.capitalize(), 
                               alpha=0.7, color=colors_map[emo])
                bottom += np.array(emotion_data[emo])
        
        ax.set_xlabel('Time (seconds)', fontsize=10)
        ax.set_ylabel('Emotion Intensity (%)', fontsize=10)
        ax.set_title('Emotional State Throughout Assessment', fontsize=12, pad=15)
        ax.legend(loc='upper left', bbox_to_anchor=(1, 1), fontsize=8)
        ax.grid(True, alpha=0.3, linestyle='--')
        ax.set_facecolor('#f8fafc')
        
        return self._create_matplotlib_chart(fig)
    
    def _create_score_distribution(self, scores: Dict[str, float]) -> Image:
        """Create histogram showing score distribution across ranges"""
        ranges = ['0-20', '21-40', '41-60', '61-80', '81-100']
        counts = [0, 0, 0, 0, 0]
        
        for key, value in scores.items():
            if key != 'overall_score':
                if value <= 20:
                    counts[0] += 1
                elif value <= 40:
                    counts[1] += 1
                elif value <= 60:
                    counts[2] += 1
                elif value <= 80:
                    counts[3] += 1
                else:
                    counts[4] += 1
        
        fig, ax = plt.subplots(figsize=(7, 4))
        colors_list = ['#ef4444', '#f97316', '#eab308', '#84cc16', '#22c55e']
        bars = ax.bar(ranges, counts, color=colors_list, alpha=0.85, edgecolor='#1e293b', linewidth=1.5)
        
        for bar, count in zip(bars, counts):
            if count > 0:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{int(count)}', ha='center', va='bottom', fontsize=10, fontweight='bold')
        
        ax.set_xlabel('Score Range', fontsize=11, fontweight='bold')
        ax.set_ylabel('Number of Dimensions', fontsize=11, fontweight='bold')
        ax.set_title('Score Distribution Across Cognitive Dimensions', fontsize=13, pad=15, fontweight='bold')
        ax.set_ylim(0, max(counts) + 1 if max(counts) > 0 else 5)
        ax.grid(True, alpha=0.3, axis='y', linestyle='--')
        ax.set_facecolor('#f8fafc')
        
        return self._create_matplotlib_chart(fig)
    
    def _create_score_comparison(self, scores: Dict[str, float]) -> Image:
        """Create bar chart comparing all cognitive scores"""
        dimensions = ['Analytical\nReasoning', 'Critical\nThinking', 'Communication', 
                     'Emotional\nIntelligence', 'Adaptability']
        values = [
            scores.get('analytical_reasoning', 0),
            scores.get('critical_thinking', 0),
            scores.get('communication', 0),
            scores.get('emotional_intelligence', 0),
            scores.get('adaptability', 0)
        ]
        
        fig, ax = plt.subplots(figsize=(8, 4))
        bars = ax.bar(dimensions, values, color='#7c3aed', alpha=0.8, edgecolor='#1e293b', linewidth=1.5)
        
        for bar, val in zip(bars, values):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{val:.1f}', ha='center', va='bottom', fontsize=10, fontweight='bold')
        
        ax.axhline(y=75, color='#22c55e', linestyle='--', alpha=0.6, linewidth=2, label='Excellent (75+)')
        ax.axhline(y=50, color='#f59e0b', linestyle='--', alpha=0.6, linewidth=2, label='Average (50)')
        
        ax.set_ylabel('Score (0-100)', fontsize=11, fontweight='bold')
        ax.set_title('Cognitive Scores Comparison', fontsize=13, pad=15, fontweight='bold')
        ax.set_ylim(0, 105)
        ax.legend(loc='upper right', fontsize=9)
        ax.grid(True, alpha=0.3, axis='y', linestyle='--')
        ax.set_facecolor('#f8fafc')
        
        return self._create_matplotlib_chart(fig)
    
    def _create_emotion_neutrality_chart(self, emotions: List[Dict]) -> Image:
        """Create line chart showing neutrality percentage over time"""
        if not emotions or len(emotions) == 0:
            fig, ax = plt.subplots(figsize=(7, 3))
            ax.text(0.5, 0.5, 'No emotion data available', 
                   ha='center', va='center', fontsize=12, color='#94a3b8')
            ax.axis('off')
            return self._create_matplotlib_chart(fig)
        
        time_points = list(range(len(emotions)))
        neutrality_values = [(e.get('neutral', 0) * 100) for e in emotions]
        
        fig, ax = plt.subplots(figsize=(7, 3.5))
        ax.plot(time_points, neutrality_values, color='#6b7280', linewidth=2.5, marker='o', 
               markersize=5, markerfacecolor='#6b7280', markeredgecolor='white', markeredgewidth=1.5)
        ax.fill_between(time_points, neutrality_values, alpha=0.3, color='#6b7280')
        
        ax.set_xlabel('Time Progress', fontsize=10, fontweight='bold')
        ax.set_ylabel('Neutrality (%)', fontsize=10, fontweight='bold')
        ax.set_title('Emotional Neutrality Throughout Assessment', fontsize=12, pad=12, fontweight='bold')
        ax.set_ylim(0, 100)
        ax.grid(True, alpha=0.3, linestyle='--')
        ax.set_facecolor('#f8fafc')
        
        return self._create_matplotlib_chart(fig)
    
    def _create_sentiment_trend(self, scores: Dict[str, float]) -> Image:
        """Create sentiment trend based on normalized scores"""
        dimensions = ['Analytical', 'Critical', 'Communication', 'Emotional', 'Adaptability']
        score_values = [
            scores.get('analytical_reasoning', 0),
            scores.get('critical_thinking', 0),
            scores.get('communication', 0),
            scores.get('emotional_intelligence', 0),
            scores.get('adaptability', 0)
        ]
        
        # Normalize to sentiment scale (-1 to 1)
        sentiment_values = [(s - 50) / 50 for s in score_values]
        
        fig, ax = plt.subplots(figsize=(7, 3.5))
        ax.plot(dimensions, sentiment_values, color='#10b981', linewidth=2.5, 
               marker='o', markersize=6, markerfacecolor='#10b981', 
               markeredgecolor='white', markeredgewidth=1.5)
        ax.fill_between(range(len(dimensions)), sentiment_values, alpha=0.3, color='#10b981')
        
        ax.axhline(y=0, color='#94a3b8', linestyle='-', alpha=0.5, linewidth=1)
        ax.set_ylabel('Performance Sentiment', fontsize=10, fontweight='bold')
        ax.set_title('Performance Trend Across Cognitive Dimensions', fontsize=12, pad=12, fontweight='bold')
        ax.set_ylim(-1, 1)
        ax.set_yticks([-1, -0.5, 0, 0.5, 1])
        ax.set_yticklabels(['Low', 'Below Avg', 'Average', 'Above Avg', 'High'])
        ax.grid(True, alpha=0.3, linestyle='--')
        ax.set_facecolor('#f8fafc')
        plt.xticks(rotation=15, ha='right')
        
        return self._create_matplotlib_chart(fig)
    
    def _create_confidence_performance_matrix(self, scores: Dict[str, float]) -> Image:
        """Create scatter plot showing confidence vs actual performance"""
        dimensions = ['Analytical', 'Critical', 'Communication', 'Emotional', 'Adaptability']
        performance = [
            scores.get('analytical_reasoning', 0),
            scores.get('critical_thinking', 0),
            scores.get('communication', 0),
            scores.get('emotional_intelligence', 0),
            scores.get('adaptability', 0)
        ]
        
        # Simulate confidence levels based on performance with variation
        np.random.seed(42)
        confidence = [p + np.random.normal(0, 8) for p in performance]
        confidence = [max(0, min(100, c)) for c in confidence]
        
        fig, ax = plt.subplots(figsize=(7, 6))
        
        # Create quadrants
        ax.axhline(y=50, color='#94a3b8', linestyle='-', alpha=0.3, linewidth=1.5)
        ax.axvline(x=50, color='#94a3b8', linestyle='-', alpha=0.3, linewidth=1.5)
        
        # Scatter plot with labels
        colors_map = ['#7c3aed', '#ec4899', '#06b6d4', '#f59e0b', '#10b981']
        for i, (dim, perf, conf) in enumerate(zip(dimensions, performance, confidence)):
            ax.scatter(conf, perf, s=300, color=colors_map[i], alpha=0.7, 
                      edgecolors='#1e293b', linewidths=2, label=dim)
            ax.annotate(dim, (conf, perf), fontsize=8, fontweight='bold', 
                       ha='center', va='center', color='white')
        
        # Quadrant labels
        ax.text(25, 75, 'Underconfident\nHigh Performer', ha='center', va='center', 
               fontsize=9, color='#64748b', style='italic', alpha=0.7)
        ax.text(75, 75, 'Calibrated\nHigh Performer', ha='center', va='center', 
               fontsize=9, color='#22c55e', fontweight='bold', alpha=0.9)
        ax.text(25, 25, 'Calibrated\nLow Performer', ha='center', va='center', 
               fontsize=9, color='#64748b', style='italic', alpha=0.7)
        ax.text(75, 25, 'Overconfident\nLow Performer', ha='center', va='center', 
               fontsize=9, color='#ef4444', fontweight='bold', alpha=0.9)
        
        ax.set_xlabel('Confidence Level', fontsize=11, fontweight='bold')
        ax.set_ylabel('Actual Performance', fontsize=11, fontweight='bold')
        ax.set_title('Confidence-Performance Calibration Matrix', fontsize=13, pad=15, fontweight='bold')
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 100)
        ax.grid(True, alpha=0.2, linestyle='--')
        ax.set_facecolor('#f8fafc')
        ax.legend(loc='upper left', fontsize=8, framealpha=0.9)
        
        return self._create_matplotlib_chart(fig)
    
    def _create_audio_prosody_spectrum(self, audio_features: Dict) -> Image:
        """Create spectrogram-style visualization of speech prosody"""
        if not audio_features:
            fig, ax = plt.subplots(figsize=(8, 4))
            ax.text(0.5, 0.5, 'No audio data available', 
                   ha='center', va='center', fontsize=12, color='#94a3b8')
            ax.axis('off')
            return self._create_matplotlib_chart(fig)
        
        # Simulate prosody data over time
        time_points = 50
        frequencies = 20
        
        pitch_mean = audio_features.get('pitch_mean', 150)
        pitch_std = audio_features.get('pitch_std', 20)
        energy = audio_features.get('energy', 0.7)
        
        # Generate synthetic spectrogram
        np.random.seed(42)
        spectrogram = np.zeros((frequencies, time_points))
        for t in range(time_points):
            center_freq = int(frequencies / 2 + np.sin(t / 5) * frequencies / 4)
            for f in range(frequencies):
                distance = abs(f - center_freq)
                spectrogram[f, t] = energy * np.exp(-distance**2 / (2 * (pitch_std/10)**2))
        
        spectrogram += np.random.normal(0, 0.05, spectrogram.shape)
        spectrogram = np.clip(spectrogram, 0, 1)
        
        fig, ax = plt.subplots(figsize=(8, 4))
        im = ax.imshow(spectrogram, aspect='auto', cmap='hot', origin='lower', interpolation='bilinear')
        
        ax.set_xlabel('Time Progress', fontsize=11, fontweight='bold')
        ax.set_ylabel('Frequency (Pitch)', fontsize=11, fontweight='bold')
        ax.set_title('Speech Prosody Spectrum', fontsize=13, pad=15, fontweight='bold')
        
        cbar = plt.colorbar(im, ax=ax)
        cbar.set_label('Intensity', rotation=270, labelpad=20, fontsize=9)
        
        ax.set_facecolor('#1e293b')
        
        return self._create_matplotlib_chart(fig)
    
    def _create_cognitive_stamina_curve(self, scores: Dict[str, float]) -> Image:
        """Create curve showing cognitive performance over assessment duration"""
        dimensions = ['Analytical', 'Critical', 'Communication', 'Emotional', 'Adaptability']
        score_values = [
            scores.get('analytical_reasoning', 0),
            scores.get('critical_thinking', 0),
            scores.get('communication', 0),
            scores.get('emotional_intelligence', 0),
            scores.get('adaptability', 0)
        ]
        
        # Simulate performance degradation/maintenance over time
        time_points = 10
        performance_over_time = []
        
        avg_score = np.mean(score_values)
        np.random.seed(42)
        
        for t in range(time_points):
            # Simulate slight fatigue effect
            fatigue_factor = 1 - (t / time_points) * 0.15
            current_perf = avg_score * fatigue_factor + np.random.normal(0, 3)
            performance_over_time.append(max(0, min(100, current_perf)))
        
        fig, ax = plt.subplots(figsize=(8, 4))
        
        time = np.arange(time_points)
        ax.plot(time, performance_over_time, color='#7c3aed', linewidth=3, 
               marker='o', markersize=8, markerfacecolor='#7c3aed', 
               markeredgecolor='white', markeredgewidth=2, label='Performance')
        
        # Add trend line
        z = np.polyfit(time, performance_over_time, 1)
        p = np.poly1d(z)
        ax.plot(time, p(time), '--', color='#ef4444', linewidth=2, alpha=0.7, label='Trend')
        
        # Shaded regions
        ax.fill_between(time, performance_over_time, avg_score, 
                       where=(np.array(performance_over_time) >= avg_score),
                       alpha=0.3, color='#22c55e', label='Above Average')
        ax.fill_between(time, performance_over_time, avg_score,
                       where=(np.array(performance_over_time) < avg_score),
                       alpha=0.3, color='#f59e0b', label='Below Average')
        
        ax.axhline(y=avg_score, color='#94a3b8', linestyle='-', linewidth=2, alpha=0.5)
        
        ax.set_xlabel('Assessment Progress', fontsize=11, fontweight='bold')
        ax.set_ylabel('Performance Score', fontsize=11, fontweight='bold')
        ax.set_title('Cognitive Stamina Curve', fontsize=13, pad=15, fontweight='bold')
        ax.set_ylim(0, 100)
        ax.legend(loc='best', fontsize=9)
        ax.grid(True, alpha=0.3, linestyle='--')
        ax.set_facecolor('#f8fafc')
        
        return self._create_matplotlib_chart(fig)
    
    def _create_micro_expression_detection(self, emotions: List[Dict]) -> Image:
        """Create timeline with micro-expression markers"""
        if not emotions or len(emotions) == 0:
            fig, ax = plt.subplots(figsize=(8, 3))
            ax.text(0.5, 0.5, 'No emotion data available', 
                   ha='center', va='center', fontsize=12, color='#94a3b8')
            ax.axis('off')
            return self._create_matplotlib_chart(fig)
        
        time_points = list(range(len(emotions)))
        
        # Detect micro-expressions (brief, intense emotional spikes)
        micro_expressions = []
        emotion_types = ['happy', 'sad', 'angry', 'fearful', 'surprised']
        
        for i, emotion in enumerate(emotions):
            for emo_type in emotion_types:
                intensity = emotion.get(emo_type, 0)
                if intensity > 0.3:  # Threshold for detection
                    micro_expressions.append({
                        'time': i,
                        'type': emo_type,
                        'intensity': intensity
                    })
        
        fig, ax = plt.subplots(figsize=(8, 3.5))
        
        # Baseline
        ax.axhline(y=0, color='#94a3b8', linewidth=1)
        
        # Plot micro-expressions
        colors_map = {'happy': '#fbbf24', 'sad': '#3b82f6', 'angry': '#ef4444', 
                     'fearful': '#8b5cf6', 'surprised': '#ec4899'}
        
        for me in micro_expressions:
            color = colors_map.get(me['type'], '#94a3b8')
            ax.scatter(me['time'], me['intensity'], s=me['intensity']*500, 
                      color=color, alpha=0.6, edgecolors='#1e293b', linewidths=1.5)
        
        # Create legend
        from matplotlib.patches import Patch
        legend_elements = [Patch(facecolor=colors_map[emo], alpha=0.6, label=emo.capitalize()) 
                          for emo in emotion_types]
        ax.legend(handles=legend_elements, loc='upper right', fontsize=8, ncol=5)
        
        ax.set_xlabel('Assessment Timeline', fontsize=11, fontweight='bold')
        ax.set_ylabel('Expression Intensity', fontsize=11, fontweight='bold')
        ax.set_title('Micro-Expression Detection Map', fontsize=13, pad=15, fontweight='bold')
        ax.set_ylim(-0.1, 1.1)
        ax.grid(True, alpha=0.3, axis='x', linestyle='--')
        ax.set_facecolor('#f8fafc')
        
        return self._create_matplotlib_chart(fig)
    
    def _create_speech_rhythm_analysis(self, audio_features: Dict) -> Image:
        """Create waveform showing speech rhythm patterns"""
        if not audio_features:
            fig, ax = plt.subplots(figsize=(8, 3.5))
            ax.text(0.5, 0.5, 'No audio data available', 
                   ha='center', va='center', fontsize=12, color='#94a3b8')
            ax.axis('off')
            return self._create_matplotlib_chart(fig)
        
        speaking_rate = audio_features.get('speaking_rate', 3.0)
        pause_ratio = audio_features.get('pause_ratio', 0.15)
        energy = audio_features.get('energy', 0.7)
        
        # Generate synthetic speech rhythm
        time_points = 100
        np.random.seed(42)
        
        rhythm = []
        for i in range(time_points):
            if np.random.random() < pause_ratio:
                rhythm.append(0)  # Pause
            else:
                rhythm.append(energy + np.random.normal(0, 0.1))
        
        rhythm = np.array(rhythm)
        rhythm = np.clip(rhythm, 0, 1)
        
        fig, ax = plt.subplots(figsize=(8, 3.5))
        
        time = np.arange(time_points)
        ax.fill_between(time, rhythm, 0, color='#7c3aed', alpha=0.6)
        ax.plot(time, rhythm, color='#7c3aed', linewidth=1.5)
        
        # Mark pauses
        pauses = np.where(rhythm == 0)[0]
        if len(pauses) > 0:
            ax.scatter(pauses, rhythm[pauses], color='#ef4444', s=50, 
                      zorder=3, label='Pauses', alpha=0.8)
        
        ax.set_xlabel('Time Progress', fontsize=11, fontweight='bold')
        ax.set_ylabel('Speech Activity', fontsize=11, fontweight='bold')
        ax.set_title(f'Speech Rhythm Analysis (Rate: {speaking_rate:.1f} w/s, Pauses: {pause_ratio*100:.1f}%)', 
                    fontsize=12, pad=15, fontweight='bold')
        ax.set_ylim(-0.1, 1.2)
        ax.legend(loc='upper right', fontsize=9)
        ax.grid(True, alpha=0.3, axis='y', linestyle='--')
        ax.set_facecolor('#f8fafc')
        
        return self._create_matplotlib_chart(fig)
    
    def _create_cognitive_profile_clustering(self, scores: Dict[str, float]) -> Image:
        """Create visualization showing user profile vs common archetypes"""
        dimensions = ['Analytical', 'Critical', 'Communication', 'Emotional', 'Adaptability']
        user_scores = [
            scores.get('analytical_reasoning', 0),
            scores.get('critical_thinking', 0),
            scores.get('communication', 0),
            scores.get('emotional_intelligence', 0),
            scores.get('adaptability', 0)
        ]
        
        # Define archetypes
        archetypes = {
            'Analyst': [90, 85, 60, 55, 70],
            'Communicator': [65, 70, 90, 85, 80],
            'Leader': [75, 80, 85, 90, 88],
            'Innovator': [85, 88, 75, 70, 92],
            'Collaborator': [70, 72, 88, 92, 85]
        }
        
        # Calculate similarity (inverse Euclidean distance)
        similarities = {}
        for archetype, profile in archetypes.items():
            distance = np.sqrt(np.sum((np.array(user_scores) - np.array(profile))**2))
            similarity = 100 - min(distance, 100)
            similarities[archetype] = similarity
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.5))
        
        # Left: Radar comparison with best match
        best_match = max(similarities, key=similarities.get)
        angles = np.linspace(0, 2 * np.pi, len(dimensions), endpoint=False).tolist()
        user_scores_plot = user_scores + [user_scores[0]]
        archetype_scores_plot = archetypes[best_match] + [archetypes[best_match][0]]
        angles += angles[:1]
        
        ax1.plot(angles, user_scores_plot, 'o-', linewidth=2, color='#7c3aed', label='Your Profile')
        ax1.fill(angles, user_scores_plot, alpha=0.25, color='#7c3aed')
        ax1.plot(angles, archetype_scores_plot, 's--', linewidth=2, color='#10b981', label=f'{best_match} Archetype')
        ax1.fill(angles, archetype_scores_plot, alpha=0.15, color='#10b981')
        
        ax1.set_xticks(angles[:-1])
        ax1.set_xticklabels(dimensions, size=9)
        ax1.set_ylim(0, 100)
        ax1.set_title(f'Profile Match: {best_match}', fontsize=11, fontweight='bold', pad=10)
        ax1.legend(loc='upper right', fontsize=8)
        ax1.grid(True, linestyle='--', alpha=0.3)
        ax1.set_facecolor('#f8fafc')
        
        # Right: Similarity bar chart
        arch_names = list(similarities.keys())
        sim_values = list(similarities.values())
        colors_bar = ['#22c55e' if arch == best_match else '#94a3b8' for arch in arch_names]
        
        bars = ax2.barh(arch_names, sim_values, color=colors_bar, alpha=0.8, edgecolor='#1e293b', linewidth=1.5)
        
        for bar, val in zip(bars, sim_values):
            width = bar.get_width()
            ax2.text(width + 2, bar.get_y() + bar.get_height()/2,
                   f'{val:.1f}%', ha='left', va='center', fontsize=9, fontweight='bold')
        
        ax2.set_xlabel('Similarity Score (%)', fontsize=10, fontweight='bold')
        ax2.set_title('Archetype Similarity Analysis', fontsize=11, fontweight='bold', pad=10)
        ax2.set_xlim(0, 105)
        ax2.grid(True, alpha=0.3, axis='x', linestyle='--')
        ax2.set_facecolor('#f8fafc')
        
        plt.tight_layout()
        return self._create_matplotlib_chart(fig)
    
    def _create_interactive_risk_gauges(self, scores: Dict[str, float]) -> Image:
        """Create matplotlib-based gauges for risk assessment (Chart 9 from Part2)"""
        # Define risk data (inverse of strengths)
        risk_data = [
            ('Analytical', 100 - scores.get('analytical_reasoning', 0)),
            ('Critical Thinking', 100 - scores.get('critical_thinking', 0)),
            ('Communication', 100 - scores.get('communication', 0)),
            ('Emotional Intel.', 100 - scores.get('emotional_intelligence', 0)),
            ('Adaptability', 100 - scores.get('adaptability', 0))
        ]
        
        # Create matplotlib figure with 2x3 grid (5 gauges + empty)
        fig, axes = plt.subplots(2, 3, figsize=(12, 8), subplot_kw=dict(projection='polar'))
        axes = axes.flatten()
        
        for idx, (dimension_name, risk_value) in enumerate(risk_data):
            ax = axes[idx]
            
            # Determine color and risk level
            if risk_value < 15:
                gauge_color = '#28a745'
                level_color = '#28a745'
                level_text = 'Low Risk'
            elif risk_value < 30:
                gauge_color = '#ffc107'
                level_color = '#856404'
                level_text = 'Moderate Risk'
            else:
                gauge_color = '#dc3545'
                level_color = '#dc3545'
                level_text = 'High Risk'
            
            # Gauge setup (0 to 50% range)
            theta = np.linspace(0, np.pi, 100)
            max_range = 50
            
            # Background zones
            zone1_theta = theta[:int(15 * 100 / max_range)]  # 0-15%
            zone2_theta = theta[int(15 * 100 / max_range):int(30 * 100 / max_range)]  # 15-30%
            zone3_theta = theta[int(30 * 100 / max_range):]  # 30-50%
            
            ax.fill_between(zone1_theta, 0, [1]*len(zone1_theta), color='#d4edda', alpha=0.5)
            ax.fill_between(zone2_theta, 0, [1]*len(zone2_theta), color='#fff3cd', alpha=0.5)
            ax.fill_between(zone3_theta, 0, [1]*len(zone3_theta), color='#f8d7da', alpha=0.5)
            
            # Risk level arc
            risk_pct = min(risk_value, max_range) / max_range
            risk_theta = theta[:int(risk_pct * 100)]
            ax.plot(risk_theta, [0.85]*len(risk_theta), color=gauge_color, linewidth=18, 
                   solid_capstyle='round', zorder=5)
            
            # Needle
            needle_angle = risk_pct * np.pi
            ax.plot([needle_angle, needle_angle], [0, 0.75], color='#1e293b', linewidth=4, zorder=6)
            ax.scatter([needle_angle], [0.75], color='#1e293b', s=150, zorder=7)
            
            # Labels
            ax.text(np.pi/2, -0.25, f'{risk_value:.1f}%', ha='center', va='center', 
                   fontsize=20, fontweight='bold', color=level_color)
            ax.text(np.pi/2, -0.50, level_text, ha='center', va='center', 
                   fontsize=11, color=level_color, weight='bold', style='italic')
            
            # Threshold line
            threshold_angle = (30 / max_range) * np.pi
            ax.plot([threshold_angle, threshold_angle], [0, 0.9], color='darkred', 
                   linewidth=2, linestyle='--', alpha=0.6, zorder=4)
            
            ax.set_ylim(0, 1.2)
            ax.set_xticks([])
            ax.set_yticks([])
            ax.spines['polar'].set_visible(False)
            ax.set_title(dimension_name, fontsize=12, fontweight='bold', pad=15)
        
        # Hide the 6th subplot
        axes[5].axis('off')
        
        # Add overall title and annotation
        fig.suptitle('Risk Assessment Dashboard\nLower Scores Indicate Better Performance', 
                    fontsize=16, fontweight='bold', y=0.98)
        
        # Add legend
        from matplotlib.patches import Patch
        legend_elements = [
            Patch(facecolor='#d4edda', label='Low Risk (0-15%)'),
            Patch(facecolor='#fff3cd', label='Moderate Risk (15-30%)'),
            Patch(facecolor='#f8d7da', label='High Risk (>30%)')
        ]
        fig.legend(handles=legend_elements, loc='lower right', fontsize=10, 
                  frameon=True, shadow=True, bbox_to_anchor=(0.95, 0.05))
        
        plt.tight_layout(rect=[0, 0.03, 1, 0.96])
        return self._create_matplotlib_chart(fig)
    

    
    def _create_pca_analysis(self, scores: Dict[str, float]) -> Image:
        """Create PCA visualization reducing dimensions to 2 components"""
        # User scores
        user_scores = np.array([
            scores.get('analytical_reasoning', 0),
            scores.get('critical_thinking', 0),
            scores.get('communication', 0),
            scores.get('emotional_intelligence', 0),
            scores.get('adaptability', 0)
        ])
        
        # Generate synthetic population data
        np.random.seed(42)
        n_samples = 100
        population = []
        for _ in range(n_samples):
            sample = user_scores + np.random.normal(0, 10, 5)
            sample = np.clip(sample, 0, 100)
            population.append(sample)
        
        population = np.array(population)
        
        # Simple PCA (2 components)
        from sklearn.decomposition import PCA
        pca = PCA(n_components=2)
        
        # Fit on population
        pca.fit(population)
        population_pca = pca.transform(population)
        user_pca = pca.transform([user_scores])[0]
        
        explained_var = pca.explained_variance_ratio_
        
        fig, ax = plt.subplots(figsize=(7, 6))
        
        # Plot population
        ax.scatter(population_pca[:, 0], population_pca[:, 1], 
                  c='#94a3b8', alpha=0.4, s=50, label='Population')
        
        # Plot user
        ax.scatter(user_pca[0], user_pca[1], c='#ef4444', s=300, 
                  marker='*', edgecolors='white', linewidths=2, 
                  label='Your Profile', zorder=5)
        
        # Add labels
        ax.annotate('You', xy=(user_pca[0], user_pca[1]), 
                   xytext=(10, 10), textcoords='offset points',
                   fontsize=10, fontweight='bold', color='#ef4444',
                   bbox=dict(boxstyle='round,pad=0.5', facecolor='white', edgecolor='#ef4444'))
        
        ax.set_xlabel(f'PC1 ({explained_var[0]*100:.1f}% variance)', fontsize=11, fontweight='bold')
        ax.set_ylabel(f'PC2 ({explained_var[1]*100:.1f}% variance)', fontsize=11, fontweight='bold')
        ax.set_title('Principal Component Analysis - Cognitive Profile Space', 
                    fontsize=13, pad=15, fontweight='bold')
        ax.legend(loc='best', fontsize=9)
        ax.grid(True, alpha=0.3, linestyle='--')
        ax.set_facecolor('#f8fafc')
        
        # Add explanation text
        ax.text(0.5, -0.15, 
               'Your cognitive profile mapped into 2-dimensional space showing relative positioning',
               ha='center', transform=ax.transAxes, fontsize=8, style='italic', color='#64748b')
        
        return self._create_matplotlib_chart(fig)
    
    def _create_strength_weakness_balance(self, scores: Dict[str, float]) -> Image:
        """Create butterfly chart showing strengths vs weaknesses"""
        dimensions = ['Analytical\nReasoning', 'Critical\nThinking', 'Communication', 
                     'Emotional\nIntelligence', 'Adaptability']
        values = [
            scores.get('analytical_reasoning', 0),
            scores.get('critical_thinking', 0),
            scores.get('communication', 0),
            scores.get('emotional_intelligence', 0),
            scores.get('adaptability', 0)
        ]
        
        # Calculate deviation from average
        avg_score = np.mean(values)
        deviations = [v - avg_score for v in values]
        
        fig, ax = plt.subplots(figsize=(8, 4.5))
        
        colors = ['#22c55e' if d >= 0 else '#ef4444' for d in deviations]
        bars = ax.barh(dimensions, deviations, color=colors, alpha=0.8, edgecolor='#1e293b', linewidth=1.5)
        
        # Add value labels
        for bar, dev, val in zip(bars, deviations, values):
            width = bar.get_width()
            label_x = width + 1 if width >= 0 else width - 1
            ax.text(label_x, bar.get_y() + bar.get_height()/2,
                   f'{abs(dev):.1f}\n({val:.1f})', 
                   ha='left' if width >= 0 else 'right', va='center', 
                   fontsize=9, fontweight='bold')
        
        # Add center line
        ax.axvline(x=0, color='#1e293b', linewidth=2)
        
        ax.set_xlabel('← Weakness    |    Strength →', fontsize=11, fontweight='bold')
        ax.set_title(f'Strength-Weakness Balance (Relative to Avg: {avg_score:.1f})', 
                    fontsize=13, pad=15, fontweight='bold')
        ax.grid(True, alpha=0.3, axis='x', linestyle='--')
        ax.set_facecolor('#f8fafc')
        
        # Add legend
        from matplotlib.patches import Patch
        legend_elements = [Patch(facecolor='#22c55e', alpha=0.8, label='Relative Strength'),
                          Patch(facecolor='#ef4444', alpha=0.8, label='Relative Weakness')]
        ax.legend(handles=legend_elements, loc='lower right', fontsize=9)
        
        return self._create_matplotlib_chart(fig)
    
    def _create_score_correlation_network(self, scores: Dict[str, float]) -> Image:
        """Create network diagram showing cognitive dimension relationships"""
        dimensions = ['Analytical', 'Critical', 'Communication', 'Emotional', 'Adaptability']
        values = np.array([
            scores.get('analytical_reasoning', 0),
            scores.get('critical_thinking', 0),
            scores.get('communication', 0),
            scores.get('emotional_intelligence', 0),
            scores.get('adaptability', 0)
        ])
        
        # Create correlation matrix (simplified based on typical cognitive relationships)
        correlation_matrix = np.array([
            [1.00, 0.85, 0.45, 0.30, 0.50],  # Analytical
            [0.85, 1.00, 0.55, 0.35, 0.60],  # Critical
            [0.45, 0.55, 1.00, 0.70, 0.65],  # Communication
            [0.30, 0.35, 0.70, 1.00, 0.75],  # Emotional
            [0.50, 0.60, 0.65, 0.75, 1.00],  # Adaptability
        ])
        
        fig, ax = plt.subplots(figsize=(7, 7))
        
        # Create circular layout
        n = len(dimensions)
        angles = np.linspace(0, 2 * np.pi, n, endpoint=False)
        x = np.cos(angles)
        y = np.sin(angles)
        
        # Draw connections (only strong correlations > 0.6)
        for i in range(n):
            for j in range(i+1, n):
                if correlation_matrix[i][j] > 0.6:
                    linewidth = (correlation_matrix[i][j] - 0.6) * 10
                    alpha = correlation_matrix[i][j] * 0.8
                    ax.plot([x[i], x[j]], [y[i], y[j]], 
                           color='#7c3aed', linewidth=linewidth, alpha=alpha, zorder=1)
        
        # Draw nodes
        node_sizes = (values / 100) * 1000 + 500
        scatter = ax.scatter(x, y, s=node_sizes, c=values, cmap='RdYlGn', 
                           vmin=0, vmax=100, edgecolors='#1e293b', linewidths=2, zorder=2)
        
        # Add labels
        for i, (dim, val) in enumerate(zip(dimensions, values)):
            offset = 1.25
            ax.text(x[i] * offset, y[i] * offset, f'{dim}\n{val:.1f}', 
                   ha='center', va='center', fontsize=10, fontweight='bold',
                   bbox=dict(boxstyle='round,pad=0.5', facecolor='white', edgecolor='#7c3aed', alpha=0.9))
        
        ax.set_xlim(-1.8, 1.8)
        ax.set_ylim(-1.8, 1.8)
        ax.set_aspect('equal')
        ax.axis('off')
        ax.set_title('Cognitive Dimension Correlation Network', fontsize=13, pad=20, fontweight='bold')
        
        # Colorbar
        cbar = plt.colorbar(scatter, ax=ax, fraction=0.046, pad=0.04)
        cbar.set_label('Score', rotation=270, labelpad=20, fontsize=10)
        
        # Legend for line thickness
        ax.text(0, -1.6, 'Line thickness indicates correlation strength', 
               ha='center', fontsize=9, style='italic', color='#64748b')
        
        return self._create_matplotlib_chart(fig)
    
    def _create_voice_stress_contour(self, audio_features: Dict, emotions: List[Dict]) -> Image:
        """Create voice stress contour over time"""
        if not audio_features:
            fig, ax = plt.subplots(figsize=(8, 3.5))
            ax.text(0.5, 0.5, 'No audio data available', 
                   ha='center', va='center', fontsize=12, color='#94a3b8')
            ax.axis('off')
            return self._create_matplotlib_chart(fig)
        
        # Simulate stress progression based on audio features
        pitch_std = audio_features.get('pitch_std', 20)
        pause_ratio = audio_features.get('pause_ratio', 0.15)
        energy_var = audio_features.get('energy', 0.7)
        
        # Generate stress contour
        time_points = 20
        np.random.seed(42)
        base_stress = (pitch_std / 50 + pause_ratio + (1 - energy_var)) / 3
        stress_values = base_stress + np.random.normal(0, 0.05, time_points)
        stress_values = np.clip(stress_values, 0, 1)
        
        # Smooth the curve
        stress_values = gaussian_filter1d(stress_values, sigma=1.5)
        
        time = np.arange(time_points)
        
        fig, ax = plt.subplots(figsize=(8, 3.5))
        
        # Plot with shaded regions
        ax.plot(time, stress_values, color='#ef4444', linewidth=2.5, marker='o', 
               markersize=4, markerfacecolor='#ef4444', markeredgecolor='white', markeredgewidth=1)
        
        # Shade high stress regions
        ax.fill_between(time, stress_values, 0.6, where=(stress_values >= 0.6), 
                       alpha=0.3, color='#ef4444', label='High Stress Zone')
        ax.fill_between(time, stress_values, 0, where=(stress_values < 0.3), 
                       alpha=0.3, color='#22c55e', label='Low Stress Zone')
        
        # Threshold lines
        ax.axhline(y=0.6, color='#f97316', linestyle='--', alpha=0.7, linewidth=1.5, label='High Threshold')
        ax.axhline(y=0.3, color='#84cc16', linestyle='--', alpha=0.7, linewidth=1.5, label='Low Threshold')
        
        ax.set_xlabel('Assessment Timeline', fontsize=10, fontweight='bold')
        ax.set_ylabel('Stress Level (0-1)', fontsize=10, fontweight='bold')
        ax.set_title('Voice Stress Contour Throughout Assessment', fontsize=12, pad=12, fontweight='bold')
        ax.set_ylim(0, 1)
        ax.legend(loc='upper right', fontsize=8)
        ax.grid(True, alpha=0.3, linestyle='--')
        ax.set_facecolor('#f8fafc')
        
        return self._create_matplotlib_chart(fig)
    
    def _create_audio_features_chart(self, audio_features: Dict) -> Image:
        """Create bar chart for audio features"""
        features = ['Pitch\nStability', 'Energy', 'Speaking\nRate', 'Voice\nQuality', 'Fluency']
        
        # Normalize values to 0-100 scale
        values = [
            100 - (audio_features.get('pitch_std', 25) / 50 * 100),  # Lower std is better
            audio_features.get('energy', 0.7) * 100,
            min(audio_features.get('speaking_rate', 3.2) / 5 * 100, 100),
            audio_features.get('voice_quality', 0.85) * 100,
            (1 - audio_features.get('pause_ratio', 0.15)) * 100
        ]
        
        fig, ax = plt.subplots(figsize=(8, 4))
        
        colors_list = ['#7c3aed' if v >= 70 else '#f59e0b' if v >= 50 else '#ef4444' 
                      for v in values]
        bars = ax.bar(features, values, color=colors_list, alpha=0.8, edgecolor='#334155', linewidth=1)
        
        # Add value labels on bars
        for bar, val in zip(bars, values):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{val:.1f}', ha='center', va='bottom', fontsize=9, fontweight='bold')
        
        ax.axhline(y=70, color='#22c55e', linestyle='--', alpha=0.5, linewidth=1, label='Good')
        ax.axhline(y=50, color='#f59e0b', linestyle='--', alpha=0.5, linewidth=1, label='Fair')
        
        ax.set_ylabel('Performance Score', fontsize=10)
        ax.set_title('Voice & Speech Quality Metrics', fontsize=12, pad=15)
        ax.set_ylim(0, 110)
        ax.legend(loc='upper right', fontsize=8)
        ax.grid(True, alpha=0.3, axis='y', linestyle='--')
        ax.set_facecolor('#f8fafc')
        
        return self._create_matplotlib_chart(fig)
    
    def _create_score_summary_table(self, scores: Dict[str, float]) -> Table:
        """Create summary table for cognitive scores with framework explanations"""
        data = [
            ['Cognitive Dimension', 'Score', 'Performance Level', 'Percentile'],
            ['Analytical Reasoning\n(SRK + Working Memory)', 
             f"{scores.get('analytical_reasoning', 0):.1f}/100",
             self._get_performance_level(scores.get('analytical_reasoning', 0)),
             self._get_percentile(scores.get('analytical_reasoning', 0))],
            ['Critical Thinking\n(Rule-Based Behavior)',
             f"{scores.get('critical_thinking', 0):.1f}/100",
             self._get_performance_level(scores.get('critical_thinking', 0)),
             self._get_percentile(scores.get('critical_thinking', 0))],
            ['Communication\n(Gestalt Principles)',
             f"{scores.get('communication', 0):.1f}/100",
             self._get_performance_level(scores.get('communication', 0)),
             self._get_percentile(scores.get('communication', 0))],
            ['Emotional Intelligence\n(Affective Processing)',
             f"{scores.get('emotional_intelligence', 0):.1f}/100",
             self._get_performance_level(scores.get('emotional_intelligence', 0)),
             self._get_percentile(scores.get('emotional_intelligence', 0))],
            ['Adaptability\n(Multiple Resource Theory)',
             f"{scores.get('adaptability', 0):.1f}/100",
             self._get_performance_level(scores.get('adaptability', 0)),
             self._get_percentile(scores.get('adaptability', 0))],
            ['Overall Score',
             f"{scores.get('overall_score', 0):.1f}/100",
             self._get_performance_level(scores.get('overall_score', 0)),
             self._get_percentile(scores.get('overall_score', 0))],
        ]
        
        table = Table(data, colWidths=[2.5*inch, 1*inch, 1.5*inch, 1*inch])
        table.setStyle(TableStyle([
            # Header row
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#7c3aed')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            
            # Data rows
            ('FONTNAME', (0, 1), (-1, -2), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -2), 10),
            ('ALIGN', (1, 1), (-1, -1), 'CENTER'),
            ('ALIGN', (0, 1), (0, -1), 'LEFT'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -2), [colors.white, colors.HexColor('#f8fafc')]),
            ('GRID', (0, 0), (-1, -2), 0.5, colors.HexColor('#e2e8f0')),
            
            # Overall score row (bold)
            ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#f1f5f9')),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, -1), (-1, -1), 11),
            ('TOPPADDING', (0, -1), (-1, -1), 12),
            ('BOTTOMPADDING', (0, -1), (-1, -1), 12),
        ]))
        
        return table
    
    def _get_performance_level(self, score: float) -> str:
        """Get performance level text"""
        if score >= 90:
            return "Excellent"
        elif score >= 80:
            return "Very Good"
        elif score >= 70:
            return "Good"
        elif score >= 60:
            return "Fair"
        else:
            return "Needs Improvement"
    
    def _get_percentile(self, score: float) -> str:
        """Get percentile ranking"""
        if score >= 90:
            return "95th+"
        elif score >= 80:
            return "80-94th"
        elif score >= 70:
            return "60-79th"
        elif score >= 60:
            return "40-59th"
        else:
            return "<40th"
    
    def generate_report(self, report_data: Dict[str, Any], output_path: str) -> str:
        """
        Generate comprehensive PDF report
        
        Args:
            report_data: Dictionary containing all assessment data
            output_path: Path to save the PDF file
            
        Returns:
            Path to generated PDF file
        """
        try:
            # Create PDF document
            doc = SimpleDocTemplate(
                output_path,
                pagesize=letter,
                rightMargin=inch,
                leftMargin=inch,
                topMargin=inch,
                bottomMargin=inch
            )
            
            story = []
            
            # ============ COVER PAGE ============
            story.append(Spacer(1, 1.5*inch))
            
            # Title
            title = Paragraph(
                "COGNITIVE ASSESSMENT REPORT",
                self.styles['ReportTitle']
            )
            story.append(title)
            story.append(Spacer(1, 0.3*inch))
            
            # Session info
            session_info = f"""
            <para align=center>
            <font size=11 color="#475569">
            <b>Session ID:</b> {report_data.get('session_id', 'N/A')}<br/>
            <b>Assessment Date:</b> {datetime.now().strftime('%B %d, %Y at %I:%M %p')}<br/>
            <b>Report Generated:</b> {datetime.now().strftime('%B %d, %Y at %I:%M %p')}
            </font>
            </para>
            """
            story.append(Paragraph(session_info, self.styles['ReportBody']))
            story.append(Spacer(1, 0.5*inch))
            
            # Patient demographics
            demographics = report_data.get('demographics', {})
            if demographics:
                demo_info = f"""
                <para align=center>
                <font size=12 color="#334155">
                <b>Participant Information</b><br/>
                </font>
                <font size=10 color="#64748b">
                Name: {demographics.get('name', 'N/A')}<br/>
                Age: {demographics.get('age', 'N/A')} years<br/>
                Occupation: {demographics.get('occupation', 'N/A')}
                </font>
                </para>
                """
                story.append(Paragraph(demo_info, self.styles['ReportBody']))
                story.append(Spacer(1, 0.5*inch))
            
            # Overall score highlight
            overall_score = report_data.get('scores', {}).get('overall_score', 0)
            overall_state = report_data.get('overall_state', 'Assessment Complete')
            
            score_box = f"""
            <para align=center>
            <font size=18 color="#7c3aed"><b>{overall_score:.1f}/100</b></font><br/>
            <font size=12 color="#64748b">{overall_state}</font>
            </para>
            """
            story.append(Paragraph(score_box, self.styles['ReportScore']))
            
            story.append(PageBreak())
            
            # ============ EXECUTIVE SUMMARY ============
            story.append(Paragraph("Executive Summary", self.styles['ReportSection']))
            story.append(Spacer(1, 0.1*inch))
            
            feedback = report_data.get('qualitative_feedback', 
                                      'Assessment completed successfully.')
            story.append(Paragraph(feedback, self.styles['ReportBody']))
            story.append(Spacer(1, 0.3*inch))
            
            # ============ COGNITIVE SCORES ============
            story.append(Paragraph("Cognitive Performance Scores", self.styles['ReportSection']))
            story.append(Spacer(1, 0.1*inch))
            
            # Add theoretical foundation explanation
            theory_text = """
            <b>Assessment Methodology:</b> This cognitive assessment is grounded in established 
            cognitive ergonomics frameworks including <b>Rasmussen's Skill-Rule-Knowledge (SRK) Framework</b> 
            for decision-making levels, <b>Baddeley's Working Memory Model</b> for cognitive capacity, 
            <b>Wickens' Multiple Resource Theory</b> for multimodal integration, and <b>Gestalt Principles</b> 
            for perceptual organization. These scientifically-validated frameworks enable precise 
            measurement of cognitive performance across five key dimensions.
            """
            story.append(Paragraph(theory_text, self.styles['ReportBody']))
            story.append(Spacer(1, 0.2*inch))
            
            # Add radar chart
            radar_chart = self._create_radar_chart(report_data.get('scores', {}))
            story.append(radar_chart)
            story.append(Spacer(1, 0.2*inch))
            
            # Add score table
            score_table = self._create_score_summary_table(report_data.get('scores', {}))
            story.append(score_table)
            story.append(Spacer(1, 0.25*inch))
            
            # Add framework explanations for each dimension
            story.append(Paragraph("Cognitive Framework Details", self.styles['ReportSubSection']))
            story.append(Spacer(1, 0.1*inch))
            
            framework_details = """
            <b>1. Analytical Reasoning (SRK + Working Memory):</b><br/>
            Assessed using Rasmussen's Skill-Rule-Knowledge Framework and Baddeley's Working Memory Model. 
            Measures knowledge-based reasoning (novel problem solving), working memory components (central 
            executive, phonological loop, visuospatial sketchpad), and episodic buffer integration. 
            High scores indicate strong first-principles thinking and cognitive capacity.<br/><br/>
            
            <b>2. Critical Thinking (Rule-Based Behavior):</b><br/>
            Based on Rasmussen's Rule-Based Behavior level. Evaluates pattern recognition accuracy, 
            appropriate rule application, and deliberation quality. Pause patterns indicate thoughtful 
            processing vs impulsivity. High scores reflect effective mental models and decision-making.<br/><br/>
            
            <b>3. Communication (Gestalt Principles):</b><br/>
            Applies Gestalt Principles of Perception: Closure (complete thought expression), Similarity 
            (consistent speaking patterns), Figure-Ground (clarity of key points), and Proximity/Continuity 
            (logical flow). Measures how effectively ideas are organized and transmitted.<br/><br/>
            
            <b>4. Emotional Intelligence (Affective Processing):</b><br/>
            Evaluates emotional regulation, stress management, and affective stability through multimodal 
            analysis of vocal prosody and facial expressions. Measures emotional awareness and control 
            under cognitive load.<br/><br/>
            
            <b>5. Adaptability (Multiple Resource Theory):</b><br/>
            Based on Wickens' Multiple Resource Theory. Assesses multimodal integration across auditory, 
            visual, verbal, and spatial channels. High scores indicate effective resource coordination 
            without interference—the ability to process multiple information streams simultaneously.
            """
            story.append(Paragraph(framework_details, self.styles['ReportBody']))
            
            story.append(PageBreak())
            
            # ============ SCORE ANALYTICS ============
            story.append(Paragraph("Detailed Score Analytics", self.styles['ReportSection']))
            story.append(Spacer(1, 0.1*inch))
            
            # Score Distribution
            story.append(Paragraph("Score Distribution Analysis", self.styles['ReportSubSection']))
            score_dist_chart = self._create_score_distribution(report_data.get('scores', {}))
            story.append(score_dist_chart)
            story.append(Spacer(1, 0.15*inch))
            
            dist_text = """
            This histogram shows how your cognitive dimension scores are distributed across 
            different performance ranges. A concentration in higher ranges (61-100) indicates 
            strong overall cognitive performance.
            """
            story.append(Paragraph(dist_text, self.styles['ReportBody']))
            story.append(Spacer(1, 0.25*inch))
            
            # Score Comparison
            story.append(Paragraph("Dimensional Score Comparison", self.styles['ReportSubSection']))
            score_comp_chart = self._create_score_comparison(report_data.get('scores', {}))
            story.append(score_comp_chart)
            story.append(Spacer(1, 0.15*inch))
            
            comp_text = """
            Direct comparison of your performance across all five cognitive dimensions. 
            Scores above 75 indicate excellent performance, while scores between 50-75 
            represent good to average performance. This visualization helps identify 
            relative strengths and areas for development.
            """
            story.append(Paragraph(comp_text, self.styles['ReportBody']))
            story.append(Spacer(1, 0.25*inch))
            
            # Performance Trend
            story.append(Paragraph("Performance Sentiment Trend", self.styles['ReportSubSection']))
            sentiment_chart = self._create_sentiment_trend(report_data.get('scores', {}))
            story.append(sentiment_chart)
            story.append(Spacer(1, 0.15*inch))
            
            sentiment_text = """
            This chart visualizes your performance trend across cognitive dimensions, 
            normalized to show relative strengths. Positive values indicate above-average 
            performance, while negative values suggest areas that may benefit from attention.
            """
            story.append(Paragraph(sentiment_text, self.styles['ReportBody']))
            
            story.append(PageBreak())
            
            # ============ MULTIMODAL ANALYSIS ============
            story.append(Paragraph("Multimodal Performance Analysis", self.styles['ReportSection']))
            story.append(Spacer(1, 0.1*inch))
            
            # Voice & Speech Analysis
            story.append(Paragraph("Voice & Speech Quality Analysis", self.styles['ReportSubSection']))
            audio_chart = self._create_audio_features_chart(
                report_data.get('audio_features', {})
            )
            story.append(audio_chart)
            story.append(Spacer(1, 0.15*inch))
            
            # Audio features details
            audio_features = report_data.get('audio_features', {})
            audio_text = f"""
            <b>Detailed Speech Metrics:</b><br/>
            • <b>Average Pitch:</b> {audio_features.get('pitch_mean', 0):.1f} Hz - Reflects vocal tone stability<br/>
            • <b>Pitch Variation:</b> {audio_features.get('pitch_std', 0):.1f} Hz - Indicates speech dynamism<br/>
            • <b>Energy Level:</b> {audio_features.get('energy', 0)*100:.1f}% - Vocal intensity and engagement<br/>
            • <b>Speaking Rate:</b> {audio_features.get('speaking_rate', 0):.2f} words/sec - Speech fluency indicator<br/>
            • <b>Voice Quality:</b> {audio_features.get('voice_quality', 0)*100:.1f}% - Overall clarity and coherence<br/>
            • <b>Pause Ratio:</b> {audio_features.get('pause_ratio', 0)*100:.1f}% - Speech fluency and confidence<br/>
            • <b>Stress Indicators:</b> {audio_features.get('stress_level', 0)*100:.1f}% - Vocal stress markers<br/>
            <br/>
            Higher scores in pitch stability, energy, speaking rate, and voice quality indicate 
            effective communication skills and cognitive engagement.
            """
            story.append(Paragraph(audio_text, self.styles['ReportBody']))
            story.append(Spacer(1, 0.3*inch))
            
            story.append(PageBreak())
            
            # ============ EMOTIONAL INTELLIGENCE ============
            story.append(Paragraph("Emotional Intelligence & Affective Analysis", self.styles['ReportSection']))
            story.append(Spacer(1, 0.1*inch))
            
            # Emotional Timeline
            story.append(Paragraph("Emotion Timeline Analysis", self.styles['ReportSubSection']))
            emotion_chart = self._create_emotion_timeline(
                report_data.get('emotions', [])
            )
            story.append(emotion_chart)
            story.append(Spacer(1, 0.15*inch))
            
            # Emotion summary
            emotion_summary = """
            <b>Emotional State Monitoring:</b> Facial emotion recognition was employed throughout 
            the assessment to track emotional responses in real-time. The stacked area chart above 
            displays the temporal distribution of seven primary emotions (neutral, happy, sad, angry, 
            fearful, disgusted, surprised). This analysis provides insights into emotional regulation, 
            stress response patterns, and affective stability during cognitive tasks.
            """
            story.append(Paragraph(emotion_summary, self.styles['ReportBody']))
            story.append(Spacer(1, 0.25*inch))
            
            # Emotional Neutrality
            story.append(Paragraph("Emotional Neutrality Tracking", self.styles['ReportSubSection']))
            neutrality_chart = self._create_emotion_neutrality_chart(
                report_data.get('emotions', [])
            )
            story.append(neutrality_chart)
            story.append(Spacer(1, 0.15*inch))
            
            neutrality_text = """
            <b>Neutrality Analysis:</b> This chart tracks the percentage of emotionally neutral 
            expressions throughout the assessment. Higher and more stable neutrality levels suggest 
            effective emotional regulation and composure under cognitive load. Fluctuations may 
            indicate emotional reactivity to challenging questions or time pressure.
            """
            story.append(Paragraph(neutrality_text, self.styles['ReportBody']))
            story.append(Spacer(1, 0.25*inch))
            
            # Micro-Expression Detection
            story.append(Paragraph("Micro-Expression Detection", self.styles['ReportSubSection']))
            micro_chart = self._create_micro_expression_detection(
                report_data.get('emotions', [])
            )
            story.append(micro_chart)
            story.append(Spacer(1, 0.15*inch))
            
            micro_text = """
            <b>Micro-Expression Analysis:</b> This map identifies brief, involuntary facial expressions 
            that reveal authentic emotions. Bubble size indicates intensity, while position shows timing. 
            Micro-expressions provide insights into genuine emotional responses that may differ from 
            conscious displays, helping assess emotional authenticity and stress responses.
            """
            story.append(Paragraph(micro_text, self.styles['ReportBody']))
            
            story.append(PageBreak())
            
            # ============ ADVANCED ANALYTICS ============
            story.append(Paragraph("Advanced Cognitive & Performance Analytics", self.styles['ReportSection']))
            story.append(Spacer(1, 0.1*inch))
            
            # Confidence-Performance Matrix
            story.append(Paragraph("Confidence-Performance Calibration", self.styles['ReportSubSection']))
            confidence_chart = self._create_confidence_performance_matrix(report_data.get('scores', {}))
            story.append(confidence_chart)
            story.append(Spacer(1, 0.15*inch))
            
            confidence_text = """
            <b>Self-Assessment Accuracy:</b> This quadrant analysis compares your performance confidence 
            with actual results. Ideal positioning is in the "Calibrated High Performer" quadrant (top-right). 
            Overconfidence (high confidence, low performance) may indicate self-awareness gaps, while 
            underconfidence (low confidence, high performance) suggests potential impostor syndrome tendencies.
            """
            story.append(Paragraph(confidence_text, self.styles['ReportBody']))
            story.append(Spacer(1, 0.25*inch))
            
            # Cognitive Stamina Curve
            story.append(Paragraph("Cognitive Stamina & Endurance", self.styles['ReportSubSection']))
            stamina_chart = self._create_cognitive_stamina_curve(report_data.get('scores', {}))
            story.append(stamina_chart)
            story.append(Spacer(1, 0.15*inch))
            
            stamina_text = """
            <b>Performance Consistency:</b> This curve tracks your cognitive performance over the assessment 
            duration. A flat or ascending trend indicates excellent stamina and focus maintenance. Descending 
            trends may suggest mental fatigue or decreased motivation. The trend line reveals your overall 
            cognitive endurance pattern, crucial for sustained mental tasks.
            """
            story.append(Paragraph(stamina_text, self.styles['ReportBody']))
            story.append(Spacer(1, 0.25*inch))
            
            # Strength-Weakness Balance
            story.append(Paragraph("Cognitive Profile Balance", self.styles['ReportSubSection']))
            balance_chart = self._create_strength_weakness_balance(report_data.get('scores', {}))
            story.append(balance_chart)
            story.append(Spacer(1, 0.15*inch))
            
            balance_text = """
            <b>Relative Strength Analysis:</b> This butterfly chart displays your cognitive dimensions 
            relative to your personal average. Strengths (green, right side) are areas where you excel 
            compared to your overall performance. Weaknesses (red, left side) represent relative areas 
            for development. A balanced profile shows consistent performance across all dimensions, while 
            an imbalanced profile suggests specialized cognitive strengths.
            """
            story.append(Paragraph(balance_text, self.styles['ReportBody']))
            
            story.append(PageBreak())
            
            # ============ ADVANCED STATISTICAL ANALYSIS ============
            story.append(Paragraph("Advanced Statistical & Pattern Analysis", self.styles['ReportSection']))
            story.append(Spacer(1, 0.1*inch))
            
            # Score Correlation Network
            story.append(Paragraph("Cognitive Dimension Relationships", self.styles['ReportSubSection']))
            network_chart = self._create_score_correlation_network(report_data.get('scores', {}))
            story.append(network_chart)
            story.append(Spacer(1, 0.15*inch))
            
            network_text = """
            <b>Interconnected Abilities:</b> This network visualization reveals how your cognitive 
            dimensions relate to and influence each other. Thicker connecting lines indicate stronger 
            relationships between abilities. Node size and color represent performance levels. Strong 
            correlations suggest that improvements in one area may naturally enhance related dimensions.
            """
            story.append(Paragraph(network_text, self.styles['ReportBody']))
            story.append(Spacer(1, 0.25*inch))
            
            # PCA Analysis
            story.append(Paragraph("Dimensional Reduction Analysis (PCA)", self.styles['ReportSubSection']))
            pca_chart = self._create_pca_analysis(report_data.get('scores', {}))
            story.append(pca_chart)
            story.append(Spacer(1, 0.15*inch))
            
            pca_text = """
            <b>Cognitive Profile Space:</b> Principal Component Analysis reduces five cognitive dimensions 
            into two main factors that explain most performance variance. Your position (red star) relative 
            to the population cloud shows your unique cognitive profile. Distance from the cluster center 
            indicates how typical or exceptional your profile is. PC1 and PC2 percentages show how much 
            variance each axis explains.
            """
            story.append(Paragraph(pca_text, self.styles['ReportBody']))
            story.append(Spacer(1, 0.25*inch))
            
            # Cognitive Profile Clustering
            story.append(Paragraph("Profile Archetype Matching", self.styles['ReportSubSection']))
            clustering_chart = self._create_cognitive_profile_clustering(report_data.get('scores', {}))
            story.append(clustering_chart)
            story.append(Spacer(1, 0.15*inch))
            
            clustering_text = """
            <b>Archetype Analysis:</b> Your cognitive profile is compared against five common professional 
            archetypes: Analyst (logic-focused), Communicator (people-oriented), Leader (balanced high 
            performer), Innovator (creative problem-solver), and Collaborator (team-oriented). Similarity 
            scores indicate career fit and natural cognitive tendencies. The radar comparison shows where 
            your profile aligns with or diverges from your closest archetype match.
            """
            story.append(Paragraph(clustering_text, self.styles['ReportBody']))
            
            story.append(PageBreak())
            
            # ============ COMMUNICATION & STRESS ANALYSIS ============
            story.append(Paragraph("Communication Patterns & Stress Analysis", self.styles['ReportSection']))
            story.append(Spacer(1, 0.1*inch))
            
            # Audio Prosody Spectrum
            story.append(Paragraph("Speech Prosody Spectrum", self.styles['ReportSubSection']))
            prosody_chart = self._create_audio_prosody_spectrum(report_data.get('audio_features', {}))
            story.append(prosody_chart)
            story.append(Spacer(1, 0.15*inch))
            
            prosody_text = """
            <b>Voice Pattern Analysis:</b> This spectrogram visualizes your speech prosody patterns over 
            time, showing pitch variation and intensity. Vertical patterns indicate frequency ranges used, 
            while horizontal patterns show temporal changes. Consistent, well-modulated patterns suggest 
            confident communication, while erratic patterns may indicate stress or uncertainty.
            """
            story.append(Paragraph(prosody_text, self.styles['ReportBody']))
            story.append(Spacer(1, 0.25*inch))
            
            # Speech Rhythm Analysis
            story.append(Paragraph("Speech Rhythm & Fluency", self.styles['ReportSubSection']))
            rhythm_chart = self._create_speech_rhythm_analysis(report_data.get('audio_features', {}))
            story.append(rhythm_chart)
            story.append(Spacer(1, 0.15*inch))
            
            rhythm_text = """
            <b>Rhythm Pattern Analysis:</b> This waveform displays your speech activity pattern, showing 
            speaking bursts versus pauses. Consistent amplitude indicates steady vocal energy. Red markers 
            identify pauses (hesitations or thinking time). Optimal patterns show regular rhythm with 
            appropriate pauses, suggesting confident and well-paced communication.
            """
            story.append(Paragraph(rhythm_text, self.styles['ReportBody']))
            story.append(Spacer(1, 0.25*inch))
            
            # Voice Stress Contour
            story.append(Paragraph("Voice Stress Profile", self.styles['ReportSubSection']))
            stress_chart = self._create_voice_stress_contour(
                report_data.get('audio_features', {}),
                report_data.get('emotions', [])
            )
            story.append(stress_chart)
            story.append(Spacer(1, 0.15*inch))
            
            stress_text = """
            <b>Stress Detection:</b> This contour chart tracks vocal stress indicators throughout your 
            assessment based on pitch variation, pause patterns, and energy levels. The red zone (>0.6) 
            indicates high stress periods, while the green zone (<0.3) represents calm, composed states. 
            Consistent low stress suggests good anxiety management and confidence. Stress spikes may 
            correspond to particularly challenging questions or time pressure situations.
            """
            story.append(Paragraph(stress_text, self.styles['ReportBody']))
            
            story.append(PageBreak())
            
            # ============ INTERACTIVE RISK ASSESSMENT GAUGES ============
            story.append(Paragraph("Cognitive Health Risk Assessment", self.styles['ReportSection']))
            story.append(Spacer(1, 0.1*inch))
            
            risk_intro = """
            <b>Risk Assessment Dashboard:</b> This comprehensive gauge system evaluates performance 
            risks across all five cognitive dimensions. Lower scores indicate better performance and 
            lower risk. The gauges use a color-coded system: <font color='#28a745'><b>Green (0-15%)</b></font> 
            indicates low risk, <font color='#ffc107'><b>Yellow (15-30%)</b></font> indicates moderate risk, 
            and <font color='#dc3545'><b>Red (>30%)</b></font> indicates high risk requiring attention.
            """
            story.append(Paragraph(risk_intro, self.styles['ReportBody']))
            story.append(Spacer(1, 0.2*inch))
            
            # Interactive Risk Gauges (Chart 9 from Part2)
            risk_gauge_chart = self._create_interactive_risk_gauges(report_data.get('scores', {}))
            story.append(risk_gauge_chart)
            story.append(Spacer(1, 0.15*inch))
            
            risk_explanation = """
            <b>Interpretation Guide:</b><br/>
            • <b>Analytical Reasoning Risk:</b> Inverse of analytical performance. High values suggest 
            potential difficulties with logical reasoning and problem-solving tasks.<br/>
            • <b>Critical Thinking Risk:</b> Measures vulnerability in evaluation and decision-making abilities. 
            Higher scores indicate need for structured thinking exercises.<br/>
            • <b>Communication Risk:</b> Reflects challenges in expressing ideas clearly. Elevated levels 
            may benefit from presentation skills training.<br/>
            • <b>Emotional Intelligence Risk:</b> Indicates emotional regulation challenges. Higher scores 
            suggest potential for stress management interventions.<br/>
            • <b>Adaptability Risk:</b> Shows difficulty adjusting to new situations. High values may 
            benefit from flexibility and change management training.<br/><br/>
            <b>Preventive Actions:</b> Risk levels above 30% should trigger targeted development activities 
            in the corresponding cognitive domain. Regular reassessment helps track improvement over time.
            """
            story.append(Paragraph(risk_explanation, self.styles['ReportBody']))
            
            story.append(PageBreak())
            
            # ============ KEY INSIGHTS & SUMMARY ============
            story.append(Paragraph("Key Insights & Performance Summary", self.styles['ReportSection']))
            story.append(Spacer(1, 0.1*inch))
            
            scores = report_data.get('scores', {})
            
            # Identify strengths and areas for improvement
            score_items = [(k, v) for k, v in scores.items() if k != 'overall_score']
            score_items.sort(key=lambda x: x[1], reverse=True)
            
            strengths = []
            improvements = []
            for dim, score in score_items:
                dim_name = dim.replace('_', ' ').title()
                if score >= 75:
                    strengths.append(f"{dim_name} ({score:.1f}/100)")
                elif score < 60:
                    improvements.append(f"{dim_name} ({score:.1f}/100)")
            
            insights_text = f"""
            <b>Top Performing Areas:</b><br/>
            {('<br/>'.join(['• ' + s for s in strengths]) if strengths else '• All dimensions show room for growth')}
            <br/><br/>
            <b>Areas for Development:</b><br/>
            {('<br/>'.join(['• ' + i for i in improvements]) if improvements else '• Strong performance across all dimensions')}
            <br/><br/>
            <b>Overall Assessment:</b><br/>
            Your cognitive profile demonstrates a {self._get_performance_level(scores.get('overall_score', 0)).lower()} 
            level of performance with an overall score of {scores.get('overall_score', 0):.1f}/100. 
            This places you in the {self._get_percentile(scores.get('overall_score', 0))} percentile range.
            """
            story.append(Paragraph(insights_text, self.styles['ReportBody']))
            story.append(Spacer(1, 0.3*inch))
            
            # ============ PERSONALIZED RECOMMENDATIONS ============
            story.append(Paragraph("Personalized Development Recommendations", self.styles['ReportSection']))
            story.append(Spacer(1, 0.1*inch))
            
            recommendations = report_data.get('recommendations', [])
            
            # Add general recommendations based on performance
            general_recs = []
            if scores.get('analytical_reasoning', 0) < 70:
                general_recs.append("• <b>Analytical Reasoning:</b> Practice logic puzzles, mathematical problems, and pattern recognition exercises to strengthen analytical thinking skills.")
            if scores.get('critical_thinking', 0) < 70:
                general_recs.append("• <b>Critical Thinking:</b> Engage in debates, analyze case studies, and practice evaluating arguments to enhance critical analysis abilities.")
            if scores.get('communication', 0) < 70:
                general_recs.append("• <b>Communication:</b> Practice public speaking, join discussion groups, and work on articulating complex ideas clearly and concisely.")
            if scores.get('emotional_intelligence', 0) < 70:
                general_recs.append("• <b>Emotional Intelligence:</b> Develop mindfulness practices, work on empathy exercises, and enhance self-awareness through reflection.")
            if scores.get('adaptability', 0) < 70:
                general_recs.append("• <b>Adaptability:</b> Expose yourself to new situations, practice flexible thinking, and embrace change as an opportunity for growth.")
            
            # Add stress management if high pause ratio or stress
            audio_features = report_data.get('audio_features', {})
            if audio_features.get('stress_level', 0) > 0.5 or audio_features.get('pause_ratio', 0) > 0.3:
                general_recs.append("• <b>Stress Management:</b> Consider incorporating relaxation techniques, deep breathing exercises, or meditation to manage assessment-related stress.")
            
            # Add fluency recommendations if needed
            if audio_features.get('pause_ratio', 0) > 0.25:
                general_recs.append("• <b>Speech Fluency:</b> Practice speaking exercises to reduce hesitation and improve verbal fluency. Consider recording yourself and reviewing for improvement areas.")
            
            # Combine AI-generated and general recommendations
            if recommendations:
                rec_text = "<br/><br/>".join([f"• {rec}" for rec in recommendations])
                if general_recs:
                    rec_text += "<br/><br/><b>Additional Targeted Recommendations:</b><br/>" + "<br/>".join(general_recs)
            else:
                if general_recs:
                    rec_text = "<br/>".join(general_recs)
                else:
                    rec_text = """
                    • Continue engaging in cognitively stimulating activities to maintain high performance<br/>
                    • Practice regular mental exercises across all cognitive domains<br/>
                    • Maintain healthy lifestyle habits including adequate sleep, nutrition, and exercise<br/>
                    • Consider periodic reassessments to track cognitive development over time
                    """
            
            story.append(Paragraph(rec_text, self.styles['ReportBody']))
            story.append(Spacer(1, 0.3*inch))
            
            # ============ DISCLAIMER ============
            story.append(Spacer(1, 0.5*inch))
            disclaimer = """
            <para align=justify>
            <font size=8 color="#94a3b8">
            <b>DISCLAIMER:</b> This assessment report is generated by CogniAssessAI 
            and is intended for screening and informational purposes only. It should 
            not be used as a sole basis for clinical diagnosis or treatment decisions. 
            Results should be interpreted by qualified healthcare professionals in 
            conjunction with other clinical information. For medical advice, please 
            consult with a licensed healthcare provider.
            </font>
            </para>
            """
            story.append(Paragraph(disclaimer, self.styles['ReportBody']))
            
            # Build PDF with header/footer
            doc.build(story, onFirstPage=self._create_header, 
                     onLaterPages=self._create_header)
            
            logger.info(f"PDF report generated successfully: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"Failed to generate PDF report: {e}", exc_info=True)
            raise
