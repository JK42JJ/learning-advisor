# Test Data Directory

이 디렉토리에는 테스트용 영상과 오디오 파일을 저장합니다.

## 디렉토리 구조

```
raw/
├── videos/           # 테스트 비디오 파일
│   ├── focused/      # 집중 상태 영상
│   ├── distracted/   # 산만한 상태 영상
│   └── sleepy/       # 졸린 상태 영상
├── audio/            # 오디오 파일
│   ├── speech/       # 음성/강의 오디오
│   ├── noise/        # 배경 소음
│   └── music/        # 음악
└── metadata.json     # 데이터 메타정보
```

## 테스트 데이터 수집 가이드

### 비디오 (5-10개)
- 각 1-5분 길이
- 720p 이상 권장
- 다양한 집중도 상태 포함

### 오디오 (20-30개)
- 강의/음성 샘플
- 배경 소음 (카페, 거리, 사무실)
- 각 10-30초 길이

## 공개 데이터셋

### 오디오
- ESC-50: https://github.com/karolpiczak/ESC-50
- AudioSet: https://research.google.com/audioset/

### 비디오 (참고용)
- DAiSEE: https://iith.ac.in/~daisee-dataset/
