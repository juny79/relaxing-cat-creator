import os
import requests
from PIL import Image, ImageDraw, ImageFont
from gtts import gTTS

def ensure_dirs():
    """자산 및 출력 디렉토리가 존재하는지 확인하고 생성합니다."""
    # 프로젝트 기준 상대 경로
    for directory in ['assets/images', 'assets/audio', 'outputs']:
        os.makedirs(directory, exist_ok=True)

def download_placeholder_image(output_path: str):
    """
    초기 테스트 비용 절감을 위해 무료 고양이 이미지 서비스(Cataas)를 활용하여 
    귀여운 고양이 사진을 다운로드합니다.
    (추후 이 부분을 Hugging Face 지브리 모델 API 등으로 교체 가능합니다.)
    """
    url = "https://cataas.com/cat/cute"
    print("고양이 이미지를 무료 API에서 가져오는 중...")
    try:
        response = requests.get(url, timeout=15)
        response.raise_for_status()
        with open(output_path, 'wb') as f:
            f.write(response.content)
        print(f"이미지 저장 완료: {output_path}")
        return True
    except Exception as e:
        print(f"이미지 다운로드 실패, 대체(Placeholder) 이미지 생성 중... ({e})")
        # 다운로드 실패 시 Pillow로 기본 플레이스홀더 이미지(1080x1920 세로형) 생성
        img = Image.new('RGB', (1080, 1920), color=(40, 50, 60))
        d = ImageDraw.Draw(img)
        # 텍스트 렌더링을 위해 기본 폰트 사용 (한글 깨짐 방지는 나중에 폰트 파일로 해결)
        try:
            d.text((300, 960), "Relaxing Cat Placeholder", fill=(200, 200, 200))
        except Exception:
            pass
        img.save(output_path)
        return False

def generate_tts_audio(text: str, index: int) -> str:
    """
    구글의 무료 Text-to-Speech(gTTS) 라이브러리를 사용하여 
    입력된 텍스트를 한국어 음성 mp3 파일로 변환합니다.
    """
    output_path = f"assets/audio/voice_{index}.mp3"
    print(f"자막 {index} TTS 변환 중: '{text}'")
    try:
        # 명상 느낌을 위해 약간 느린 속도를 적용할 수도 있으나 기본 속도로 진행
        tts = gTTS(text=text, lang='ko', slow=False)
        tts.save(output_path)
        return output_path
    except Exception as e:
        print(f"TTS 생성 실패 (자막 {index}): {e}")
        return ""

def prepare_assets(script_lines: list[str]) -> dict:
    """전체 스크립트를 받아 필요한 이미지와 오디오 자산을 일괄 준비합니다."""
    ensure_dirs()
    
    # 1. 시각 자산(이미지) 확보
    image_path = "assets/images/background.jpg"
    download_placeholder_image(image_path)
    
    # 2. 청각 자산(음성) 확보
    audio_paths = []
    for i, line in enumerate(script_lines):
        path = generate_tts_audio(line, i)
        if path:
            audio_paths.append(path)
            
    # TODO: 힐링 배경음악(BGM) 및 자연 소리는 초기 테스트에서 저작권 문제와 비용을 
    # 피하기 위해 로컬의 아주 짧은 무음/테스트 오디오를 쓰거나 생략할 수 있습니다.
            
    return {
        "image": image_path,
        "voices": audio_paths
    }

if __name__ == "__main__":
    # 단독 테스트 실행
    sample_scripts = [
        "오늘 하루도 정말 고생 많으셨어요.",
        "따뜻한 고양이 곁에서 잠시 쉬어가는 건 어떨까요?",
        "비우는 만큼 새로운 평온이 찾아올 거예요."
    ]
    assets = prepare_assets(sample_scripts)
    print("\n자산 준비 결과:")
    print(assets)
