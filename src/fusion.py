"""
Multimodal Fusion Module
Combines face and audio analysis for overall engagement assessment
"""

from typing import Dict, Optional
from dataclasses import dataclass
from enum import Enum
import json
from datetime import datetime


class EngagementLevel(Enum):
    """Engagement level classification"""
    VERY_HIGH = "매우높음"
    HIGH = "높음"
    MODERATE = "보통"
    LOW = "낮음"
    VERY_LOW = "매우낮음"


@dataclass
class FusionWeights:
    """Weights for multimodal fusion"""
    face: float = 0.6
    audio: float = 0.4

    def __post_init__(self):
        total = self.face + self.audio
        if abs(total - 1.0) > 0.01:
            # Normalize weights
            self.face = self.face / total
            self.audio = self.audio / total


class MultimodalFusion:
    """Fuses face and audio engagement scores"""

    def __init__(self, weights: Optional[FusionWeights] = None):
        """
        Initialize fusion module

        Args:
            weights: Custom weights for modalities
        """
        self.weights = weights or FusionWeights()

        # Thresholds for engagement level classification
        self.thresholds = {
            'very_high': 0.8,
            'high': 0.65,
            'moderate': 0.45,
            'low': 0.25
        }

    def fuse(
        self,
        face_score: float,
        audio_score: float,
        face_confidence: Optional[float] = None,
        audio_confidence: Optional[float] = None
    ) -> Dict:
        """
        Fuse face and audio scores into overall engagement

        Args:
            face_score: Face engagement score (0.0-1.0)
            audio_score: Audio engagement score (0.0-1.0)
            face_confidence: Optional confidence in face analysis
            audio_confidence: Optional confidence in audio analysis

        Returns:
            Dictionary with fused engagement assessment
        """
        # Adjust weights based on confidence if available
        weights = self._adjust_weights(face_confidence, audio_confidence)

        # Weighted average fusion
        fused_score = (
            weights.face * face_score +
            weights.audio * audio_score
        )

        # Classify engagement level
        engagement_level = self._classify_engagement(fused_score)

        # Generate detailed assessment
        assessment = self._generate_assessment(
            fused_score, face_score, audio_score, engagement_level
        )

        return {
            'fused_score': round(fused_score, 4),
            'engagement_level': engagement_level.value,
            'engagement_level_en': engagement_level.name.replace('_', ' ').title(),
            'face_score': round(face_score, 4),
            'audio_score': round(audio_score, 4),
            'weights_used': {
                'face': round(weights.face, 4),
                'audio': round(weights.audio, 4)
            },
            'assessment': assessment
        }

    def _adjust_weights(
        self,
        face_confidence: Optional[float],
        audio_confidence: Optional[float]
    ) -> FusionWeights:
        """Adjust fusion weights based on modality confidence"""
        if face_confidence is None and audio_confidence is None:
            return self.weights

        # Default confidences
        fc = face_confidence if face_confidence is not None else 0.5
        ac = audio_confidence if audio_confidence is not None else 0.5

        # Confidence-weighted adjustment
        total_conf = fc + ac
        if total_conf > 0:
            face_weight = (self.weights.face * fc) / total_conf
            audio_weight = (self.weights.audio * ac) / total_conf

            # Normalize
            total = face_weight + audio_weight
            return FusionWeights(
                face=face_weight / total,
                audio=audio_weight / total
            )

        return self.weights

    def _classify_engagement(self, score: float) -> EngagementLevel:
        """Classify numeric score into engagement level"""
        if score >= self.thresholds['very_high']:
            return EngagementLevel.VERY_HIGH
        elif score >= self.thresholds['high']:
            return EngagementLevel.HIGH
        elif score >= self.thresholds['moderate']:
            return EngagementLevel.MODERATE
        elif score >= self.thresholds['low']:
            return EngagementLevel.LOW
        else:
            return EngagementLevel.VERY_LOW

    def _generate_assessment(
        self,
        fused_score: float,
        face_score: float,
        audio_score: float,
        engagement_level: EngagementLevel
    ) -> Dict:
        """Generate detailed assessment based on scores"""
        assessment = {
            'summary': '',
            'face_assessment': '',
            'audio_assessment': '',
            'recommendations': []
        }

        # Overall summary
        if engagement_level in [EngagementLevel.VERY_HIGH, EngagementLevel.HIGH]:
            assessment['summary'] = "학습자가 집중하고 있습니다."
        elif engagement_level == EngagementLevel.MODERATE:
            assessment['summary'] = "학습자의 집중도가 보통 수준입니다."
        else:
            assessment['summary'] = "학습자의 집중도가 낮습니다. 주의가 필요합니다."

        # Face assessment
        if face_score >= 0.7:
            assessment['face_assessment'] = "얼굴이 화면을 향하고 있으며 주의를 기울이고 있습니다."
        elif face_score >= 0.4:
            assessment['face_assessment'] = "간헐적으로 화면에서 시선을 돌리고 있습니다."
        else:
            assessment['face_assessment'] = "얼굴 감지가 어렵거나 시선이 다른 곳을 향하고 있습니다."

        # Audio assessment
        if audio_score >= 0.7:
            assessment['audio_assessment'] = "학습에 적합한 오디오 환경입니다."
        elif audio_score >= 0.4:
            assessment['audio_assessment'] = "약간의 배경 소음이 감지됩니다."
        else:
            assessment['audio_assessment'] = "주변 환경이 산만하거나 소음이 많습니다."

        # Recommendations
        if face_score < 0.5:
            assessment['recommendations'].append("카메라 각도를 조정하거나 조명을 개선해주세요.")
        if audio_score < 0.5:
            assessment['recommendations'].append("조용한 환경으로 이동하거나 헤드폰 사용을 권장합니다.")
        if fused_score < 0.4:
            assessment['recommendations'].append("짧은 휴식 후 학습을 재개하는 것을 권장합니다.")

        return assessment

    def fuse_time_series(
        self,
        face_results: list,
        audio_results: list,
        window_size: int = 30
    ) -> Dict:
        """
        Fuse time-series data from face and audio analysis

        Args:
            face_results: List of frame-by-frame face analysis
            audio_results: List of segment-by-segment audio analysis
            window_size: Number of frames per analysis window

        Returns:
            Time-series engagement analysis
        """
        # Aggregate face scores over windows
        face_windows = []
        for i in range(0, len(face_results), window_size):
            window = face_results[i:i + window_size]
            if window:
                detected = [r for r in window if r.get('face_detected')]
                if detected:
                    avg_confidence = sum(r.get('confidence', 0) for r in detected) / len(detected)
                    detection_rate = len(detected) / len(window)
                    face_windows.append(detection_rate * avg_confidence)
                else:
                    face_windows.append(0.0)

        # Match audio segments to face windows (simplified)
        audio_scores = [r.get('engagement_score', 0.5) for r in audio_results]

        # Interpolate if lengths don't match
        if len(audio_scores) != len(face_windows):
            import numpy as np
            if len(audio_scores) > 0 and len(face_windows) > 0:
                audio_scores = np.interp(
                    np.linspace(0, 1, len(face_windows)),
                    np.linspace(0, 1, len(audio_scores)),
                    audio_scores
                ).tolist()
            else:
                audio_scores = [0.5] * len(face_windows)

        # Fuse each window
        timeline = []
        for i, (fs, aus) in enumerate(zip(face_windows, audio_scores)):
            result = self.fuse(fs, aus)
            result['window_index'] = i
            result['timestamp_start'] = i * window_size / 30.0  # Assuming 30fps
            timeline.append(result)

        # Overall statistics
        if timeline:
            scores = [t['fused_score'] for t in timeline]
            return {
                'timeline': timeline,
                'overall_score': sum(scores) / len(scores),
                'min_score': min(scores),
                'max_score': max(scores),
                'engagement_trend': 'stable' if max(scores) - min(scores) < 0.2 else (
                    'improving' if scores[-1] > scores[0] else 'declining'
                )
            }

        return {'timeline': [], 'overall_score': 0.0}


def create_engagement_report(fusion_result: Dict, output_path: str):
    """Create and save engagement report"""
    report = {
        'timestamp': datetime.now().isoformat(),
        'engagement_analysis': fusion_result,
        'report_version': '1.0'
    }

    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    return report


if __name__ == "__main__":
    # Example usage
    fusion = MultimodalFusion()

    # Test fusion
    result = fusion.fuse(
        face_score=0.85,
        audio_score=0.72
    )

    print("Fusion Result:")
    print(f"  Engagement Level: {result['engagement_level']}")
    print(f"  Fused Score: {result['fused_score']}")
    print(f"  Assessment: {result['assessment']['summary']}")
