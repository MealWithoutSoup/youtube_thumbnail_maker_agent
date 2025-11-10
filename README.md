# YouTube Thumbnail Maker Agent

LangGraph 기반의 AI 에이전트로, YouTube 영상을 다운로드하여 음성을 텍스트로 변환하고, 내용을 요약한 뒤 자동으로 썸네일 이미지를 생성하는 완전 자동화 파이프라인입니다.

## 🛠️ 기술 스택

### AI/ML Models
![OpenAI](https://img.shields.io/badge/OpenAI-412991?style=for-the-badge&logo=openai&logoColor=white)
![Google Gemini](https://img.shields.io/badge/Google%20Gemini-8E75B2?style=for-the-badge&logo=google&logoColor=white)

**사용 모델**:
- OpenAI Whisper (음성→텍스트)
- OpenAI GPT-5-nano (요약 & 프롬프트 생성)
- Google Imagen 4.0 Fast (초안 썸네일)
- Google Gemini 2.5 Flash Image (최종 HD 편집)

### Frameworks & Tools
![LangChain](https://img.shields.io/badge/LangChain-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FFmpeg](https://img.shields.io/badge/FFmpeg-007808?style=for-the-badge&logo=ffmpeg&logoColor=white)
![Jupyter](https://img.shields.io/badge/Jupyter-F37626?style=for-the-badge&logo=jupyter&logoColor=white)

**핵심 도구**:
- LangGraph (워크플로우 오케스트레이션)
- yt-dlp (YouTube 다운로드)
- ffmpeg (오디오/비디오 처리)
- Pillow (이미지 처리)

## 🎯 핵심 해결 과제

### 1️⃣ OpenAI 이미지 API 인증 문제 → Google Gemini 마이그레이션

**문제**: OpenAI `gpt-image-1-mini` 모델 접근 불가 ❌

**해결**: Google Gemini의 2가지 모델로 대체 ✅
- **Imagen 4.0 Fast**: Text-to-Image로 3개 초안 생성
- **Gemini 2.5 Flash Image**: Image-to-Image로 최종 HD 편집

**결과**: 더 나은 품질과 유연한 편집 기능 확보

### 2️⃣ LangGraph Interrupt 타입 에러 → 순차적 분리

**문제**: 딕셔너리로 받을 때 `TypeError: string indices must be integers` 발생 ❌

**해결**: 2개의 순차적 interrupt로 분리 ✅
```python
# ❌ 실패: 딕셔너리 한 번에
answer = interrupt({"chosen": "...", "feedback": "..."})

# ✅ 성공: 순차적으로 2번
chosen = interrupt("Which thumbnail?")
feedback = interrupt("Provide feedback")
```

**근거**: [LangGraph 공식 문서 Best Practice](https://docs.langchain.com/oss/python/langgraph/interrupts)

## ⭐ 주요 기능

- **비디오 다운로드**: YouTube URL로부터 영상 자동 다운로드 (동영상 파일이 없을 시)
- **오디오 추출**: ffmpeg로 비디오 → 오디오 추출 (2배속 최적화)
- **음성 인식**: OpenAI Whisper API로 음성 → 텍스트 변환
- **자동 요약**: 텍스트를 청크로 분할하여 병렬 요약 처리
- **초안 썸네일 생성**: Google Imagen 4.0으로 3개의 초안 이미지 생성 (Text-to-Image) (스케일링 가능)
- **Human-in-the-Loop**: 사용자가 선택 및 피드백 제공 (LangGraph Interrupt)
- **최종 썸네일 편집**: Google Gemini 2.5 Flash로 피드백 반영한 HD 이미지 생성 (Image-to-Image)

## 🏗️ 아키텍처

```mermaid
graph TB
    start([START]) --> download[download_video<br/>YouTube 영상 다운로드]
    download --> extract[extract_audio<br/>오디오 추출 2배속]
    extract --> transcribe[transcribe_audio<br/>Whisper 음성→텍스트]
    transcribe --> dispatch1{dispatch_summarizers<br/>청크 분할}

    %% 병렬 요약 처리 (예시로 3개 표시)
    dispatch1 -.-> chunk1[summarize_chunk 1<br/>GPT 요약]
    dispatch1 -.-> chunk2[summarize_chunk 2<br/>GPT 요약]
    dispatch1 -.-> chunk3[summarize_chunk 3<br/>GPT 요약]
    dispatch1 -.-> chunkN[...more chunks...]

    chunk1 & chunk2 & chunk3 & chunkN --> mega[mega_summary<br/>최종 통합 요약]

    mega --> dispatch2{dispatch_artists<br/>3개 썸네일 작업}

    %% 병렬 썸네일 생성 (3개 고정)
    dispatch2 -.-> thumb1[generate_thumbnail 1<br/>Imagen 4.0]
    dispatch2 -.-> thumb2[generate_thumbnail 2<br/>Imagen 4.0]
    dispatch2 -.-> thumb3[generate_thumbnail 3<br/>Imagen 4.0]

    thumb1 & thumb2 & thumb3 --> human[human_feedback<br/>사용자 선택 & 피드백<br/>LangGraph Interrupt]

    human --> final[generate_hd_thumbnail<br/>Gemini 2.5 Flash<br/>최종 HD 이미지 편집]
    final --> end1([END])

    style start fill:#e1f5e1
    style end1 fill:#ffe1e1
    style dispatch1 fill:#fff4e1
    style dispatch2 fill:#fff4e1
    style human fill:#e1f0ff
    style chunk1 fill:#f0e1ff
    style chunk2 fill:#f0e1ff
    style chunk3 fill:#f0e1ff
    style chunkN fill:#f0e1ff
    style thumb1 fill:#ffe1f0
    style thumb2 fill:#ffe1f0
    style thumb3 fill:#ffe1f0
```

**주요 특징**:
- 🔀 **병렬 처리**: `summarize_chunk`와 `generate_thumbnail`은 동시에 실행되어 처리 시간 단축
- ⏸️ **Human-in-the-Loop**: LangGraph Interrupt로 사용자 피드백 수집
- 🎨 **2단계 이미지 생성**: Imagen 4.0 (초안) → Gemini 2.5 Flash (최종 편집)

### 🖼️ 생성 예시

**초안 썸네일 (Imagen 4.0 생성)**:

| 썸네일 1 | 썸네일 2 | 썸네일 3 |
|---------|---------|---------|
| ![thumbnail_1](thumbnail_1.png) | ![thumbnail_2](thumbnail_2.png) | ![thumbnail_3](thumbnail_3.png) |

**최종 HD 썸네일 (Gemini 2.5 Flash 편집)**:

![thumbnail_final](thumbnail_final.png)

사용자가 선택한 초안에 피드백을 반영하여 최종 고품질 썸네일을 생성합니다.

## ⚙️ 설치 및 설정

### 1. 필수 의존성 설치

**ffmpeg** (오디오 추출용):
```bash
# Windows
winget install ffmpeg

# macOS
brew install ffmpeg

# Linux
apt install ffmpeg
```

### 2. Python 패키지 설치

```bash
# uv 패키지 매니저 사용 (pyproject.toml)
uv sync

# Google Gemini 이미지 생성 패키지
uv add google-genai

# 기타 필수 패키지
uv add openai langgraph langchain yt-dlp
```

### 3. 환경 변수 설정

`.env` 파일 생성:
```bash
OPENAI_API_KEY="your_openai_api_key_here"
GEMINI_API_KEY="your_gemini_api_key_here"
LANGSMITH_API_KEY="your_langsmith_api_key_here"
```

**API 키 발급**:
- OpenAI: https://platform.openai.com/api-keys
- Google Gemini: https://aistudio.google.com/apikey
- LangSmith: https://smith.langchain.com/

## 📁 데이터 디렉토리 구조

프로젝트는 입력/출력 파일을 체계적으로 관리하기 위해 `data/` 디렉토리를 사용합니다:

```
data/
├── input/          # 입력 비디오 파일 저장 위치
│   └── your_video.mp4
└── output/         # 생성된 파일 자동 저장 위치
    ├── your_video.mp3           # 추출된 오디오
    ├── thumbnail_1.png          # 초안 썸네일 1
    ├── thumbnail_2.png          # 초안 썸네일 2
    ├── thumbnail_3.png          # 초안 썸네일 3
    └── thumbnail_final.png      # 최종 고품질 썸네일
```

**중요**:
- 입력 비디오는 `data/input/` 디렉토리에 넣으세요
- 모든 생성 파일은 자동으로 `data/output/`에 저장됩니다
- `.gitignore`에서 `data/output/*` 파일들은 무시됩니다

## 🚀 사용 방법

### 1. YouTube 영상 다운로드 및 준비

```bash
# download_youtube_video.py 수정 (URL 변경)
url = "https://www.youtube.com/watch?v=YOUR_VIDEO_ID"

# 실행
uv run download_youtube_video.py

# 다운로드된 영상을 data/input으로 이동
mv temp.mp4 data/input/your_video.mp4
```

### 2. 전체 파이프라인 실행

```bash
# Jupyter Notebook 실행
jupyter notebook main.ipynb

# 또는 Python 스크립트로 실행
uv run graph.py
```

**입력 경로 지정**:
```python
# graph.py 실행 시
graph.invoke({"video_file": "./data/input/your_video.mp4"})

# Jupyter Notebook에서
graph.invoke({"video_file": "./data/input/rhythm.mp4"})
```

### 3. LangGraph Studio에서 실행 (권장)

LangGraph Studio에서 `graph.py`를 열어 시각적으로 워크플로우를 실행하고 디버깅할 수 있습니다.

**LangGraph Studio 입력 설정**:
```json
{
  "video_file": "./data/input/your_video.mp4"
}
```

## 🔧 주요 문제 해결 과정

### 1. OpenAI 이미지 모델 접근 불가 → Google Gemini로 해결

#### 문제 상황
OpenAI의 이미지 생성 모델(`gpt-image-1-mini`)에 대한 인증 문제로 썸네일 생성이 불가능했습니다.

```python
# 실패한 OpenAI 방식
client = OpenAI()
result = client.images.generate(
    model="gpt-image-1-mini",  # 접근 불가
    prompt=thumbnail_prompt,
)
```

#### 해결 방법
Google Gemini의 **2가지 이미지 생성 모델**을 활용하여 이미지 생성 기능을 구현했습니다.

##### 1) 초안 썸네일 생성: Imagen 4.0 Fast Generate
Text-to-Image 생성으로 3개의 초안 썸네일을 만듭니다.

```python
# Imagen 4.0 - 초안 썸네일 생성 (Text-to-Image)
from google import genai
from google.genai import types

GOOGOLE_IMAGE_GEN = "imagen-4.0-fast-generate-001"
client = genai.Client()  # GEMINI_API_KEY 자동 인식

response = client.models.generate_images(
    model=GOOGOLE_IMAGE_GEN,
    prompt=thumbnail_prompt,
    config=types.GenerateImagesConfig(
        number_of_images=1,
        aspect_ratio="16:9",  # YouTube 썸네일 표준 비율
    )
)

# 이미지 저장
for generated_image in response.generated_images:
    generated_image.image.save(f"./data/output/thumbnail_{concept_id}.png")
```

##### 2) 최종 HD 썸네일: Gemini 2.5 Flash Image (나노바나나)
사용자 피드백을 반영한 Image-to-Image 편집으로 최종 썸네일을 생성합니다.

```python
# Gemini 2.5 Flash Image - 최종 HD 썸네일 (Image-to-Image 편집)
GOOGOLE_IMAGE_NANO_BANANA = "gemini-2.5-flash-image"

# 선택된 초안 이미지 로드
image = Image.open(f"./data/output/thumbnail_{chosen_num}.png")

response = client.models.generate_content(
    model=GOOGOLE_IMAGE_NANO_BANANA,
    contents=[final_thumbnail_prompt, image],  # 프롬프트 + 기존 이미지
)

for part in response.parts:
    if part.inline_data is not None:
        final_image = part.as_image()
        final_image.save("./data/output/thumbnail_final.png")
```

#### 주요 차이점
| 항목 | OpenAI | Google Imagen 4.0 | Google Gemini 2.5 Flash |
|------|--------|-------------------|-------------------------|
| 모델 | `gpt-image-1-mini` | `imagen-4.0-fast-generate-001` | `gemini-2.5-flash-image` |
| 용도 | - | 초안 생성 (Text-to-Image) | 최종 편집 (Image-to-Image) |
| 인증 | API 키 접근 문제 ❌ | 정상 작동 ✅ | 정상 작동 ✅ |
| 비율 설정 | `size="auto"` | `aspect_ratio="16:9"` 명시 | 입력 이미지 비율 유지 |
| 반환 형식 | base64 디코딩 필요 | `.image.save()` 메서드 | `.as_image()` 메서드 |
| 비용 | N/A | $0.039/이미지 (1290 토큰) | 멀티모달 입력 비용 |
| 특징 | - | 빠른 생성 속도 | 이미지 편집 및 개선 기능 |

### 2. LangSmith Interrupt 딕셔너리 문제 → 순차적 Interrupt로 해결

#### 문제 상황
LangGraph Studio/Cloud에서 `interrupt()`에 딕셔너리를 전달했을 때, 응답을 제대로 파싱하지 못하고 타입 에러가 발생했습니다.

```python
# 실패한 방식 - 딕셔너리로 한 번에 받기
def human_feedback(state: State):
    answer = interrupt({
        "chosen_thumbnail": "Which thumbnail do you like the most?",
        "user_feedback": "Provide feedback...",
    })

    user_feedback = answer["user_feedback"]  # TypeError!
    chosen_prompt = answer["chosen_thumbnail"]
```

**에러 메시지**:
```
TypeError: string indices must be integers, not 'str'
```

#### 원인 분석
- `interrupt()`는 JSON-serializable한 값만 전달해야 함
- 복잡한 딕셔너리 구조는 LangGraph Studio/Cloud API에서 제대로 직렬화/역직렬화되지 않을 수 있음
- LangGraph 공식 문서에서도 **순차적인 간단한 interrupt 사용을 권장**

#### 해결 방법
딕셔너리를 **2개의 순차적 interrupt로 분리**하여 해결했습니다.

```python
# 성공한 방식 - 순차적으로 2번 interrupt
def human_feedback(state: State):
    # 첫 번째 interrupt: 썸네일 선택
    chosen_prompt = interrupt("Which thumbnail do you like the most?")

    # 두 번째 interrupt: 피드백 입력
    user_feedback = interrupt(
        "Provide any feedback or changes you'd like for the final thumbnail."
    )

    # 외부에서 딕셔너리로 조합
    answer = {
        "chosen_prompt": chosen_prompt,
        "user_feedback": user_feedback
    }

    print(f"answer = {answer}")

    return {
        "user_feedback": answer["user_feedback"],
        "chosen_prompt": state["thumbnail_prompts"][answer["chosen_prompt"] - 1],
        "chosen_num": answer["chosen_prompt"],
    }
```

#### 핵심 원칙 (LangGraph 공식 문서)

✅ **DO (권장)**:
- 간단한 값(문자열, 숫자, 불리언)만 `interrupt()`에 전달
- 여러 입력이 필요하면 순차적으로 여러 번 `interrupt()` 호출
- 항상 같은 순서로 interrupt 호출 (조건문으로 순서 변경 금지)
- 외부에서 값을 조합하여 딕셔너리 생성

❌ **DON'T (비권장)**:
- 복잡한 딕셔너리를 interrupt에 전달
- 함수, 클래스 인스턴스 등 직렬화 불가능한 객체 전달
- 조건부로 interrupt 순서 변경
- 루프 내에서 가변 개수의 interrupt 호출

#### 동작 방식
1. **첫 번째 interrupt 실행** → LangGraph Studio에 "Which thumbnail..." 표시
2. **사용자 입력** → 숫자 입력 (예: `1`)
3. **`chosen_prompt`에 할당** → `int` 타입으로 저장
4. **두 번째 interrupt 실행** → "Provide feedback..." 표시
5. **사용자 입력** → 텍스트 입력 (예: `"Make it brighter"`)
6. **`user_feedback`에 할당** → `str` 타입으로 저장
7. **딕셔너리 조합** → 외부에서 안전하게 조합

이 패턴은 **LangGraph 공식 문서의 Best Practice**이며, LangGraph Studio/Cloud 환경에서 안정적으로 작동합니다.

## 📂 프로젝트 구조

```
Youtube-Thumbnail-Maker-Agent/
├── graph.py                                      # 메인 LangGraph 워크플로우
├── download_youtube_video.py                     # YouTube 다운로더
├── main.ipynb                                    # Jupyter 노트북 (테스트용)
├── 01.Audio-Extraction-and-Transcription.ipynb  # 오디오 추출 및 변환 프로토타입
├── 02.Summarizer-Nodes.ipynb                    # 요약 노드 프로토타입
├── 03.Thumbnail Sketcher Nodes.ipynb            # 썸네일 생성 프로토타입
├── 04.Human Feedback.ipynb                      # Human-in-the-Loop 프로토타입
├── data/                                         # 데이터 디렉토리
│   ├── input/                                    # 입력 비디오 파일
│   │   └── .gitkeep
│   └── output/                                   # 생성된 파일 (gitignored)
│       └── .gitkeep
├── .env                                          # 환경 변수 (gitignore)
├── .env.example                                  # 환경 변수 템플릿
├── .gitignore                                    # Git 무시 파일 목록
├── pyproject.toml                                # uv 프로젝트 설정
├── CLAUDE.md                                     # Claude Code 가이드
├── README.md                                     # 이 파일
└── docs/
    ├── graph/
    │   └── 01-video-transcription-workflow.md
    ├── openai-video-transcription-tips.md
    └── python-docstring-guide.md
```

## 💰 비용 최적화

### 1. 오디오 2배속 처리
```python
command = [
    "ffmpeg", "-i", video_file,
    "-filter:a", "atempo=2.0",  # 2배속
    "-y", output_file,
]
```
- Whisper API는 재생 시간 기준 과금 ($0.006/분)
- 2배속 처리로 **비용 50% 절감**

### 2. 청크 병렬 처리
```python
def dispatch_summarizers(state: State) -> list[Send]:
    return [Send("summarize_chunk", chunk) for chunk in chunks]
```
- LangGraph의 `Send` 메커니즘으로 자동 병렬화
- 실행 시간 단축 (비용은 동일)

### 3. 2단계 이미지 생성 전략
프로젝트는 **2가지 Google Gemini 모델**을 단계별로 사용하여 효율성과 품질을 동시에 확보합니다:

**초안 생성 단계 (Imagen 4.0 Fast)**:
- 모델: `imagen-4.0-fast-generate-001`
- 용도: 3개의 초안 썸네일 빠르게 생성
- 비용: $0.039/이미지 (1290 토큰)
- 특징: 빠른 생성 속도로 여러 옵션 제공

**최종 편집 단계 (Gemini 2.5 Flash Image)**:
- 모델: `gemini-2.5-flash-image`
- 용도: 사용자 선택 + 피드백 반영한 최종 이미지 편집
- 비용: 멀티모달 입력 비용 (이미지 + 텍스트)
- 특징: 기존 이미지를 개선하여 품질 향상

## 📋 다음 단계

- [ ] 비용 추적 노드 (API 호출 비용 자동 계산)
- [ ] 다국어 지원 (한국어 → 영어 번역)

## 📄 라이선스

MIT License

## 🔗 참고 자료

- [LangGraph 공식 문서](https://langchain-ai.github.io/langgraph/)
- [OpenAI Whisper API](https://platform.openai.com/docs/guides/speech-to-text)
- [Google Gemini Imagen](https://ai.google.dev/gemini-api/docs/imagen)
- [LangGraph Interrupts Best Practices](https://docs.langchain.com/oss/python/langgraph/interrupts)
