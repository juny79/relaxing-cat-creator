# 🐈 힐링 고양이 쇼츠 자동화 파이프라인 (v1.0 초기 프로토타입)

사용자의 구체적인 기획과 피드백을 바탕으로 **비용 없이 구동 가능한 초기 프로토타입 파이프라인**을 구축하였습니다.
이 문서는 구축된 아키텍처와 1단계 실행 결과에 대한 요약 보고서입니다.

---

## 🛠 구현 완료 사항

1. **오케스트레이터 및 모듈화 구조 구축**
   - 역할에 따라 4개의 Python 스크립트 모듈로 분리하여 코드 가독성과 확장성을 높였습니다.
   - `script_generator.py`: **Upstage Solar API**와 연동하여 힐링/위로 자막 스크립트를 동적으로 생성합니다.
   - `asset_manager.py`: 오픈 API(`Cataas`)로 배경 이미지를 확보하고, Google TTS(`gTTS`)를 통해 텍스트를 오디오로 변환합니다.
   - `video_composer.py`: `MoviePy` 라이브러리를 통해 1080x1920 해상도의 60초 세로형 쇼츠 비디오로 합성합니다.
   - `main.py`: 위 모든 과정을 순차적으로 실행합니다.

2. **환경 변수(.env) 보안 세팅 적용**
   - API 키가 외부로 노출되지 않도록 `.env` 파일과 `python-dotenv` 패키지를 적용하여 환경 변수를 안전하게 관리합니다.

3. **GitHub 리포지토리 연동 완료**
   - `https://github.com/juny79/relaxing-cat-creator.git` 로컬 저장소와 원격 저장소 연동 및 `.gitignore` 적용 후 푸시를 완료했습니다.

---

## ✅ 1단계: 명상 스크립트 생성 테스트 완료

Solar API 키를 정상적으로 연동한 후 `script_generator.py`를 단독 실행하여 아래와 같은 성공적인 결과를 얻었습니다.

> **생성된 자막 컷 (테스트 결과)**
> - **자막 1:** "잠시 멈춰, 숨을 깊게 들이쉬어요. 자연의 소리와 고양이의 부드러운 울림이 당신을 감싸도록."
> - **자막 2:** "눈을 감고, 바람이 머리카락을 스치고, 햇살이 피부에 닿는 느낌을 떠올려보세요."
> - **자막 3:** "지금 이 순간, 그저 존재하세요. 당신은 이미 충분하고, 소중합니다."

---

## 🚀 파이프라인 전체 실행 방법 (예정)

현재는 단계별 테스트 중이며, 전체 파이프라인 렌더링을 위해서는 아래 명령어를 실행합니다.

```powershell
# 1. 작업 디렉토리 이동
cd C:\Users\user\.gemini\antigravity\scratch\relaxing-cat-creator

# 2. 필수 라이브러리 설치
pip install moviepy pillow gTTS requests python-dotenv

# 3. 전체 파이프라인 실행
python main.py
```

명령이 완료되면 `outputs` 폴더에 `final_healing_shorts.mp4` 비디오 파일이 생성됩니다.
