# MVP Engagement Detection System

학습자의 얼굴과 오디오를 분석하여 몰입도를 측정하는 MVP 시스템입니다.

## 프로젝트 구조

```
mvp-engagement/
├── data/
│   ├── raw/              # 원본 영상, 오디오
│   ├── processed/        # 전처리된 데이터
│   └── pretrained/       # 사전학습 모델
├── models/               # 학습된 모델
├── src/
│   ├── face_module.py    # 얼굴 감지 및 분석
│   ├── audio_module.py   # 오디오 분석
│   ├── fusion.py         # 멀티모달 퓨전
│   ├── main.py           # 메인 파이프라인
│   └── api.py            # REST API
├── tests/                # 테스트 코드
├── notebooks/            # 주피터 노트북
└── requirements.txt      # 의존성
```

## 설치 방법

### 1. 가상환경 설정

```bash
python3 -m venv venv
source venv/bin/activate  # macOS/Linux
# 또는
.\venv\Scripts\activate  # Windows
```

### 2. 의존성 설치

```bash
pip install -r requirements.txt
```

## 사용 방법

### CLI 사용

```bash
# 기본 분석
python src/main.py video.mp4

# 별도 오디오 파일과 함께
python src/main.py video.mp4 --audio audio.wav

# 결과 저장
python src/main.py video.mp4 --output results/

# 커스텀 가중치
python src/main.py video.mp4 --face-weight 0.7 --audio-weight 0.3
```

### API 서버 실행

```bash
python src/api.py --port 5000
```

### API 호출 예시

```bash
# 파일 경로로 분석
curl -X POST http://localhost:5000/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "video_path": "/path/to/video.mp4",
    "audio_path": "/path/to/audio.wav"
  }'

# 파일 업로드로 분석
curl -X POST http://localhost:5000/analyze/upload \
  -F "video=@video.mp4" \
  -F "audio=@audio.wav"
```

### 응답 예시

```json
{
  "engagement_level": "매우높음",
  "fused_score": 0.82,
  "face_score": 0.85,
  "audio_score": 0.78,
  "assessment": {
    "summary": "학습자가 집중하고 있습니다.",
    "face_assessment": "얼굴이 화면을 향하고 있으며 주의를 기울이고 있습니다.",
    "audio_assessment": "학습에 적합한 오디오 환경입니다.",
    "recommendations": []
  }
}
```

## API 엔드포인트

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | 헬스 체크 |
| `/analyze` | POST | 파일 경로로 분석 |
| `/analyze/upload` | POST | 파일 업로드로 분석 |
| `/analyze/detailed` | POST | 상세 분석 결과 |
| `/version` | GET | API 버전 정보 |

## 테스트 실행

```bash
pytest tests/ -v
```

## 몰입도 분류 기준

| 레벨 | 점수 범위 | 설명 |
|------|-----------|------|
| 매우높음 | 0.80 - 1.00 | 집중 상태 |
| 높음 | 0.65 - 0.79 | 양호한 집중 |
| 보통 | 0.45 - 0.64 | 일반적 상태 |
| 낮음 | 0.25 - 0.44 | 주의 필요 |
| 매우낮음 | 0.00 - 0.24 | 즉각 개입 필요 |

## 기술 스택

- **Face Detection**: MediaPipe Face Detection & Face Mesh
- **Audio Analysis**: Librosa, YAMNet
- **API Framework**: Flask
- **ML Framework**: TensorFlow, PyTorch

## 성능 목표

- 얼굴 감지율: ≥ 90%
- 오디오 분류 정확도: ≥ 75%
- 처리 속도: ≥ 5 FPS

## 라이선스

MIT License
