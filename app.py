import streamlit as st
import pandas as pd
import plotly.express as px
from supabase import create_client

st.set_page_config(page_title="청소년 진로 선택 기준 분석기", page_icon="📊", layout="centered")

st.title("청소년 진로 선택 기준 분석기")
st.caption("중·고등학생이 진로를 정할 때 가장 중요하게 생각하는 요소를 알아봅니다.")

FACTORS = ["흥미와 적성", "경제적 수입", "직업의 안정성", "취업 가능성", "사회적 인식", "주변 사람의 의견", "미래 전망", "기타"]

@st.cache_resource
def connect_supabase():
    url = st.secrets["supabase"]["url"]
    key = st.secrets["supabase"]["anon_key"]
    return create_client(url, key)

try:
    supabase = connect_supabase()
except Exception:
    st.error("Supabase 연결 설정이 필요합니다. README의 설정 방법을 먼저 따라 해 주세요.")
    st.stop()

page = st.sidebar.radio("페이지", ["1. 설문 참여", "2. 전체 결과", "3. 학교급별 비교", "4. 최종 분석"])

def get_data():
    result = supabase.table("career_responses").select("school_level,factor").execute()
    return pd.DataFrame(result.data or [], columns=["school_level", "factor"])

if page == "1. 설문 참여":
    st.subheader("설문 참여")
    with st.form("career_survey"):
        level = st.radio("현재 학교급을 선택해 주세요.", ["중학생", "고등학생"])
        factor = st.radio("진로를 정할 때 가장 중요하게 생각하는 요소 한 가지는?", FACTORS)
        submitted = st.form_submit_button("설문 제출")
    if submitted:
        try:
            supabase.table("career_responses").insert({
                "school_level": level,
                "factor": factor
            }).execute()
            st.success("응답이 제출되었습니다. 참여해 줘서 고마워요!")
        except Exception:
            st.error("응답을 저장하지 못했습니다. 잠시 후 다시 시도해 주세요.")

elif page == "2. 전체 결과":
    st.subheader("전체 응답 결과")
    df = get_data()
    if df.empty:
        st.info("아직 등록된 응답이 없습니다.")
    else:
        counts = df["factor"].value_counts().reindex(FACTORS, fill_value=0).reset_index()
        counts.columns = ["선택 요소", "응답 수"]
        st.metric("전체 응답 수", len(df))
        st.bar_chart(counts.set_index("선택 요소"))
        st.dataframe(counts, hide_index=True, use_container_width=True)

elif page == "3. 학교급별 비교":
    st.subheader("중학생과 고등학생 결과 비교")
    df = get_data()
    if df.empty:
        st.info("아직 등록된 응답이 없습니다.")
    else:
        counts = (df.groupby(["factor", "school_level"]).size()
                  .unstack(fill_value=0).reindex(FACTORS, fill_value=0))
        st.bar_chart(counts)
        st.dataframe(counts, use_container_width=True)

else:
    st.subheader("최종 분석")
    df = get_data()
    if df.empty:
        st.info("응답이 모이면 가장 많이 선택된 요소와 결과 해석이 표시됩니다.")
    else:
        counts = df["factor"].value_counts()
        top_factor = counts.idxmax()
        top_count = int(counts.max())
        percent = top_count / len(df) * 100
        st.metric("가장 많이 선택된 요소", top_factor)
        st.write(f"전체 {len(df)}명 중 {top_count}명({percent:.1f}%)이 **{top_factor}**을(를) 가장 중요하게 선택했습니다.")
        st.write("이 결과는 이번 설문에 참여한 학생들의 응답을 바탕으로 한 것이며, 모든 청소년의 생각을 대표하지는 않습니다.")
        if len(counts) > 1:
            st.write("다른 요소들도 선택되어 있어 진로 선택에는 여러 기준이 함께 작용할 수 있음을 알 수 있습니다.")
