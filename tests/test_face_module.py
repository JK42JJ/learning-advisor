"""Tests for Face Detection Module"""

import pytest
import numpy as np
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from face_module import FaceEngagementAnalyzer


class TestFaceEngagementAnalyzer:
    """Test cases for FaceEngagementAnalyzer"""

    @pytest.fixture
    def analyzer(self):
        """Create analyzer instance"""
        return FaceEngagementAnalyzer()

    def test_initialization(self, analyzer):
        """Test analyzer initialization"""
        assert analyzer is not None
        assert analyzer.face_detector is not None
        assert analyzer.face_mesh is not None

    def test_process_frame_no_face(self, analyzer):
        """Test processing frame with no face"""
        # Create blank frame
        blank_frame = np.zeros((480, 640, 3), dtype=np.uint8)
        result = analyzer.process_frame(blank_frame)
        assert result is None

    def test_calculate_engagement_score_empty(self, analyzer):
        """Test engagement calculation with empty results"""
        result = analyzer.calculate_engagement_score([])
        assert result['engagement_score'] == 0.0
        assert result['detection_rate'] == 0.0

    def test_calculate_engagement_score_no_detection(self, analyzer):
        """Test engagement calculation with no face detected"""
        results = [
            {'frame': 0, 'timestamp': 0, 'face_detected': False},
            {'frame': 1, 'timestamp': 0.033, 'face_detected': False}
        ]
        score = analyzer.calculate_engagement_score(results)
        assert score['engagement_score'] == 0.0
        assert score['detection_rate'] == 0.0

    def test_calculate_engagement_score_full_detection(self, analyzer):
        """Test engagement calculation with full detection"""
        results = [
            {
                'frame': 0,
                'timestamp': 0,
                'face_detected': True,
                'confidence': 0.95,
                'eye_aspect_ratio': 0.25,
                'head_pose': {'yaw': 0, 'pitch': 0, 'roll': 0}
            },
            {
                'frame': 1,
                'timestamp': 0.033,
                'face_detected': True,
                'confidence': 0.92,
                'eye_aspect_ratio': 0.28,
                'head_pose': {'yaw': 2, 'pitch': 1, 'roll': 0}
            }
        ]
        score = analyzer.calculate_engagement_score(results)
        assert 0.0 <= score['engagement_score'] <= 1.0
        assert score['detection_rate'] == 1.0
        assert score['avg_confidence'] > 0.9


class TestFaceModuleIntegration:
    """Integration tests for face module"""

    @pytest.fixture
    def analyzer(self):
        return FaceEngagementAnalyzer()

    def test_synthetic_face_frame(self, analyzer):
        """Test with synthetic face-like pattern"""
        # Create a simple face-like pattern (may not be detected)
        frame = np.ones((480, 640, 3), dtype=np.uint8) * 200

        # Add oval shape (face-like)
        cv2 = pytest.importorskip('cv2')
        cv2.ellipse(frame, (320, 240), (100, 130), 0, 0, 360, (220, 180, 150), -1)

        # This may or may not detect a face depending on MediaPipe
        result = analyzer.process_frame(frame)
        # Just verify no errors occur
        assert result is None or isinstance(result, dict)
