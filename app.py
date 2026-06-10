import streamlit as st
from openai import OpenAI
import json
import urllib.parse

st.set_page_config(page_title="노래 추천 서비스", page_icon="🎵", layout="centered")

st.title("🎵 나만의 노래 추천 서비스")
st.markdown("간단한 설문을 통해 당신에게 딱 맞는 노래를 추천해드립니다!")

with st.sidebar:
    st.header("⚙️ 설정")
    api_key = st.text_input("OpenAI API Key", type="password", placeholder="sk-...")
    st.markdown("---")
    st.markdown("API 키는 [OpenAI 홈페이지](https://platform.openai.com/api-keys)에서 발급받을 수 있습니다.")

st.markdown("---")
st.subheader("📋 설문 조사")

col1, col2 = st.columns(2)

with col1:
    mood = st.selectbox(
        "1. 지금 기분이 어떤가요?",
        ["행복하고 신나요", "잔잔하고 평온해요", "슬프고 우울해요", "힘차고 에너지 넘쳐요", "로맨틱한 기분이에요", "지치고 피곤해요"]
    )
    genre = st.selectbox(
        "2. 선호하는 장르는?",
        ["상관없어요", "팝", "K-POP", "R&B / 소울", "록 / 얼터너티브", "힙합", "재즈 / 블루스", "클래식 / 인디"]
    )
    language = st.selectbox(
        "3. 어떤 언어의 노래를 원하나요?",
        ["상관없어요", "한국어", "영어", "일본어", "기타"]
    )

with col2:
    activity = st.selectbox(
        "4. 지금 무엇을 하고 있나요?",
        ["그냥 쉬고 있어요", "운동 중이에요", "공부 / 작업 중이에요", "드라이브 중이에요", "잠들기 전이에요", "파티 / 모임 중이에요"]
    )
    tempo = st.selectbox(
        "5. 선호하는 곡의 템포는?",
        ["상관없어요", "빠른 곡", "보통 템포", "느린 곡"]
    )
    era = st.selectbox(
        "6. 선호하는 노래 연대는?",
        ["상관없어요", "2020년대", "2010년대", "2000년대", "1990년대", "그 이전"]
    )

extra = st.text_area(
    "7. 추가로 원하는 조건이나 좋아하는 아티스트가 있나요? (선택사항)",
    placeholder="예: BTS 같은 스타일, 발라드 위주, 드라마 OST 등..."
)

st.markdown("---")

def make_youtube_search_url(title, artist):
    query = urllib.parse.quote(f"{title} {artist} official")
    return f"https://www.youtube.com/results?search_query={query}"

if st.button("🎶 노래 추천받기", use_container_width=True, type="primary"):
    if not api_key:
        st.error("❌ 사이드바에 OpenAI API Key를 입력해주세요.")
    else:
        prompt = f"""당신은 음악 전문가입니다. 사용자의 설문 결과를 바탕으로 노래를 5곡 추천해주세요.

설문 결과:
- 현재 기분: {mood}
- 선호 장르: {genre}
- 선호 언어: {language}
- 현재 활동: {activity}
- 선호 템포: {tempo}
- 선호 연대: {era}
- 추가 조건: {extra if extra else '없음'}

반드시 아래 JSON 배열 형식으로만 응답하세요. 다른 텍스트 없이 JSON만 출력하세요.
[
  {{
    "title": "곡 제목",
    "artist": "아티스트명",
    "genre": "장르",
    "reason": "이 사용자에게 추천하는 이유 (2~3문장)"
  }}
]
실제로 존재하는 곡만 추천하고, 다양한 아티스트로 5곡을 추천해주세요."""

        with st.spinner("🎵 당신에게 맞는 노래를 찾고 있어요..."):
            try:
                client = OpenAI(api_key=api_key)
                response = client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": "당신은 음악 전문가입니다. 요청한 JSON 형식으로만 응답합니다."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.8,
                    response_format={"type": "json_object"},
                )

                raw = response.choices[0].message.content
                parsed = json.loads(raw)

                # GPT가 배열을 객체로 감싸서 줄 수도 있으므로 처리
                if isinstance(parsed, list):
                    songs = parsed
                else:
                    songs = next((v for v in parsed.values() if isinstance(v, list)), [])

                st.success("✅ 추천 완료! 곡 제목을 클릭하면 유튜브에서 들을 수 있습니다.")
                st.subheader("🎵 추천 노래 목록")

                for i, song in enumerate(songs, 1):
                    title = song.get("title", "")
                    artist = song.get("artist", "")
                    genre_name = song.get("genre", "")
                    reason = song.get("reason", "")
                    yt_url = make_youtube_search_url(title, artist)

                    with st.container():
                        st.markdown(
                            f"### {i}. [{title} - {artist}]({yt_url})",
                        )
                        col_a, col_b = st.columns([1, 3])
                        with col_a:
                            st.markdown(f"**장르:** {genre_name}")
                        with col_b:
                            st.markdown(f"**추천 이유:** {reason}")
                        st.markdown(
                            f'<a href="{yt_url}" target="_blank">'
                            f'<button style="background:#FF0000;color:white;border:none;padding:6px 16px;border-radius:6px;cursor:pointer;font-size:14px;">'
                            f'▶ 유튜브에서 듣기</button></a>',
                            unsafe_allow_html=True,
                        )
                        st.markdown("---")

            except json.JSONDecodeError:
                st.error("❌ 응답 파싱에 실패했습니다. 다시 시도해주세요.")
            except Exception as e:
                error_msg = str(e)
                if "api_key" in error_msg.lower() or "authentication" in error_msg.lower() or "invalid" in error_msg.lower():
                    st.error("❌ API Key가 올바르지 않습니다. 다시 확인해주세요.")
                else:
                    st.error(f"❌ 오류가 발생했습니다: {error_msg}")
