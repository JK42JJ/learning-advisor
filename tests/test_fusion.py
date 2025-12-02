"""Tests for Multimodal Fusion Module"""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from fusion import MultimodalFusion, FusionWeights, EngagementLevel


class TestFusionWeights:
    """Test cases for FusionWeights"""

    def test_default_weights(self):
        """Test default weights"""
        weights = FusionWeights()
        assert weights.face == 0.6
        assert weights.audio == 0.4

    def test_custom_weights(self):
        """Test custom weights"""
        weights = FusionWeights(face=0.7, audio=0.3)
        assert weights.face == 0.7
        assert weights.audio == 0.3

    def test_weight_normalization(self):
        """Test weight normalization"""
        weights = FusionWeights(face=0.8, audio=0.8)
        assert abs(weights.face + weights.audio - 1.0) < 0.01


class TestMultimodalFusion:
    """Test cases for MultimodalFusion"""

    @pytest.fixture
    def fusion(self):
        """Create fusion instance"""
        return MultimodalFusion()

    def test_initialization(self, fusion):
        """Test fusion initialization"""
        assert fusion is not None
        assert fusion.weights.face == 0.6
        assert fusion.weights.audio == 0.4

    def test_fuse_high_engagement(self, fusion):
        """Test fusion with high engagement scores"""
        result = fusion.fuse(face_score=0.9, audio_score=0.85)
        assert result['fused_score'] > 0.8
        assert result['engagement_level'] == '매우높음'

    def test_fuse_low_engagement(self, fusion):
        """Test fusion with low engagement scores"""
        result = fusion.fuse(face_score=0.1, audio_score=0.2)
        assert result['fused_score'] < 0.25
        assert result['engagement_level'] == '매우낮음'

    def test_fuse_moderate_engagement(self, fusion):
        """Test fusion with moderate engagement scores"""
        result = fusion.fuse(face_score=0.5, audio_score=0.5)
        assert 0.4 <= result['fused_score'] <= 0.6
        assert result['engagement_level'] in ['보통', '높음']

    def test_fuse_includes_assessment(self, fusion):
        """Test that fusion result includes assessment"""
        result = fusion.fuse(face_score=0.7, audio_score=0.6)
        assert 'assessment' in result
        assert 'summary' in result['assessment']
        assert 'recommendations' in result['assessment']

    def test_fuse_with_confidence(self, fusion):
        """Test fusion with confidence scores"""
        result = fusion.fuse(
            face_score=0.8,
            audio_score=0.6,
            face_confidence=0.9,
            audio_confidence=0.7
        )
        assert 'weights_used' in result
        # Weights should be adjusted based on confidence

    def test_engagement_levels(self, fusion):
        """Test all engagement level thresholds"""
        # Very High
        result = fusion.fuse(0.9, 0.9)
        assert result['engagement_level'] == '매우높음'

        # High
        result = fusion.fuse(0.7, 0.7)
        assert result['engagement_level'] in ['높음', '매우높음']

        # Moderate
        result = fusion.fuse(0.5, 0.5)
        assert result['engagement_level'] in ['보통', '높음']

        # Low
        result = fusion.fuse(0.3, 0.3)
        assert result['engagement_level'] in ['낮음', '보통']

        # Very Low
        result = fusion.fuse(0.1, 0.1)
        assert result['engagement_level'] == '매우낮음'


class TestEngagementLevel:
    """Test cases for EngagementLevel enum"""

    def test_enum_values(self):
        """Test enum values"""
        assert EngagementLevel.VERY_HIGH.value == '매우높음'
        assert EngagementLevel.HIGH.value == '높음'
        assert EngagementLevel.MODERATE.value == '보통'
        assert EngagementLevel.LOW.value == '낮음'
        assert EngagementLevel.VERY_LOW.value == '매우낮음'
