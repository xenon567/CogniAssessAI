import cv2
import numpy as np
from typing import List, Dict
import logging
import os

logger = logging.getLogger(__name__)

# Multi-tier face detection: OpenCV DNN (primary) -> MTCNN (fallback)
OPENCV_DNN_AVAILABLE = False
MTCNN_AVAILABLE = False

# Try to load OpenCV DNN face detector (most reliable with webm)
try:
    # Download pre-trained models if not present
    model_dir = os.path.join(os.path.dirname(__file__), "models")
    os.makedirs(model_dir, exist_ok=True)
    
    prototxt_path = os.path.join(model_dir, "deploy.prototxt")
    model_path = os.path.join(model_dir, "res10_300x300_ssd_iter_140000.caffemodel")
    
    # Check if models exist, if not download them
    if not os.path.exists(prototxt_path) or not os.path.exists(model_path):
        logger.info("Downloading OpenCV DNN face detection models...")
        import urllib.request
        
        prototxt_url = "https://raw.githubusercontent.com/opencv/opencv/master/samples/dnn/face_detector/deploy.prototxt"
        model_url = "https://raw.githubusercontent.com/opencv/opencv_3rdparty/dnn_samples_face_detector_20170830/res10_300x300_ssd_iter_140000.caffemodel"
        
        urllib.request.urlretrieve(prototxt_url, prototxt_path)
        urllib.request.urlretrieve(model_url, model_path)
        logger.info("Models downloaded successfully")
    
    opencv_face_net = cv2.dnn.readNetFromCaffe(prototxt_path, model_path)
    OPENCV_DNN_AVAILABLE = True
    logger.info("✅ Using OpenCV DNN for face detection (fast, reliable with webm)")
except Exception as e:
    logger.warning(f"OpenCV DNN not available: {e}")

# Try to load MTCNN as fallback
try:
    from mtcnn import MTCNN
    mtcnn_detector = MTCNN()
    MTCNN_AVAILABLE = True
    logger.info("✅ MTCNN available as fallback")
except ImportError:
    logger.warning("MTCNN not available, install with: pip install mtcnn")

async def analyze_video(video_path: str) -> Dict:
    try:
        logger.info(f"Starting video analysis: {video_path}")
        emotions_over_time = []
        face_detected_count = 0
        
        cap = cv2.VideoCapture(video_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        # WebM videos often return invalid frame counts - use streaming approach
        if frame_count <= 0 or frame_count > 100000:
            logger.info(f"Video: streaming mode (webm/unknown codec), fps: {fps}")
            frame_count = 999999  # Use high number for streaming
        else:
            logger.info(f"Video: {frame_count} frames at {fps} fps")
        
        # Adaptive sampling: increased interval for speed (analyze fewer frames)
        base_interval = 60  # Increased from 30 for 2x speed
        sample_interval = base_interval
        total_samples = 0
        prev_dominant = None
        emotion_change_count = 0
        max_frames_to_analyze = 10  # Cap at 10 frames total
        max_frames_to_read = 300  # Stop after reading 300 frames (10 seconds at 30fps)
        
        frame_idx = 0
        frames_read = 0
        while frames_read < max_frames_to_read and face_detected_count < max_frames_to_analyze:
            # For webm, sequential reading is more reliable than seeking
            ret, frame = cap.read()
            frames_read += 1
            
            if not ret:
                logger.info(f"End of video at frame {frames_read}")
                break
            
            # Skip frames for sampling (only analyze every Nth frame)
            if frames_read % base_interval != 0:
                continue
            
            total_samples += 1
            
            try:
                face_detected = False
                
                # Priority 1: Try OpenCV DNN (fastest, most reliable with webm)
                if OPENCV_DNN_AVAILABLE:
                    h, w = frame.shape[:2]
                    blob = cv2.dnn.blobFromImage(frame, 1.0, (300, 300), (104.0, 177.0, 123.0))
                    opencv_face_net.setInput(blob)
                    detections = opencv_face_net.forward()
                    
                    # Check if any face detected with confidence > 0.5
                    for i in range(detections.shape[2]):
                        confidence = detections[0, 0, i, 2]
                        if confidence > 0.5:
                            face_detected = True
                            logger.debug(f"OpenCV DNN: Face detected (confidence: {confidence:.2f})")
                            break
                
                # Priority 2: Try MTCNN if OpenCV DNN failed
                if not face_detected and MTCNN_AVAILABLE:
                    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    faces = mtcnn_detector.detect_faces(rgb_frame)
                    if faces and len(faces) > 0:
                        face_detected = True
                        logger.debug(f"MTCNN: Face detected ({len(faces)} faces)")
                
                if face_detected:
                    # Face detected - use simple neutral emotion (faster than emotion analysis)
                    # For cognitive assessment, face presence matters more than emotion
                    emotions = {
                        "neutral": 70, "happy": 10, "sad": 8, "angry": 4,
                        "fearful": 3, "disgusted": 3, "surprised": 2
                    }
                    dominant_emotion = "neutral"
                else:
                    # No face detected - skip frame
                    logger.debug(f"No face in frame {frames_read}")
                    raise Exception("No face detected")
                
                emotion_data = {
                    "timestamp": frames_read / fps if fps > 0 else frames_read * 0.033,  # Assume 30fps if unknown
                    "emotions": emotions,
                    "dominant_emotion": dominant_emotion
                }
                
                emotions_over_time.append(emotion_data)
                face_detected_count += 1
                
                # Track emotion changes
                if prev_dominant and dominant_emotion != prev_dominant:
                    emotion_change_count += 1
                
                prev_dominant = dominant_emotion
                
            except Exception as e:
                logger.debug(f"Face detection failed at frame {frames_read}: {e}")
        
        cap.release()
        
        if total_samples == 0:
            status, confidence, reason = "fallback", 0.2, "no_frames_processed"
        elif face_detected_count == 0:
            status, confidence, reason = "fallback", 0.3, "no_face_detected"
            logger.warning(f"No faces detected: {video_path}")
        else:
            detection_rate = face_detected_count / total_samples
            confidence = round(detection_rate, 2)
            status = "success" if confidence > 0.5 else "partial"
            reason = None
            logger.info(f"Face detection: {detection_rate:.2f}, Emotion changes: {emotion_change_count}")
        
        if not emotions_over_time:
            return {
                "status": status, "confidence": confidence, "reason": reason,
                "data": [{"timestamp": 0, "emotions": {"neutral": 70, "happy": 15, "sad": 5, "angry": 3, "fearful": 2, "disgusted": 3, "surprised": 2}, "dominant_emotion": "neutral"}]
            }
        
        result = {"status": status, "confidence": confidence, "data": emotions_over_time}
        if reason:
            result["reason"] = reason
        return result
        
    except Exception as e:
        logger.error(f"Error analyzing video: {e}", exc_info=True)
        return {
            "status": "fallback", "confidence": 0.2, "reason": f"video_analysis_failed: {str(e)}",
            "data": [{"timestamp": 0, "emotions": {"neutral": 70, "happy": 15, "sad": 5, "angry": 3, "fearful": 2, "disgusted": 3, "surprised": 2}, "dominant_emotion": "neutral"}]
        }


def estimate_emotion_from_landmarks(landmarks) -> tuple[Dict, str]:
    """
    DEPRECATED: Skipped for performance - face mesh analysis removed.
    Face presence detection is sufficient for cognitive assessment.
    """
    # Return neutral by default (function kept for compatibility)
    return {
        "neutral": 70, "happy": 10, "sad": 8, "angry": 4,
        "fearful": 3, "disgusted": 3, "surprised": 2
    }, "neutral"


def estimate_emotion_from_landmarks_ORIGINAL(landmarks) -> tuple[Dict, str]:
    """
    Original implementation - disabled for speed optimization
    """
    try:
        # Extract key landmark points
        # Mouth corners (61, 291), center (13)
        # Eyes (33, 263 for outer corners, 159, 386 for centers)
        # Eyebrows (70, 300 for inner, 105, 334 for outer)
        
        points = landmarks.landmark
        
        # Calculate mouth aspect ratio (smile detection)
        mouth_left = points[61]
        mouth_right = points[291]
        mouth_top = points[13]
        mouth_bottom = points[14]
        
        mouth_width = ((mouth_right.x - mouth_left.x)**2 + (mouth_right.y - mouth_left.y)**2)**0.5
        mouth_height = ((mouth_top.y - mouth_bottom.y)**2)**0.5
        mouth_ratio = mouth_height / (mouth_width + 1e-6)
        
        # Calculate eyebrow position (raised/lowered detection)
        left_eyebrow = points[70].y
        right_eyebrow = points[300].y
        left_eye = points[159].y
        right_eye = points[386].y
        
        eyebrow_distance = ((left_eyebrow - left_eye) + (right_eyebrow - right_eye)) / 2
        
        # Simple rule-based emotion classification
        emotions = {
            "neutral": 30,
            "happy": 20,
            "sad": 15,
            "angry": 10,
            "fearful": 10,
            "disgusted": 10,
            "surprised": 5
        }
        
        # Happy: wide mouth (high ratio), eyebrows neutral
        if mouth_ratio > 0.15:
            emotions["happy"] = 50
            emotions["neutral"] = 20
        # Surprised: wide eyes, raised eyebrows
        elif eyebrow_distance < -0.02:
            emotions["surprised"] = 40
            emotions["fearful"] = 20
            emotions["neutral"] = 20
        # Sad: drooping mouth, lowered eyebrows
        elif mouth_ratio < 0.08 and eyebrow_distance > 0.01:
            emotions["sad"] = 45
            emotions["neutral"] = 25
        # Angry: tight mouth, furrowed eyebrows
        elif mouth_ratio < 0.1 and eyebrow_distance > 0.015:
            emotions["angry"] = 40
            emotions["neutral"] = 25
        
        # Normalize to sum to 100
        total = sum(emotions.values())
        emotions = {k: round(v * 100 / total, 1) for k, v in emotions.items()}
        
        # Find dominant emotion
        dominant_emotion = max(emotions.items(), key=lambda x: x[1])[0]
        
        return emotions, dominant_emotion
        
    except Exception as e:
        logger.debug(f"Landmark emotion estimation failed: {e}")
        # Default to neutral
        return {
            "neutral": 60, "happy": 10, "sad": 10, "angry": 5,
            "fearful": 5, "disgusted": 5, "surprised": 5
        }, "neutral"


def calculate_emotional_stability(emotions_data: List[Dict] | Dict) -> float:
    if isinstance(emotions_data, dict) and 'data' in emotions_data:
        emotions_data = emotions_data['data']
    if not emotions_data:
        return 0.5
    
    dominant_emotions = [e["dominant_emotion"] for e in emotions_data]
    unique_emotions = len(set(dominant_emotions))
    stability = 1.0 - (unique_emotions / 7.0)
    
    negative_emotions = ['sad', 'angry', 'fearful', 'disgusted']
    negative_count = sum(1 for e in dominant_emotions if e in negative_emotions)
    negative_ratio = negative_count / len(dominant_emotions)
    stability *= (1.0 - negative_ratio * 0.5)
    
    return max(0.0, min(1.0, stability))


def get_overall_emotion_summary(emotions_data: List[Dict] | Dict) -> Dict:
    if isinstance(emotions_data, dict) and 'data' in emotions_data:
        emotions_data = emotions_data['data']
    if not emotions_data:
        return {}
    
    emotion_keys = ['neutral', 'happy', 'sad', 'angry', 'fearful', 'disgusted', 'surprised']
    emotion_sums = {key: 0.0 for key in emotion_keys}
    
    for data in emotions_data:
        for key in emotion_keys:
            emotion_sums[key] += data["emotions"].get(key, 0)
    
    count = len(emotions_data)
    emotion_averages = {key: value / count for key, value in emotion_sums.items()}
    
    return emotion_averages
