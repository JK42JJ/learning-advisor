"""
Audio Environment Analysis Module
Uses librosa for audio processing and YAMNet for classification
"""

import librosa
import numpy as np
from typing import List, Dict, Tuple, Optional
import json
from datetime import datetime


class AudioEnvironmentAnalyzer:
    """Analyzes audio environment for learning engagement assessment"""

    def __init__(self, sr: int = 16000, n_mels: int = 64):
        """
        Initialize audio analyzer

        Args:
            sr: Sample rate for audio processing
            n_mels: Number of mel bands for spectrogram
        """
        self.sr = sr
        self.n_mels = n_mels
        self.segment_length = 2  # seconds
        self.hop_length = 512

    def load_audio(self, audio_path: str) -> Tuple[np.ndarray, int]:
        """
        Load audio file

        Args:
            audio_path: Path to audio file

        Returns:
            Tuple of audio signal and sample rate
        """
        y, sr = librosa.load(audio_path, sr=self.sr)
        return y, sr

    def extract_mel_spectrogram(self, audio_path: str) -> np.ndarray:
        """
        Extract Mel-Spectrogram from audio file in segments

        Args:
            audio_path: Path to audio file

        Returns:
            Array of mel spectrograms for each segment
        """
        y, sr = self.load_audio(audio_path)

        # Segment audio into 2-second chunks
        segment_samples = self.sr * self.segment_length
        segments = []

        for i in range(0, len(y), segment_samples):
            segment = y[i:i + segment_samples]

            # Pad if segment is shorter than expected
            if len(segment) < segment_samples:
                segment = np.pad(segment, (0, segment_samples - len(segment)))

            mel_spec = librosa.feature.melspectrogram(
                y=segment,
                sr=self.sr,
                n_mels=self.n_mels,
                hop_length=self.hop_length
            )
            mel_spec_db = librosa.power_to_db(mel_spec, ref=np.max)
            segments.append(mel_spec_db)

        return np.array(segments)

    def extract_features(self, audio_path: str) -> Dict:
        """
        Extract audio features for engagement analysis

        Args:
            audio_path: Path to audio file

        Returns:
            Dictionary with audio features
        """
        y, sr = self.load_audio(audio_path)
        duration = librosa.get_duration(y=y, sr=sr)

        # RMS Energy - loudness indicator
        rms = librosa.feature.rms(y=y, hop_length=self.hop_length)[0]

        # Zero Crossing Rate - voice activity indicator
        zcr = librosa.feature.zero_crossing_rate(y=y, hop_length=self.hop_length)[0]

        # Spectral Centroid - brightness of sound
        spectral_centroid = librosa.feature.spectral_centroid(y=y, sr=sr, hop_length=self.hop_length)[0]

        # Spectral Rolloff - frequency below which most energy is concentrated
        spectral_rolloff = librosa.feature.spectral_rolloff(y=y, sr=sr, hop_length=self.hop_length)[0]

        # MFCCs - Mel-frequency cepstral coefficients
        mfccs = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13, hop_length=self.hop_length)

        # Tempo estimation
        tempo, _ = librosa.beat.beat_track(y=y, sr=sr)

        return {
            'duration': float(duration),
            'rms_mean': float(np.mean(rms)),
            'rms_std': float(np.std(rms)),
            'zcr_mean': float(np.mean(zcr)),
            'zcr_std': float(np.std(zcr)),
            'spectral_centroid_mean': float(np.mean(spectral_centroid)),
            'spectral_rolloff_mean': float(np.mean(spectral_rolloff)),
            'mfcc_means': [float(np.mean(mfcc)) for mfcc in mfccs],
            'tempo': float(tempo)
        }

    def detect_voice_activity(self, audio_path: str, threshold: float = 0.01) -> Dict:
        """
        Detect voice activity in audio

        Args:
            audio_path: Path to audio file
            threshold: Energy threshold for voice detection

        Returns:
            Dictionary with voice activity metrics
        """
        y, sr = self.load_audio(audio_path)
        duration = librosa.get_duration(y=y, sr=sr)

        # Frame-level RMS energy
        frame_length = int(sr * 0.025)  # 25ms frames
        hop_length = int(sr * 0.010)    # 10ms hop

        rms = librosa.feature.rms(y=y, frame_length=frame_length, hop_length=hop_length)[0]

        # Normalize RMS
        rms_normalized = rms / np.max(rms) if np.max(rms) > 0 else rms

        # Voice activity detection
        voice_frames = rms_normalized > threshold
        voice_ratio = np.mean(voice_frames)

        # Count speech segments
        speech_segments = 0
        in_speech = False
        for is_voice in voice_frames:
            if is_voice and not in_speech:
                speech_segments += 1
                in_speech = True
            elif not is_voice:
                in_speech = False

        return {
            'duration': float(duration),
            'voice_ratio': float(voice_ratio),
            'speech_segments': int(speech_segments),
            'avg_segment_duration': float(duration * voice_ratio / max(speech_segments, 1))
        }

    def analyze_noise_level(self, audio_path: str) -> Dict:
        """
        Analyze background noise level

        Args:
            audio_path: Path to audio file

        Returns:
            Dictionary with noise analysis results
        """
        y, sr = self.load_audio(audio_path)

        # Compute spectral features
        rms = librosa.feature.rms(y=y)[0]

        # dB scale RMS
        rms_db = librosa.amplitude_to_db(rms, ref=np.max)

        # Estimate noise floor (10th percentile of energy)
        noise_floor_db = np.percentile(rms_db, 10)

        # Signal peaks (90th percentile)
        signal_peak_db = np.percentile(rms_db, 90)

        # SNR estimate
        snr_estimate = signal_peak_db - noise_floor_db

        # Classify noise level
        avg_db = np.mean(rms_db)
        if avg_db < -40:
            noise_level = "quiet"
        elif avg_db < -20:
            noise_level = "moderate"
        else:
            noise_level = "loud"

        return {
            'avg_level_db': float(avg_db),
            'noise_floor_db': float(noise_floor_db),
            'signal_peak_db': float(signal_peak_db),
            'snr_estimate_db': float(snr_estimate),
            'noise_level': noise_level
        }


class AudioClassifier:
    """Audio classification using YAMNet or similar model"""

    def __init__(self, model_path: Optional[str] = None):
        """
        Initialize audio classifier

        Args:
            model_path: Path to pre-trained model (uses YAMNet if None)
        """
        self.model = None
        self.class_names = None
        self._load_model(model_path)

    def _load_model(self, model_path: Optional[str]):
        """Load YAMNet model from TensorFlow Hub"""
        try:
            import tensorflow_hub as hub
            import tensorflow as tf

            if model_path is None:
                model_path = 'https://tfhub.dev/google/yamnet/1'

            self.model = hub.load(model_path)

            # Load class names
            class_map_path = self.model.class_map_path().numpy().decode('utf-8')
            with open(class_map_path) as f:
                import csv
                reader = csv.reader(f)
                next(reader)  # Skip header
                self.class_names = [row[2] for row in reader]

            print(f"YAMNet model loaded successfully with {len(self.class_names)} classes")

        except ImportError:
            print("TensorFlow Hub not available. Using fallback classification.")
            self.model = None
            self.class_names = ['speech', 'music', 'noise', 'silence']
        except Exception as e:
            print(f"Error loading YAMNet: {e}. Using fallback classification.")
            self.model = None
            self.class_names = ['speech', 'music', 'noise', 'silence']

    def classify(self, audio_path: str, top_k: int = 5) -> Dict:
        """
        Classify audio content

        Args:
            audio_path: Path to audio file
            top_k: Number of top predictions to return

        Returns:
            Dictionary with classification results
        """
        if self.model is None:
            return self._fallback_classify(audio_path)

        try:
            import tensorflow as tf

            # Load audio at 16kHz (YAMNet requirement)
            y, sr = librosa.load(audio_path, sr=16000)

            # Run inference
            scores, embeddings, spectrogram = self.model(y)

            # Average scores across time
            mean_scores = tf.reduce_mean(scores, axis=0)

            # Get top predictions
            top_indices = tf.argsort(mean_scores, direction='DESCENDING')[:top_k]

            predictions = []
            for idx in top_indices.numpy():
                predictions.append({
                    'class': self.class_names[idx],
                    'score': float(mean_scores[idx].numpy())
                })

            # Determine primary category
            top_class = predictions[0]['class'].lower()
            if 'speech' in top_class or 'voice' in top_class or 'talk' in top_class:
                primary_category = 'speech'
            elif 'music' in top_class or 'sing' in top_class:
                primary_category = 'music'
            elif 'silence' in top_class:
                primary_category = 'silence'
            else:
                primary_category = 'noise'

            return {
                'top_predictions': predictions,
                'primary_category': primary_category,
                'embeddings_shape': list(embeddings.shape)
            }

        except Exception as e:
            print(f"YAMNet classification failed: {e}")
            return self._fallback_classify(audio_path)

    def _fallback_classify(self, audio_path: str) -> Dict:
        """Fallback classification using audio features"""
        analyzer = AudioEnvironmentAnalyzer()

        features = analyzer.extract_features(audio_path)
        voice_activity = analyzer.detect_voice_activity(audio_path)
        noise = analyzer.analyze_noise_level(audio_path)

        # Simple rule-based classification
        if noise['noise_level'] == 'quiet' and voice_activity['voice_ratio'] < 0.1:
            primary_category = 'silence'
        elif voice_activity['voice_ratio'] > 0.3:
            primary_category = 'speech'
        elif features['tempo'] > 60 and features['spectral_centroid_mean'] > 2000:
            primary_category = 'music'
        else:
            primary_category = 'noise'

        return {
            'top_predictions': [
                {'class': primary_category, 'score': 0.8},
                {'class': 'unknown', 'score': 0.2}
            ],
            'primary_category': primary_category,
            'features': features
        }

    def get_engagement_score(self, classification_result: Dict) -> float:
        """
        Convert classification result to engagement score

        Args:
            classification_result: Result from classify()

        Returns:
            Engagement score (0.0 - 1.0)
        """
        category = classification_result.get('primary_category', 'noise')

        # Map categories to engagement scores
        engagement_map = {
            'speech': 0.9,    # Lecture/explanation - high engagement indicator
            'music': 0.5,     # Neutral - could be background
            'silence': 0.6,   # Could indicate focus
            'noise': 0.3      # Distraction indicator
        }

        return engagement_map.get(category, 0.5)


def save_audio_results(results: Dict, output_path: str):
    """Save audio analysis results to JSON file"""
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump({
            'timestamp': datetime.now().isoformat(),
            'results': results
        }, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    # Example usage
    analyzer = AudioEnvironmentAnalyzer()
    print("Audio Environment Analyzer initialized successfully")

    classifier = AudioClassifier()
    print("Audio Classifier initialized")
