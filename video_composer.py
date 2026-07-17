import os
import PIL.Image
if not hasattr(PIL.Image, 'ANTIALIAS'):
    PIL.Image.ANTIALIAS = getattr(PIL.Image, 'Resampling', PIL.Image).LANCZOS

from moviepy.editor import ImageClip, AudioFileClip, TextClip, CompositeVideoClip, CompositeAudioClip

def create_shorts_video(image_path: str, audio_paths: list[str], scripts: list[str], output_path: str):
    """
    준비된 배경 이미지, 생성된 음성, 자막 텍스트를 조합하여 
    최대 60초 분량의 유튜브 쇼츠(Shorts, 1080x1920) 영상을 합성합니다.
    """
    print("영상 합성을 위한 클립 로딩 중...")
    
    # 1. 배경 이미지 클립 (기본 60초 분량 설정)
    # 이미지 사이즈를 세로형(1080x1920)에 맞게 꽉 채우기 위해 조정합니다.
    try:
        bg_clip = ImageClip(image_path).set_duration(60)
        # 원본 비율을 유지하면서 높이를 1920으로 맞춘 뒤, 가로 가운데 1080만큼 자름
        bg_clip = bg_clip.resize(height=1920).crop(x_center=bg_clip.w/2, width=1080)
    except Exception as e:
        print(f"이미지 클립 생성 중 오류 발생: {e}")
        return

    # 2. 오디오 트랙 및 텍스트 자막 클립 생성
    # 문장 3개가 60초 안에 고르게 퍼지도록 시작 시간(초)을 수동 지정합니다.
    # 초기 테스트용으로 10초, 30초, 45초 지점에 음성과 자막이 나오도록 합니다.
    start_times = [5, 25, 45] 
    
    text_clips = []
    audio_clips = []
    
    for i, (audio_path, text) in enumerate(zip(audio_paths, scripts)):
        start_time = start_times[i] if i < len(start_times) else 10 * i
        
        # 오디오 클립 로드
        if os.path.exists(audio_path):
            audio = AudioFileClip(audio_path).set_start(start_time)
            audio_clips.append(audio)
            text_duration = audio.duration + 2  # 자막이 음성보다 약간 더 오래 머물게 함
        else:
            print(f"경고: 오디오 파일 누락 - {audio_path}")
            text_duration = 5
            
        # 텍스트(자막) 클립 로드
        # Windows 환경 한글 깨짐 방지를 위해 시스템 기본 맑은 고딕(Malgun-Gothic) 폰트 지정
        try:
            txt_clip = TextClip(
                text, 
                font='Malgun-Gothic', 
                fontsize=45, 
                color='white', 
                bg_color='rgba(0,0,0,0.5)', # 반투명 검은색 배경으로 가독성 확보
                method='caption', 
                size=(900, None) # 가로 900px을 넘으면 자동 줄바꿈
            )
            # 화면 세로 하단(0.7 지점)에 배치, 페이드 인/아웃 효과
            txt_clip = txt_clip.set_position(('center', 0.7), relative=True) \
                               .set_start(start_time) \
                               .set_duration(text_duration) \
                               .crossfadein(1.0).crossfadeout(1.0)
            text_clips.append(txt_clip)
        except Exception as e:
            print(f"텍스트 클립 생성 오류: {e}")

    # 3. 비디오와 오디오 병합
    final_audio = CompositeAudioClip(audio_clips) if audio_clips else None
    final_video = CompositeVideoClip([bg_clip] + text_clips)
    
    if final_audio:
        final_video = final_video.set_audio(final_audio)

    # 4. 파일 렌더링
    print(f"\n최종 영상 렌더링을 시작합니다: {output_path}")
    print("초기 테스트 버전 렌더링이므로 다소 시간이 걸릴 수 있습니다.")
    try:
        final_video.write_videofile(
            output_path, 
            fps=24, 
            codec="libx264", 
            audio_codec="aac",
            preset="ultrafast", # 테스트 버전이므로 렌더링 속도 우선
            logger=None # 터미널 로그 최소화
        )
        print("🚀 영상 렌더링이 완료되었습니다!")
    except Exception as e:
        print(f"렌더링 중 오류 발생: {e}")

if __name__ == "__main__":
    # 테스트 실행 구문
    print("이 스크립트는 main.py 등에서 임포트하여 사용합니다.")
