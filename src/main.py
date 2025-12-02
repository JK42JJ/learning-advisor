"""
Main Analysis Pipeline
End-to-end learning engagement analysis
"""

import os
import json
from datetime import datetime
from typing import Dict, Optional
import argparse

from face_module import FaceEngagementAnalyzer, save_results_json
from audio_module import AudioEnvironmentAnalyzer, AudioClassifier, save_audio_results
from fusion import MultimodalFusion, create_engagement_report, FusionWeights


class LearningEngagementAnalyzer:
    """Main class for analyzing learning engagement from video and audio"""

    def __init__(
        self,
        face_sample_rate: int = 3,
        fusion_weights: Optional[FusionWeights] = None
    ):
        """
        Initialize the analyzer

        Args:
            face_sample_rate: Process every nth frame for face analysis
            fusion_weights: Custom weights for multimodal fusion
        """
        self.face_analyzer = FaceEngagementAnalyzer()
        self.audio_analyzer = AudioEnvironmentAnalyzer()
        self.audio_classifier = AudioClassifier()
        self.fusion = MultimodalFusion(weights=fusion_weights)
        self.face_sample_rate = face_sample_rate

    def analyze_session(
        self,
        video_path: str,
        audio_path: Optional[str] = None,
        output_dir: Optional[str] = None
    ) -> Dict:
        """
        Analyze a complete learning session

        Args:
            video_path: Path to video file
            audio_path: Path to audio file (optional, extracted from video if not provided)
            output_dir: Directory to save detailed results

        Returns:
            Complete analysis report
        """
        print(f"Starting analysis...")
        print(f"  Video: {video_path}")
        print(f"  Audio: {audio_path or 'Will extract from video'}")

        # Create output directory if specified
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)

        # 1. Face Analysis
        print("\n[1/3] Analyzing face engagement...")
        face_results = self._analyze_face(video_path)

        # 2. Audio Analysis
        print("\n[2/3] Analyzing audio environment...")
        audio_results = self._analyze_audio(audio_path or video_path)

        # 3. Fusion
        print("\n[3/3] Fusing multimodal data...")
        fusion_result = self._fuse_results(face_results, audio_results)

        # Compile final report
        report = {
            'session_info': {
                'video_path': video_path,
                'audio_path': audio_path,
                'analysis_timestamp': datetime.now().isoformat()
            },
            'face_analysis': face_results,
            'audio_analysis': audio_results,
            'fusion_result': fusion_result,
            'summary': {
                'engagement_level': fusion_result['engagement_level'],
                'engagement_score': fusion_result['fused_score'],
                'face_score': fusion_result['face_score'],
                'audio_score': fusion_result['audio_score'],
                'assessment': fusion_result['assessment']
            }
        }

        # Save detailed results if output directory specified
        if output_dir:
            self._save_results(report, output_dir)

        print("\n" + "="*50)
        print("Analysis Complete!")
        print("="*50)
        print(f"Engagement Level: {fusion_result['engagement_level']}")
        print(f"Overall Score: {fusion_result['fused_score']:.2f}")
        print(f"Face Score: {fusion_result['face_score']:.2f}")
        print(f"Audio Score: {fusion_result['audio_score']:.2f}")
        print(f"\nAssessment: {fusion_result['assessment']['summary']}")

        return report

    def _analyze_face(self, video_path: str) -> Dict:
        """Perform face analysis on video"""
        try:
            # Process video frames
            frame_results = self.face_analyzer.process_video(
                video_path,
                sample_rate=self.face_sample_rate
            )

            # Calculate engagement metrics
            engagement_metrics = self.face_analyzer.calculate_engagement_score(frame_results)

            return {
                'total_frames_analyzed': len(frame_results),
                'engagement_metrics': engagement_metrics,
                'frame_results': frame_results  # Detailed per-frame data
            }
        except Exception as e:
            print(f"  Warning: Face analysis failed - {e}")
            return {
                'total_frames_analyzed': 0,
                'engagement_metrics': {
                    'engagement_score': 0.5,
                    'detection_rate': 0.0,
                    'avg_confidence': 0.0,
                    'drowsiness_indicator': 0.0,
                    'attention_indicator': 0.0
                },
                'error': str(e)
            }

    def _analyze_audio(self, audio_path: str) -> Dict:
        """Perform audio analysis"""
        try:
            # Extract audio features
            features = self.audio_analyzer.extract_features(audio_path)

            # Voice activity detection
            voice_activity = self.audio_analyzer.detect_voice_activity(audio_path)

            # Noise level analysis
            noise_analysis = self.audio_analyzer.analyze_noise_level(audio_path)

            # Classification
            classification = self.audio_classifier.classify(audio_path)

            # Get engagement score
            audio_engagement = self.audio_classifier.get_engagement_score(classification)

            return {
                'features': features,
                'voice_activity': voice_activity,
                'noise_analysis': noise_analysis,
                'classification': classification,
                'engagement_score': audio_engagement
            }
        except Exception as e:
            print(f"  Warning: Audio analysis failed - {e}")
            return {
                'features': {},
                'voice_activity': {},
                'noise_analysis': {},
                'classification': {'primary_category': 'unknown'},
                'engagement_score': 0.5,
                'error': str(e)
            }

    def _fuse_results(self, face_results: Dict, audio_results: Dict) -> Dict:
        """Fuse face and audio analysis results"""
        face_score = face_results['engagement_metrics'].get('engagement_score', 0.5)
        audio_score = audio_results.get('engagement_score', 0.5)

        # Get confidence scores
        face_confidence = face_results['engagement_metrics'].get('detection_rate', None)

        return self.fusion.fuse(
            face_score=face_score,
            audio_score=audio_score,
            face_confidence=face_confidence
        )

    def _save_results(self, report: Dict, output_dir: str):
        """Save detailed results to files"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # Full report
        report_path = os.path.join(output_dir, f"report_{timestamp}.json")
        with open(report_path, 'w', encoding='utf-8') as f:
            # Remove frame_results for cleaner report (too large)
            clean_report = report.copy()
            if 'face_analysis' in clean_report:
                clean_report['face_analysis'] = {
                    k: v for k, v in clean_report['face_analysis'].items()
                    if k != 'frame_results'
                }
            json.dump(clean_report, f, indent=2, ensure_ascii=False)

        print(f"\nResults saved to: {output_dir}")


def analyze_learning_session(
    video_path: str,
    audio_path: Optional[str] = None,
    output_dir: Optional[str] = None
) -> Dict:
    """
    Convenience function for analyzing a learning session

    Args:
        video_path: Path to video file
        audio_path: Optional path to separate audio file
        output_dir: Optional directory for saving results

    Returns:
        Analysis report dictionary
    """
    analyzer = LearningEngagementAnalyzer()
    return analyzer.analyze_session(video_path, audio_path, output_dir)


def main():
    """Command-line interface for engagement analysis"""
    parser = argparse.ArgumentParser(
        description="Learning Engagement Analysis System"
    )
    parser.add_argument(
        'video',
        help="Path to video file for analysis"
    )
    parser.add_argument(
        '--audio',
        help="Path to separate audio file (optional)"
    )
    parser.add_argument(
        '--output',
        '-o',
        help="Output directory for results"
    )
    parser.add_argument(
        '--sample-rate',
        type=int,
        default=3,
        help="Process every nth frame (default: 3)"
    )
    parser.add_argument(
        '--face-weight',
        type=float,
        default=0.6,
        help="Weight for face analysis (default: 0.6)"
    )
    parser.add_argument(
        '--audio-weight',
        type=float,
        default=0.4,
        help="Weight for audio analysis (default: 0.4)"
    )

    args = parser.parse_args()

    # Create analyzer with custom settings
    weights = FusionWeights(face=args.face_weight, audio=args.audio_weight)
    analyzer = LearningEngagementAnalyzer(
        face_sample_rate=args.sample_rate,
        fusion_weights=weights
    )

    # Run analysis
    report = analyzer.analyze_session(
        video_path=args.video,
        audio_path=args.audio,
        output_dir=args.output
    )

    return report


if __name__ == "__main__":
    main()
