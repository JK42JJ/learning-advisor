"""Tests for Audio Analysis Module"""

import pytest
import numpy as np
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from audio_module import AudioEnvironmentAnalyzer, AudioClassifier


class TestAudioEnvironmentAnalyzer:
    """Test cases for AudioEnvironmentAnalyzer"""

    @pytest.fixture
    def analyzer(self):
        """Create analyzer instance"""
        return AudioEnvironmentAnalyzer()

    def test_initialization(self, analyzer):
        """Test analyzer initialization"""
        assert analyzer is not None
        assert analyzer.sr == 16000
        assert analyzer.n_mels == 64
        assert analyzer.segment_length == 2


class TestAudioClassifier:
    """Test cases for AudioClassifier"""

    @pytest.fixture
    def classifier(self):
        """Create classifier instance"""
        return AudioClassifier()

    def test_initialization(self, classifier):
        """Test classifier initialization"""
        assert classifier is not None
        assert classifier.class_names is not None

    def test_engagement_score_speech(self, classifier):
        """Test engagement score for speech category"""
        result = {'primary_category': 'speech'}
        score = classifier.get_engagement_score(result)
        assert score == 0.9

    def test_engagement_score_music(self, classifier):
        """Test engagement score for music category"""
        result = {'primary_category': 'music'}
        score = classifier.get_engagement_score(result)
        assert score == 0.5

    def test_engagement_score_noise(self, classifier):
        """Test engagement score for noise category"""
        result = {'primary_category': 'noise'}
        score = classifier.get_engagement_score(result)
        assert score == 0.3

    def test_engagement_score_silence(self, classifier):
        """Test engagement score for silence category"""
        result = {'primary_category': 'silence'}
        score = classifier.get_engagement_score(result)
        assert score == 0.6

    def test_engagement_score_unknown(self, classifier):
        """Test engagement score for unknown category"""
        result = {'primary_category': 'unknown'}
        score = classifier.get_engagement_score(result)
        assert score == 0.5
