"""
REST API for Learning Engagement Analysis
Flask-based API for video/audio engagement analysis
"""

import os
import json
import tempfile
from datetime import datetime
from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.utils import secure_filename

from main import LearningEngagementAnalyzer, analyze_learning_session
from fusion import FusionWeights

app = Flask(__name__)
CORS(app)

# Configuration
UPLOAD_FOLDER = tempfile.gettempdir()
ALLOWED_EXTENSIONS = {'mp4', 'avi', 'mov', 'mkv', 'webm', 'wav', 'mp3', 'ogg', 'm4a'}
MAX_CONTENT_LENGTH = 500 * 1024 * 1024  # 500MB max

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH

# Initialize analyzer (lazy loading)
_analyzer = None


def get_analyzer():
    """Get or create analyzer instance"""
    global _analyzer
    if _analyzer is None:
        _analyzer = LearningEngagementAnalyzer()
    return _analyzer


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'ok',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0'
    }), 200


@app.route('/analyze', methods=['POST'])
def analyze():
    """
    Analyze learning engagement from video/audio files

    Request (JSON):
        {
            "video_path": "/path/to/video.mp4",
            "audio_path": "/path/to/audio.wav"  // optional
        }

    Response:
        {
            "engagement_level": "매우높음",
            "fused_score": 0.82,
            "face_score": 0.85,
            "audio_score": 0.78,
            "assessment": {...}
        }
    """
    if not request.is_json:
        return jsonify({'error': 'Request must be JSON'}), 400

    data = request.get_json()

    # Validate required fields
    if 'video_path' not in data:
        return jsonify({'error': 'video_path is required'}), 400

    video_path = data['video_path']
    audio_path = data.get('audio_path')

    # Validate file existence
    if not os.path.exists(video_path):
        return jsonify({'error': f'Video file not found: {video_path}'}), 404

    if audio_path and not os.path.exists(audio_path):
        return jsonify({'error': f'Audio file not found: {audio_path}'}), 404

    try:
        # Get custom weights if provided
        weights = None
        if 'face_weight' in data or 'audio_weight' in data:
            weights = FusionWeights(
                face=data.get('face_weight', 0.6),
                audio=data.get('audio_weight', 0.4)
            )

        # Run analysis
        analyzer = get_analyzer()
        if weights:
            analyzer.fusion.weights = weights

        report = analyzer.analyze_session(
            video_path=video_path,
            audio_path=audio_path
        )

        # Return summary
        return jsonify({
            'engagement_level': report['summary']['engagement_level'],
            'fused_score': report['summary']['engagement_score'],
            'face_score': report['summary']['face_score'],
            'audio_score': report['summary']['audio_score'],
            'assessment': report['summary']['assessment'],
            'timestamp': report['session_info']['analysis_timestamp']
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/analyze/upload', methods=['POST'])
def analyze_upload():
    """
    Analyze uploaded video/audio files

    Request (multipart/form-data):
        - video: Video file
        - audio: Audio file (optional)
        - face_weight: Weight for face analysis (optional)
        - audio_weight: Weight for audio analysis (optional)

    Response: Same as /analyze
    """
    # Check for video file
    if 'video' not in request.files:
        return jsonify({'error': 'No video file provided'}), 400

    video_file = request.files['video']

    if video_file.filename == '':
        return jsonify({'error': 'No video file selected'}), 400

    if not allowed_file(video_file.filename):
        return jsonify({'error': 'Invalid video file type'}), 400

    try:
        # Save video file
        video_filename = secure_filename(video_file.filename)
        video_path = os.path.join(app.config['UPLOAD_FOLDER'], video_filename)
        video_file.save(video_path)

        # Handle optional audio file
        audio_path = None
        if 'audio' in request.files:
            audio_file = request.files['audio']
            if audio_file.filename != '' and allowed_file(audio_file.filename):
                audio_filename = secure_filename(audio_file.filename)
                audio_path = os.path.join(app.config['UPLOAD_FOLDER'], audio_filename)
                audio_file.save(audio_path)

        # Get custom weights
        weights = None
        face_weight = request.form.get('face_weight')
        audio_weight = request.form.get('audio_weight')
        if face_weight or audio_weight:
            weights = FusionWeights(
                face=float(face_weight) if face_weight else 0.6,
                audio=float(audio_weight) if audio_weight else 0.4
            )

        # Run analysis
        analyzer = get_analyzer()
        if weights:
            analyzer.fusion.weights = weights

        report = analyzer.analyze_session(
            video_path=video_path,
            audio_path=audio_path
        )

        # Cleanup uploaded files
        os.remove(video_path)
        if audio_path and os.path.exists(audio_path):
            os.remove(audio_path)

        # Return summary
        return jsonify({
            'engagement_level': report['summary']['engagement_level'],
            'fused_score': report['summary']['engagement_score'],
            'face_score': report['summary']['face_score'],
            'audio_score': report['summary']['audio_score'],
            'assessment': report['summary']['assessment'],
            'timestamp': report['session_info']['analysis_timestamp']
        }), 200

    except Exception as e:
        # Cleanup on error
        if 'video_path' in locals() and os.path.exists(video_path):
            os.remove(video_path)
        if 'audio_path' in locals() and audio_path and os.path.exists(audio_path):
            os.remove(audio_path)
        return jsonify({'error': str(e)}), 500


@app.route('/analyze/detailed', methods=['POST'])
def analyze_detailed():
    """
    Get detailed analysis including per-frame/segment data

    Request (JSON):
        {
            "video_path": "/path/to/video.mp4",
            "audio_path": "/path/to/audio.wav",
            "include_frames": true  // Include per-frame data
        }

    Response: Full analysis report
    """
    if not request.is_json:
        return jsonify({'error': 'Request must be JSON'}), 400

    data = request.get_json()

    if 'video_path' not in data:
        return jsonify({'error': 'video_path is required'}), 400

    video_path = data['video_path']
    audio_path = data.get('audio_path')
    include_frames = data.get('include_frames', False)

    if not os.path.exists(video_path):
        return jsonify({'error': f'Video file not found: {video_path}'}), 404

    try:
        analyzer = get_analyzer()
        report = analyzer.analyze_session(
            video_path=video_path,
            audio_path=audio_path
        )

        # Optionally remove frame data for lighter response
        if not include_frames and 'face_analysis' in report:
            report['face_analysis'].pop('frame_results', None)

        return jsonify(report), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/version', methods=['GET'])
def version():
    """Get API version information"""
    return jsonify({
        'name': 'Learning Engagement Analysis API',
        'version': '1.0.0',
        'description': 'Face and audio analysis for measuring learner engagement',
        'endpoints': [
            {'path': '/health', 'method': 'GET', 'description': 'Health check'},
            {'path': '/analyze', 'method': 'POST', 'description': 'Analyze from file paths'},
            {'path': '/analyze/upload', 'method': 'POST', 'description': 'Analyze uploaded files'},
            {'path': '/analyze/detailed', 'method': 'POST', 'description': 'Get detailed analysis'},
            {'path': '/version', 'method': 'GET', 'description': 'API version info'}
        ]
    }), 200


@app.errorhandler(413)
def request_entity_too_large(error):
    """Handle file too large error"""
    return jsonify({
        'error': 'File too large. Maximum size is 500MB.'
    }), 413


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({
        'error': 'Endpoint not found'
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({
        'error': 'Internal server error'
    }), 500


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description='Learning Engagement API Server')
    parser.add_argument('--host', default='0.0.0.0', help='Host to bind to')
    parser.add_argument('--port', type=int, default=5000, help='Port to listen on')
    parser.add_argument('--debug', action='store_true', help='Enable debug mode')

    args = parser.parse_args()

    print(f"Starting Learning Engagement API on {args.host}:{args.port}")
    print("Endpoints:")
    print("  GET  /health          - Health check")
    print("  POST /analyze         - Analyze from file paths")
    print("  POST /analyze/upload  - Analyze uploaded files")
    print("  POST /analyze/detailed - Get detailed analysis")
    print("  GET  /version         - API version info")

    app.run(host=args.host, port=args.port, debug=args.debug)
