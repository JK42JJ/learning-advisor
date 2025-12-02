"""
Face Detection and Engagement Analysis Module
Uses MediaPipe for face detection and feature extraction
"""

import cv2
import mediapipe as mp
import numpy as np
from typing import List, Dict, Optional
import json
from datetime import datetime


class FaceEngagementAnalyzer:
    """Analyzes face presence and engagement from video frames"""

    def __init__(self, min_detection_confidence: float = 0.5):
        """
        Initialize face detector with MediaPipe

        Args:
            min_detection_confidence: Minimum confidence for face detection (0.0-1.0)
        """
        self.mp_face = mp.solutions.face_detection
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_detector = self.mp_face.FaceDetection(
            model_selection=1,  # 1 for full range detection
            min_detection_confidence=min_detection_confidence
        )
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=min_detection_confidence,
            min_tracking_confidence=0.5
        )

    def process_frame(self, frame: np.ndarray) -> Optional[Dict]:
        """
        Process a single frame and extract face features

        Args:
            frame: BGR image frame from video

        Returns:
            Dictionary with face detection results or None if no face detected
        """
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Face detection
        detections = self.face_detector.process(rgb_frame)

        if not detections.detections:
            return None

        # Get first face detection
        detection = detections.detections[0]
        bbox = detection.location_data.relative_bounding_box
        confidence = detection.score[0]

        # Get keypoints (6 landmarks: eyes, nose, mouth, ears)
        keypoints = []
        for kp in detection.location_data.relative_keypoints:
            keypoints.append({
                'x': kp.x,
                'y': kp.y
            })

        # Face mesh for detailed landmarks
        mesh_results = self.face_mesh.process(rgb_frame)
        eye_aspect_ratio = None
        head_pose_estimate = None

        if mesh_results.multi_face_landmarks:
            landmarks = mesh_results.multi_face_landmarks[0]
            eye_aspect_ratio = self._calculate_eye_aspect_ratio(landmarks)
            head_pose_estimate = self._estimate_head_pose(landmarks, frame.shape)

        return {
            'confidence': float(confidence),
            'bbox': {
                'xmin': float(bbox.xmin),
                'ymin': float(bbox.ymin),
                'width': float(bbox.width),
                'height': float(bbox.height)
            },
            'keypoints': keypoints,
            'eye_aspect_ratio': eye_aspect_ratio,
            'head_pose': head_pose_estimate
        }

    def _calculate_eye_aspect_ratio(self, landmarks) -> float:
        """Calculate Eye Aspect Ratio (EAR) for drowsiness detection"""
        # Left eye landmarks
        left_eye_indices = [33, 160, 158, 133, 153, 144]
        # Right eye landmarks
        right_eye_indices = [362, 385, 387, 263, 373, 380]

        def eye_aspect_ratio_single(indices):
            points = [(landmarks.landmark[i].x, landmarks.landmark[i].y) for i in indices]
            # Vertical distances
            v1 = np.sqrt((points[1][0] - points[5][0])**2 + (points[1][1] - points[5][1])**2)
            v2 = np.sqrt((points[2][0] - points[4][0])**2 + (points[2][1] - points[4][1])**2)
            # Horizontal distance
            h = np.sqrt((points[0][0] - points[3][0])**2 + (points[0][1] - points[3][1])**2)
            return (v1 + v2) / (2.0 * h) if h > 0 else 0

        left_ear = eye_aspect_ratio_single(left_eye_indices)
        right_ear = eye_aspect_ratio_single(right_eye_indices)

        return (left_ear + right_ear) / 2.0

    def _estimate_head_pose(self, landmarks, frame_shape) -> Dict:
        """Estimate head pose (yaw, pitch, roll)"""
        h, w = frame_shape[:2]

        # Key facial landmarks for pose estimation
        nose_tip = landmarks.landmark[1]
        chin = landmarks.landmark[152]
        left_eye_left = landmarks.landmark[33]
        right_eye_right = landmarks.landmark[263]
        left_mouth = landmarks.landmark[61]
        right_mouth = landmarks.landmark[291]

        # Simplified pose estimation using landmark positions
        # Yaw: horizontal rotation (looking left/right)
        eye_center_x = (left_eye_left.x + right_eye_right.x) / 2
        yaw = (nose_tip.x - eye_center_x) * 100  # Simplified yaw estimate

        # Pitch: vertical rotation (looking up/down)
        eye_center_y = (left_eye_left.y + right_eye_right.y) / 2
        mouth_center_y = (left_mouth.y + right_mouth.y) / 2
        pitch = (nose_tip.y - (eye_center_y + mouth_center_y) / 2) * 100

        # Roll: tilting head sideways
        roll = (left_eye_left.y - right_eye_right.y) * 100

        return {
            'yaw': float(yaw),
            'pitch': float(pitch),
            'roll': float(roll)
        }

    def process_video(self, video_path: str, sample_rate: int = 1) -> List[Dict]:
        """
        Process entire video and extract face features per frame

        Args:
            video_path: Path to video file
            sample_rate: Process every nth frame (1 = every frame)

        Returns:
            List of frame analysis results
        """
        cap = cv2.VideoCapture(video_path)

        if not cap.isOpened():
            raise ValueError(f"Cannot open video file: {video_path}")

        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

        results = []
        frame_count = 0

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            if frame_count % sample_rate == 0:
                timestamp = frame_count / fps if fps > 0 else 0
                face_data = self.process_frame(frame)

                result = {
                    'frame': frame_count,
                    'timestamp': timestamp,
                    'face_detected': face_data is not None
                }

                if face_data:
                    result.update(face_data)

                results.append(result)

            frame_count += 1

        cap.release()

        return results

    def calculate_engagement_score(self, results: List[Dict]) -> Dict:
        """
        Calculate overall engagement score from video analysis results

        Args:
            results: List of frame analysis results from process_video

        Returns:
            Dictionary with engagement metrics
        """
        if not results:
            return {
                'engagement_score': 0.0,
                'detection_rate': 0.0,
                'avg_confidence': 0.0,
                'drowsiness_indicator': 0.0,
                'attention_indicator': 0.0
            }

        detected_frames = [r for r in results if r.get('face_detected')]
        detection_rate = len(detected_frames) / len(results)

        if not detected_frames:
            return {
                'engagement_score': 0.0,
                'detection_rate': 0.0,
                'avg_confidence': 0.0,
                'drowsiness_indicator': 0.0,
                'attention_indicator': 0.0
            }

        # Average confidence
        avg_confidence = np.mean([r['confidence'] for r in detected_frames])

        # Drowsiness indicator based on Eye Aspect Ratio
        ear_values = [r['eye_aspect_ratio'] for r in detected_frames if r.get('eye_aspect_ratio')]
        drowsiness_indicator = 0.0
        if ear_values:
            avg_ear = np.mean(ear_values)
            # Lower EAR indicates closed eyes / drowsiness
            drowsiness_indicator = max(0, 1 - (avg_ear / 0.3))  # 0.3 is typical open eye EAR

        # Attention indicator based on head pose
        pose_frames = [r for r in detected_frames if r.get('head_pose')]
        attention_indicator = 1.0
        if pose_frames:
            yaw_values = [abs(r['head_pose']['yaw']) for r in pose_frames]
            pitch_values = [abs(r['head_pose']['pitch']) for r in pose_frames]
            avg_deviation = (np.mean(yaw_values) + np.mean(pitch_values)) / 2
            attention_indicator = max(0, 1 - (avg_deviation / 30))  # 30 degrees max

        # Combined engagement score
        engagement_score = (
            detection_rate * 0.3 +
            avg_confidence * 0.2 +
            (1 - drowsiness_indicator) * 0.25 +
            attention_indicator * 0.25
        )

        return {
            'engagement_score': float(engagement_score),
            'detection_rate': float(detection_rate),
            'avg_confidence': float(avg_confidence),
            'drowsiness_indicator': float(drowsiness_indicator),
            'attention_indicator': float(attention_indicator)
        }

    def __del__(self):
        """Cleanup resources"""
        if hasattr(self, 'face_detector'):
            self.face_detector.close()
        if hasattr(self, 'face_mesh'):
            self.face_mesh.close()


def save_results_json(results: List[Dict], output_path: str):
    """Save analysis results to JSON file"""
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump({
            'timestamp': datetime.now().isoformat(),
            'total_frames': len(results),
            'results': results
        }, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    # Example usage
    analyzer = FaceEngagementAnalyzer()
    print("Face Engagement Analyzer initialized successfully")
