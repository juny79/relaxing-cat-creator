import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()

def generate_meditation_script(api_key: str) -> list[str]:
    """
    Upstage Solar API를 활용하여 '자연, 힐링, 고양이' 테마의
    위로가 되는 짧은 명상 문구 3개를 생성합니다.
    """
    url = "https://api.upstage.ai/v1/solar/chat/completions"
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    prompt = (
        "유튜브 쇼츠(60초 미만)에 들어갈 힐링 및 명상 텍스트를 작성해줘. "
        "주제는 '명상, 자연, 힐링, 고양이'야. "
        "바쁜 일상에 지친 사람들을 위로하는 따뜻한 문장으로, "
        "총 3개의 짧은 문장(자막 3컷 분량)으로만 작성해줘. "
        "부가적인 설명 없이 딱 3개의 문장만 반환해줘."
    )
    
    data = {
        "model": "solar-1-mini-chat",
        "messages": [
            {"role": "system", "content": "당신은 사람들의 마음을 편안하게 해주는 따뜻하고 감성적인 작가입니다."},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.7
    }
    
    try:
        response = requests.post(url, headers=headers, json=data)
        response.raise_for_status()
        result = response.json()
        
        # 응답 텍스트에서 줄바꿈을 기준으로 문장 분리
        content = result['choices'][0]['message']['content'].strip()
        sentences = [s.strip() for s in content.split('\n') if s.strip()]
        
        # 만약 분리가 잘 안되었다면 강제로 분리하거나 원본 반환
        if len(sentences) < 2:
            # 온점 기준으로 분리 시도
            sentences = [s.strip() + '.' for s in content.split('.') if s.strip()]
            
        return sentences[:3] # 최대 3문장만 반환

    except Exception as e:
        print(f"Solar API 호출 중 오류 발생: {e}")
        # 오류 발생 시 기본 힐링 문구 반환 (Fallback)
        return [
            "오늘 하루도 정말 고생 많으셨어요.",
            "따뜻한 고양이 곁에서 잠시 쉬어가는 건 어떨까요?",
            "비우는 만큼 새로운 평온이 찾아올 거예요."
        ]

if __name__ == "__main__":
    # 테스트 실행
    # 환경 변수에 UPSTAGE_API_KEY가 설정되어 있어야 합니다.
    test_api_key = os.environ.get("UPSTAGE_API_KEY", "YOUR_API_KEY_HERE")
    if test_api_key != "YOUR_API_KEY_HERE":
        scripts = generate_meditation_script(test_api_key)
        for i, text in enumerate(scripts):
            print(f"자막 {i+1}: {text}")
    else:
        print("UPSTAGE_API_KEY 환경 변수가 설정되지 않아 기본 문구를 출력합니다.")
        print(generate_meditation_script(test_api_key))
