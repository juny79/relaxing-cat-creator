import os
from dotenv import load_dotenv
from script_generator import generate_meditation_script
from asset_manager import prepare_assets
from video_composer import create_shorts_video

load_dotenv()

def run_pipeline():
    print("=" * 50)
    print("🐈 유튜브 힐링 쇼츠 자동화 파이프라인 시작 🌿")
    print("=" * 50)
    
    # 1. 텍스트 스크립트 생성 (Solar API 연동)
    # 실제 사용 시: set UPSTAGE_API_KEY=your_key
    api_key = os.environ.get("UPSTAGE_API_KEY", "")
    print("\n[1단계] 명상 및 위로 텍스트 생성 중...")
    if not api_key:
        print("(주의: UPSTAGE_API_KEY 환경변수가 없어 기본 문구가 사용됩니다.)")
        
    scripts = generate_meditation_script(api_key)
    for i, text in enumerate(scripts):
        print(f"  - 자막 컷 {i+1}: {text}")
        
    # 2. 이미지 및 오디오 자산 준비 (비용 무료 로직 적용)
    print("\n[2단계] 미디어 에셋(이미지, 음성) 확보 중...")
    assets = prepare_assets(scripts)
    image_path = assets['image']
    audio_paths = assets['voices']
    
    # 3. 비디오 렌더링 (MoviePy 합성)
    print("\n[3단계] 최종 쇼츠 비디오 렌더링 시작...")
    output_path = "outputs/final_healing_shorts.mp4"
    
    # 생성된 에셋 파일들이 유효한지 확인 후 렌더링 호출
    if os.path.exists(image_path) and len(audio_paths) > 0:
        create_shorts_video(image_path, audio_paths, scripts, output_path)
        print("\n" + "=" * 50)
        print(f"🎉 파이프라인 완료! 영상 확인: {os.path.abspath(output_path)}")
        print("=" * 50)
    else:
        print("❌ 에셋 생성에 실패하여 렌더링을 진행할 수 없습니다.")

if __name__ == "__main__":
    run_pipeline()
