# 📖 영어 일기 피드백 앱

AI가 영어 일기의 문법 오류와 어색한 표현을 분석하고 교정해주는 Streamlit 앱입니다.

## 기능
- 🔴 문법 오류 교정
- 🟢 어색한 표현 개선
- 🔵 어휘 향상 제안
- ⭐ 잘한 점 칭찬
- ✅ 전체 교정본 제공 및 다운로드

## 배포 방법 (Streamlit Cloud)

1. 이 저장소를 GitHub에 업로드
2. [streamlit.io/cloud](https://streamlit.io/cloud) 접속 후 로그인
3. **New app** → 저장소 선택 → `diary_feedback_app.py` 선택
4. **Advanced settings > Secrets**에 아래 내용 입력:

```toml
GEMINI_API_KEY = "여기에_Gemini_API_키_입력"
```

5. **Deploy** 클릭!

## Gemini API 키 발급
[aistudio.google.com](https://aistudio.google.com) → Get API Key → Create API Key
