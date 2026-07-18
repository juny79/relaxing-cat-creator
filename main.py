import os
from dotenv import load_dotenv
import time
from asset_manager import prepare_assets
from video_composer import create_long_video

# 환경 변수 로드
load_dotenv()

def main():
    print("==================================================")
    print("🐈 유튜브 힐링 명상 슬라이드쇼 롱폼 파이프라인 시작 🌿")
    print("==================================================")
    start_time = time.time()
    
    # 1단계 삭제: TTS 스크립트 기반 생성이 아닌, 이미지+BGM 기반 명상 채널 포맷으로 개편됨.
    
    # 2단계: 미디어 에셋 확보 (고양이 50, 자연 50, BGM)
    assets_data = prepare_assets(cat_count=50, nature_count=50)
    
    if not assets_data['images']:
        print("[오류] 다운로드된 이미지가 없어 파이프라인을 중단합니다.")
        return
        
    # 출력 경로 준비
    output_dir = "outputs"
    os.makedirs(output_dir, exist_ok=True)
    final_output_path = os.path.join(output_dir, "final_meditation_1hour.mp4")
    
    # 3단계: FFmpeg 렌더링 합성
    create_long_video(assets_data, final_output_path)
    
    elapsed = time.time() - start_time
    print("==================================================")
    print(f"🎉 1시간 롱폼 파이프라인 완료! (소요 시간: {elapsed:.2f}초)")
    print(f"영상 확인: {os.path.abspath(final_output_path)}")
    print("==================================================")

if __name__ == "__main__":
    main()
