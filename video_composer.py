import os
import subprocess
from PIL import Image
import imageio_ffmpeg

def resize_and_crop(image_path, target_width=1920, target_height=1080):
    """이미지를 1920x1080(16:9 가로형) 규격으로 크롭하고 덮어씁니다."""
    try:
        with Image.open(image_path) as img:
            # 이미 1920x1080이면 패스
            if img.width == target_width and img.height == target_height:
                return
            
            # 리사이즈 및 크롭 로직 (비율 유지하면서 꽉 채우기)
            img_ratio = img.width / img.height
            target_ratio = target_width / target_height
            
            if img_ratio > target_ratio:
                # 이미지가 가로로 더 김 -> 높이를 맞추고 가로를 자름
                new_h = target_height
                new_w = int(new_h * img_ratio)
                img = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
                left = (new_w - target_width) / 2
                img = img.crop((left, 0, left + target_width, target_height))
            else:
                # 이미지가 세로로 더 김 -> 가로를 맞추고 세로를 자름
                new_w = target_width
                new_h = int(new_w / img_ratio)
                img = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
                top = (new_h - target_height) / 2
                img = img.crop((0, top, target_width, top + target_height))
                
            img = img.convert('RGB')
            img.save(image_path, "JPEG", quality=90)
    except Exception as e:
        print(f"이미지 리사이즈 실패 ({image_path}): {e}")

def create_long_video(assets_data: dict, output_path: str):
    """
    고양이와 자연 사진을 교차 배치하여 FFmpeg로 1시간 길이의 영상을 렌더링합니다.
    """
    print("\n[3단계] FFmpeg 기반 장편(1시간) 렌더링 준비 중...")
    
    images = assets_data.get('images', [])
    bgm_path = assets_data.get('bgm', '')
    
    if not images:
        print("에러: 확보된 이미지 에셋이 없습니다.")
        return
        
    # 고양이와 자연 리스트 분리
    cats = sorted([img['path'] for img in images if img['type'] == 'cat'])
    natures = sorted([img['path'] for img in images if img['type'] == 'nature'])
    
    # 교차 결합 (고양이 1장 -> 자연 1장 -> 고양이 1장 ...)
    mixed_list = []
    max_len = max(len(cats), len(natures))
    for i in range(max_len):
        if i < len(cats):
            mixed_list.append(cats[i])
        if i < len(natures):
            mixed_list.append(natures[i])
            
    # FFmpeg 안전 구동을 위해 모든 이미지를 1920x1080 규격으로 리사이즈/크롭
    print(f"총 {len(mixed_list)}장의 이미지를 규격화(1920x1080) 중입니다...")
    for path in mixed_list:
        resize_and_crop(path)
        
    # FFmpeg concat 데먹서용 slides.txt 작성
    slides_file = "assets/slides.txt"
    try:
        with open(slides_file, 'w', encoding='utf-8') as f:
            for path in mixed_list:
                # 윈도우 경로 백슬래시를 슬래시로 변경해야 ffmpeg가 안전하게 인식
                safe_path = os.path.abspath(path).replace('\\', '/')
                f.write(f"file '{safe_path}'\n")
                f.write("duration 5\n")
            
            # 마지막 프레임의 버그 방지를 위해 마지막 파일 한번 더 명시
            if mixed_list:
                last_safe = os.path.abspath(mixed_list[-1]).replace('\\', '/')
                f.write(f"file '{last_safe}'\n")
    except Exception as e:
        print(f"slides.txt 작성 실패: {e}")
        return

    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    
    # FFmpeg 명령어 구성 (1시간: 3600초)
    print("FFmpeg 렌더링 프로세스를 시작합니다 (목표: 1시간 재생)...")
    ffmpeg_cmd = [
        ffmpeg_exe, "-y",
        "-stream_loop", "-1",           # 이미지 슬라이드쇼 시퀀스 무한 반복
        "-f", "concat",
        "-safe", "0",
        "-i", slides_file,
        "-stream_loop", "-1",           # BGM 오디오 무한 반복
        "-i", bgm_path,
        "-c:v", "libx264",
        "-preset", "ultrafast",         # 빠른 인코딩을 위해 (필요시 medium 등 조절 가능)
        "-t", "3600",                   # 3600초 (1시간)
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "128k",
        "-shortest",
        output_path
    ]
    
    # BGM 파일이 없거나 깨진 더미 파일일 경우 오디오 입력 제거 방어 코드
    if not os.path.exists(bgm_path) or os.path.getsize(bgm_path) < 100:
        print("경고: 유효한 BGM 파일이 없습니다. 비디오 스트림만 렌더링합니다.")
        # -stream_loop -1 -i bgm, -c:a aac -b:a 128k 제거
        ffmpeg_cmd = [
            ffmpeg_exe, "-y",
            "-stream_loop", "-1", "-f", "concat", "-safe", "0", "-i", slides_file,
            "-c:v", "libx264", "-preset", "ultrafast", "-t", "3600", "-pix_fmt", "yuv420p", output_path
        ]

    try:
        # Popen을 쓰지 않고 run을 써서 결과가 끝날 때까지 대기
        subprocess.run(ffmpeg_cmd, check=True)
        print(f"🚀 장편 영상 렌더링이 완료되었습니다! 파일 위치: {output_path}")
    except subprocess.CalledProcessError as e:
        print(f"\n[오류] FFmpeg 실행 중 에러 발생: {e}")
        print("현재 PC 환경에 'FFmpeg'가 시스템 환경 변수(PATH)에 등록되어 있는지 확인해주세요!")

if __name__ == "__main__":
    # 단독 테스트 로직
    pass
