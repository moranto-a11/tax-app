import streamlit as st
import json
import os

# 1. 페이지 설정
st.set_page_config(page_title="세법학 2차 키워드 채점기", page_icon="📝", layout="wide")

# 2. JSON 데이터 로드 함수
@st.cache_data
def load_data():
    file_path = "tax_questions.json"
    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

# 3. 데이터 갱신을 위해 캐시 초기화 함수
def save_data(data):
    with open("tax_questions.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    st.cache_data.clear()

# 4. 메인 타이틀
st.title("📝 세무사 2차 세법학 키워드 암기 & 채점 시스템")
st.write("문장 그대로 현출해야 하는 세법학! 핵심 키워드 포함 여부를 확인하고 취약점을 보완하세요.")
st.divider()

# 5. 탭 구성
tab1, tab2 = st.tabs(["💡 문제 풀기 및 채점", "➕ 나만의 문제 추가"])

# --- [Tab 1] 문제 풀기 및 채점 ---
with tab1:
    questions = load_data()
    
    if not questions:
        st.error("등록된 문제가 없습니다. 'tax_questions.json' 파일을 확인해주세요!")
    else:
        # 문제 선택 드롭다운
        selected_title = st.selectbox("📚 풀이할 특A급 논점을 선택하세요:", list(questions.keys()))
        current_q = questions[selected_title]
        
        # 문제 지문 표시
        st.subheader(f"Q. {selected_title}")
        st.info(current_q["question"])
        
        # 답안 입력창
        user_answer = st.text_area("✍️ 답안을 작성하세요 (실전처럼 법문대로 서술해 보세요):", height=200, placeholder="여기에 답안을 입력하세요...")
        
        # 채점 버튼
        if st.button("💯 채점 및 취약점 분석", type="primary"):
            if not user_answer.strip():
                st.warning("답안을 입력하신 후 채점 버튼을 눌러주세요.")
            else:
                keywords = current_q["keywords"]
                
                # 키워드 매칭 로직 (띄어쓰기 무시하여 정확도 향상)
                matched = [kw for kw in keywords if kw.replace(" ", "") in user_answer.replace(" ", "")]
                missing = [kw for kw in keywords if kw not in matched]
                
                # 점수 계산
                score = int((len(matched) / len(keywords)) * 100)
                
                st.divider()
                st.subheader("📊 채점 결과")
                
                # 점수 지표 표시
                col1, col2, col3 = st.columns(3)
                col1.metric(label="키워드 적중률", value=f"{score} 점")
                col2.metric(label="적중 키워드 수", value=f"{len(matched)} / {len(keywords)} 개")
                col3.metric(label="누락(취약) 키워드 수", value=f"{len(missing)} 개")
                
                # 상세 피드백
                col_hit, col_miss = st.columns(2)
                with col_hit:
                    st.success("✅ **적중한 핵심 키워드**")
                    if matched:
                        for kw in matched:
                            st.write(f"- {kw}")
                    else:
                        st.write("적중한 키워드가 없습니다.")
                        
                with col_miss:
                    st.error("🚨 **누락된 취약 키워드 (다시 암기할 부분)**")
                    if missing:
                        for kw in missing:
                            st.write(f"- **{kw}**")
                    else:
                        st.write("🎉 완벽합니다! 모든 특A급 키워드를 현출하셨습니다.")
                
                # 모범답안 확인
                with st.expander("📖 판례 원문 및 모범답안 확인하기", expanded=True):
                    st.markdown(f"**[모범 서술]**\n\n{current_q['model_answer']}")
                    st.caption("💡 누락된 키워드를 중심으로 문장을 다시 구성해 보세요!")

# --- [Tab 2] 나만의 문제 추가 ---
with tab2:
    st.subheader("➕ 새로운 세법학 문제 등록")
    st.write("공부하면서 외워야 할 새로운 판례나 법령을 바로 추가할 수 있습니다.")
    
    with st.form("add_question_form", clear_on_submit=True):
        new_title = st.text_input("📌 문제 제목 (예: 국세기본법 - 실질과세의 원칙)")
        new_question = st.text_area("❓ 문제 지문")
        new_keywords_str = st.text_input("🔑 필수 키워드 (쉼표 ',' 로 구분해서 입력. 예: 법문대로, 확장해석)")
        new_model_answer = st.text_area("📖 모범답안")
        
        submitted = st.form_submit_button("💾 문제 저장하기")
        
        if submitted:
            if not new_title or not new_question or not new_keywords_str or not new_model_answer:
                st.error("모든 항목을 빠짐없이 입력해주세요!")
            else:
                keywords_list = [kw.strip() for kw in new_keywords_str.split(",") if kw.strip()]
                current_data = load_data()
                current_data[new_title] = {
                    "question": new_question,
                    "keywords": keywords_list,
                    "model_answer": new_model_answer
                }
                save_data(current_data)
                st.success(f"🎉 '{new_title}' 문제가 성공적으로 등록되었습니다!")