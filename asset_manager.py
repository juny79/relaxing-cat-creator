import os
import requests
import time

def download_file(url, output_path):
    """지정된 URL에서 파일을 다운로드하여 output_path에 저장합니다."""
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        with open(output_path, 'wb') as f:
            f.write(response.content)
        return True
    except Exception as e:
        print(f"다운로드 실패 ({url}): {e}")
        return False

def prepare_assets(cat_count=50, nature_count=50):
    """
    고양이 사진과 자연 사진을 번갈아가며 다운로드하고, 배경 음악(BGM)을 준비합니다.
    (TTS 기능은 롱폼 슬라이드쇼 개편에 따라 제거됨)
    """
    print(f"\n[2단계] 에셋 준비 시작: 고양이 사진 {cat_count}장, 자연 사진 {nature_count}장 다운로드...")
    
    # 디렉토리 준비
    img_dir = "assets/images"
    audio_dir = "assets/audio"
    os.makedirs(img_dir, exist_ok=True)
    os.makedirs(audio_dir, exist_ok=True)
    
    # 이전 파일들 정리 (선택사항이나 용량 관리를 위해 삭제)
    for f in os.listdir(img_dir):
        if f.startswith("cat_") or f.startswith("nature_"):
            os.remove(os.path.join(img_dir, f))
            
    images = []
    
    # 1. 고양이 이미지 다운로드 (가로형 1920x1080 비율 지향)
    print("고양이 이미지 다운로드 중...")
    for i in range(cat_count):
        cat_url = f"https://cataas.com/cat?type=sq&width=1920&height=1080&t={time.time()}"
        file_path = os.path.join(img_dir, f"cat_{i:03d}.jpg")
        if download_file(cat_url, file_path):
            images.append({'type': 'cat', 'path': file_path})
            
    # 2. 자연 풍경 이미지 다운로드 (가로형 1920x1080 비율)
    print("자연 풍경 이미지 다운로드 중...")
    for i in range(nature_count):
        nature_url = f"https://picsum.photos/1920/1080?nature&random={i}"
        file_path = os.path.join(img_dir, f"nature_{i:03d}.jpg")
        if download_file(nature_url, file_path):
            images.append({'type': 'nature', 'path': file_path})
            
    print(f"이미지 확보 완료: 총 {len(images)}장")

    # 3. 명상용 BGM 다운로드
    print("백그라운드 음악(BGM) 확보 중...")
    bgm_path = os.path.join(audio_dir, "healing_bgm.mp3")
    bgm_url = "https://freepd.com/music/Relaxing.mp3" # Public Domain 무료 라이선스 음악
    
    if not download_file(bgm_url, bgm_path):
        print("BGM 원격 다운로드 실패. 자체 무음 더미 오디오 파일을 임시로 생성합니다.")
        # 만약 원격 URL이 막혔다면 임시 파일로 폴백
        with open(bgm_path, "wb") as f:
            f.write(b"") # ffmpeg에서 인식이 안될 수 있으므로 주의 (이후 video_composer에서 보완)
            
    print(f"BGM 저장 완료: {bgm_path}")
    
    return {
        'images': images,
        'bgm': bgm_path
    }

if __name__ == "__main__":
    print("--- 에셋 매니저 단독 테스트 ---")
    # 테스트를 위해 5장씩만 다운로드
    result = prepare_assets(5, 5)
    print("준비된 이미지 갯수:", len(result['images']))
