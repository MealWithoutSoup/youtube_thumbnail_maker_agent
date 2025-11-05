# 01. Video Transcription Workflow

## 개요

LangGraph를 사용하여 비디오 파일에서 음성을 추출하고 텍스트로 변환하는 자동화 워크플로우입니다.

## 워크플로우 아키텍처

```mermaid
graph LR
    START([START]) --> extract_audio[Extract Audio]
    extract_audio --> transcribe_audio[Transcribe Audio]
    transcribe_audio --> END([END])

    style START fill:#90EE90
    style END fill:#FFB6C1
    style extract_audio fill:#87CEEB
    style transcribe_audio fill:#DDA0DD
```

## State 정의

```python
from typing import TypedDict

class State(TypedDict):
    video_file: str      # 입력 비디오 파일 경로 (예: "rhythm.mp4")
    audio_file: str      # 추출된 오디오 파일 경로 (예: "rhythm.mp3")
    transcription: str   # 변환된 텍스트 결과
```

## 노드 설명

### 1. Extract Audio 노드

**목적**: 비디오 파일에서 오디오를 추출하고 2배속으로 변환

**처리 과정**:
- ffmpeg를 사용하여 MP4 → MP3 변환
- `atempo=2.0` 필터로 2배속 처리 (비용 절감 50%)
- 출력 파일명: `{video_file}.mp3`

**코드**:
```python
def extract_audio(state: State):
    output_file = state["video_file"].replace("mp4", "mp3")
    command = [
        "ffmpeg",
        "-i", state["video_file"],      # 입력 파일
        "-filter:a", "atempo=2.0",       # 2배속 처리
        "-y",                             # 덮어쓰기 자동 승인
        output_file,
    ]
    subprocess.run(command)
    return {"audio_file": output_file}
```

**입력**:
- `state["video_file"]`: 비디오 파일 경로

**출력**:
- `audio_file`: 추출된 오디오 파일 경로

---

### 2. Transcribe Audio 노드

**목적**: 오디오 파일을 OpenAI Whisper API로 텍스트 변환

**처리 과정**:
- OpenAI Whisper-1 모델 사용
- 영어(en) 언어 설정
- 고유명사 힌트 제공 (정확도 향상)

**코드**:
```python
def transcribe_audio(state: State):
    client = OpenAI()
    with open(state["audio_file"], "rb") as audio_file:
        transcription = client.audio.transcriptions.create(
            model="whisper-1",
            response_format="text",
            file=audio_file,
            language="en",
            prompt="Netherlands, Rotterdam, Amsterdam, The Hage",  # 고유명사 힌트
        )
        return {"transcription": transcription}
```

**입력**:
- `state["audio_file"]`: 오디오 파일 경로

**출력**:
- `transcription`: 변환된 텍스트

**주요 파라미터**:
- `model`: `whisper-1` (OpenAI Whisper 모델)
- `response_format`: `text` (순수 텍스트 반환)
- `language`: `en` (영어)
- `prompt`: 고유명사 힌트 (네덜란드 도시명 등)

---

## 그래프 구성

```python
from langgraph.graph import END, START, StateGraph

graph_builder = StateGraph(State)

# 노드 추가
graph_builder.add_node("extract_audio", extract_audio)
graph_builder.add_node("transcribe_audio", transcribe_audio)

# 엣지 연결 (워크플로우 순서)
graph_builder.add_edge(START, "extract_audio")
graph_builder.add_edge("extract_audio", "transcribe_audio")
graph_builder.add_edge("transcribe_audio", END)

# 그래프 컴파일
graph = graph_builder.compile()
```

## 실행 예시

### 입력
```python
result = graph.invoke({"video_file": "rhythm.mp4"})
```

### 출력
```python
{
    'video_file': 'rhythm.mp4',
    'audio_file': 'rhythm.mp3',
    'transcription': "What's happening? In most songs, you can count to 43 1, 2, 3, 4..."
}
```

## 데이터 플로우 다이어그램

```mermaid
sequenceDiagram
    participant User
    participant Graph
    participant ExtractAudio
    participant TranscribeAudio
    participant FFmpeg
    participant OpenAI

    User->>Graph: invoke({"video_file": "rhythm.mp4"})
    Graph->>ExtractAudio: state = {"video_file": "rhythm.mp4"}
    ExtractAudio->>FFmpeg: 2배속 오디오 추출
    FFmpeg-->>ExtractAudio: rhythm.mp3
    ExtractAudio-->>Graph: {"audio_file": "rhythm.mp3"}

    Graph->>TranscribeAudio: state = {..., "audio_file": "rhythm.mp3"}
    TranscribeAudio->>OpenAI: Whisper API 호출
    OpenAI-->>TranscribeAudio: 텍스트 변환 결과
    TranscribeAudio-->>Graph: {"transcription": "..."}

    Graph-->>User: 전체 결과 반환
```

## 주요 특징

### ✅ 장점

1. **비용 절감**: 2배속 처리로 OpenAI API 비용 50% 절감
2. **모듈화**: 각 노드가 독립적으로 작동 (유지보수 용이)
3. **확장성**: LangGraph로 추가 노드 쉽게 연결 가능
4. **정확도**: 고유명사 힌트로 변환 정확도 향상

### 🔧 필수 요구사항

- **ffmpeg**: 오디오 추출 도구
- **OpenAI API Key**: Whisper API 사용
- **Python 패키지**:
  - `langgraph`
  - `openai`
  - `typing`

### ⚙️ 환경 변수

```bash
# .env 파일
OPENAI_API_KEY=your_api_key_here
```

## 비용 분석

| 항목 | 원본 (10분) | 2배속 (5분) | 절감 |
|------|------------|------------|------|
| 처리 시간 | 10분 | 5분 | 50% |
| OpenAI 비용 | $0.06 | $0.03 | 50% |

**계산식**: $0.006/분 × 처리 시간

## 개선 가능 영역

1. **에러 핸들링**: ffmpeg 실패 시 재시도 로직
2. **진행 상황 표시**: 오디오 추출 및 변환 진행률
3. **배치 처리**: 여러 비디오 파일 동시 처리
4. **후처리**: 텍스트 정제 및 포맷팅 노드 추가
5. **캐싱**: 이미 처리된 파일 재처리 방지

## 확장 가능성

```mermaid
graph LR
    START([START]) --> extract_audio[Extract Audio]
    extract_audio --> transcribe_audio[Transcribe Audio]
    transcribe_audio --> clean_text[Clean Text]
    clean_text --> generate_thumbnail[Generate Thumbnail]
    generate_thumbnail --> END([END])

    style START fill:#90EE90
    style END fill:#FFB6C1
    style extract_audio fill:#87CEEB
    style transcribe_audio fill:#DDA0DD
    style clean_text fill:#F0E68C
    style generate_thumbnail fill:#FFA07A
```

**향후 추가 가능한 노드**:
- `clean_text`: 텍스트 정제 (문장부호, 대소문자 등)
- `generate_thumbnail`: AI로 썸네일 생성
- `translate`: 다국어 번역
- `summarize`: 요약 생성
- `sentiment_analysis`: 감정 분석

---

**생성일**: 2025-11-05
**버전**: 1.0.0
**상태**: Production Ready ✅
