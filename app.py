
import streamlit as st
import pandas as pd
import requests
from supabase import create_client

# =====================================
# 기본 설정
# =====================================

st.set_page_config(
    page_title="청소년 진로 선택 기준 분석기",
    page_icon="📊",
    layout="centered"
)

st.title("청소년 진로 선택 기준 분석기")
st.caption("중·고등학생이 진로를 정할 때 가장 중요하게 생각하는 요소를 알아봅니다.")

FACTORS = [
    "흥미와 적성",
    "경제적 수입",
    "직업의 안정성",
    "취업 가능성",
    "사회적 인식",
    "주변 사람의 의견",
    "미래 전망",
    "기타"
]

# =====================================
# Supabase 연결
# =====================================

try:
    SUPABASE_URL = st.secrets["supabase"]["url"].rstrip("/")
    SUPABASE_KEY = st.secrets["supabase"]["anon_key"]

    @st.cache_resource
    def connect_supabase():
        return create_client(SUPABASE_URL, SUPABASE_KEY)

    supabase = connect_supabase()

except Exception as e:
    st.error(f"Supabase 연결 실패: {e}")
    st.stop()

# =====================================
# 설문 상태 관리
# =====================================

if "survey_step" not in st.session_state:
    st.session_state.survey_step = 1

if "survey_run" not in st.session_state:
    st.session_state.survey_run = 0

run = st.session_state.survey_run

# 위젯 키
school_widget = f"school_widget_{run}"
factor_widget = f"factor_widget_{run}"
other_widget = f"other_widget_{run}"
path_widget = f"path_widget_{run}"

# 별도로 보관하는 답변 키
school_saved = f"school_saved_{run}"
factor_saved = f"factor_saved_{run}"
other_saved = f"other_saved_{run}"

# 저장 공간 초기화
for key in [school_saved, factor_saved, other_saved]:
    if key not in st.session_state:
        st.session_state[key] = None if key != other_saved else ""

# =====================================
# 페이지 메뉴
# =====================================

page = st.sidebar.radio(
    "페이지",
    [
        "1. 설문 참여",
        "2. 전체 결과",
        "3. 학교급별 비교",
        "4. 최종 분석"
    ]
)

# =====================================
# 데이터 불러오기
# =====================================

def get_data():
    result = supabase.table(
        "career_responses"
    ).select(
        "school_level,factor,other_text,career_path"
    ).execute()

    return pd.DataFrame(
        result.data or [],
        columns=[
            "school_level",
            "factor",
            "other_text",
            "career_path"
        ]
    )

# =====================================
# 설문 참여
# =====================================

if page == "1. 설문 참여":

    step = st.session_state.survey_step

    # ---------------------------------
    # 1페이지
    # ---------------------------------

    if step == 1:

        st.subheader("1페이지. 학교급 선택")

        if school_widget not in st.session_state:
            st.session_state[school_widget] = st.session_state[school_saved]

        st.radio(
            "현재 학교급을 선택해 주세요.",
            ["중학생", "고등학생"],
            index=None,
            key=school_widget
        )

        if st.button(
            "다음 페이지",
            disabled=st.session_state.get(school_widget) is None
        ):

            st.session_state[school_saved] = st.session_state[school_widget]
            st.session_state.survey_step = 2
            st.rerun()

    # ---------------------------------
    # 2페이지
    # ---------------------------------

    elif step == 2:

        st.subheader("2페이지. 진로 선택 기준")

        if factor_widget not in st.session_state:
            st.session_state[factor_widget] = st.session_state[factor_saved]

        if other_widget not in st.session_state:
            st.session_state[other_widget] = st.session_state[other_saved]

        st.radio(
            "진로를 정할 때 가장 중요하게 생각하는 요소 한 가지는?",
            FACTORS,
            index=None,
            key=factor_widget
        )

        factor = st.session_state.get(factor_widget)

        if factor == "기타":
            st.text_input(
                "기타 의견을 입력해 주세요.",
                key=other_widget
            )

        col1, col2 = st.columns(2)

        with col1:
            if st.button("이전 페이지"):
                st.session_state.survey_step = 1
                st.rerun()

        with col2:
            if st.button(
                "다음 페이지",
                disabled=(
                    factor is None
                    or (
                        factor == "기타"
                        and not st.session_state.get(other_widget, "").strip()
                    )
                )
            ):

                st.session_state[factor_saved] = factor
                st.session_state[other_saved] = st.session_state.get(other_widget, "")
                st.session_state.survey_step = 3
                st.rerun()

    # ---------------------------------
    # 3페이지
    # ---------------------------------

    elif step == 3:

        st.subheader("3페이지. 장래 희망을 갖게 된 경로")

        st.write(
            "현재 생각하고 있는 장래 희망을 어떤 경로로 갖게 되었나요?"
        )

        st.caption(
            "예: 부모님의 추천, 학교 수업, 책이나 영상, 직접 경험 등"
        )

        st.text_area(
            "장래 희망을 갖게 된 경로를 작성해 주세요.",
            height=130,
            key=path_widget
        )

        col1, col2 = st.columns(2)

        with col1:
            if st.button("이전 페이지"):
                st.session_state.survey_step = 2
                st.rerun()

        with col2:
            submitted = st.button(
                "설문 제출",
                type="primary",
                disabled=not st.session_state.get(path_widget, "").strip()
            )

        if submitted:

            school_level = st.session_state.get(school_saved)
            factor = st.session_state.get(factor_saved)
            other_text = st.session_state.get(other_saved, "")
            career_path = st.session_state.get(path_widget, "").strip()

            if not school_level or not factor or not career_path:

                st.error(
                    "답변이 누락되었습니다. 이전 페이지에서 답변을 확인해 주세요."
                )

            else:

                payload = {
                    "school_level": school_level,
                    "factor": factor,
                    "other_text": other_text,
                    "career_path": career_path
                }

        try:
            api_key = str(SUPABASE_KEY).strip()
            api_url = str(SUPABASE_URL).strip().rstrip("/")

            if not api_key.isascii():
                st.error("Supabase 키를 확인해 주세요.")
                st.stop()

            headers = {
                "apikey": api_key,
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "Prefer": "return=minimal"
            }

            response = requests.post(
                f"{api_url}/rest/v1/career_responses",
                headers=headers,
                json=payload,
                timeout=20
            )

            response.raise_for_status()

            st.success("응답이 성공적으로 제출되었습니다. 참여해 줘서 고마워요!")
            st.session_state.survey_run += 1
            st.session_state.survey_step = 1
            st.rerun()

        except requests.RequestException as e:
            st.error("응답 저장에 실패했습니다.")
            if e.response is not None:
                st.code(e.response.text)
            else:
                st.write(str(e))
                except requests.RequestException as e:

                    st.error("응답 저장에 실패했습니다.")

                    if e.response is not None:
                        st.code(e.response.text)
                    else:
                        st.write(str(e))


# =====================================
# 전체 결과
# =====================================

elif page == "2. 전체 결과":

    st.subheader("전체 응답 결과")

    try:
        df = get_data()

        if df.empty:
            st.info("아직 등록된 응답이 없습니다.")

        else:
            counts = (
                df["factor"]
                .value_counts()
                .reindex(FACTORS, fill_value=0)
                .reset_index()
            )

            counts.columns = ["선택 요소", "응답 수"]

            st.metric("전체 응답 수", len(df))
            st.bar_chart(counts.set_index("선택 요소"))
            st.dataframe(counts, hide_index=True, use_container_width=True)

    except Exception as e:
        st.error(f"결과를 불러오지 못했습니다: {e}")


# =====================================
# 학교급별 비교
# =====================================

elif page == "3. 학교급별 비교":

    st.subheader("중학생과 고등학생 결과 비교")

    try:
        df = get_data()

        if df.empty:
            st.info("아직 등록된 응답이 없습니다.")

        else:
            counts = (
                df.groupby(["factor", "school_level"])
                .size()
                .unstack(fill_value=0)
                .reindex(FACTORS, fill_value=0)
            )

            st.bar_chart(counts)
            st.dataframe(counts, use_container_width=True)

    except Exception as e:
        st.error(f"비교 결과를 불러오지 못했습니다: {e}")


# =====================================
# 최종 분석
# =====================================

else:

    st.subheader("최종 분석")

    try:
        df = get_data()

        if df.empty:
            st.info("응답이 모이면 최종 분석 결과가 표시됩니다.")

        else:
            counts = df["factor"].value_counts()

            top_factor = counts.idxmax()
            top_count = int(counts.max())

            total = len(df)
            percent = top_count / total * 100

            st.metric("전체 응답 수", total)
            st.metric("가장 많이 선택된 요소", top_factor)

            st.write(
                f"전체 {total}명 중 {top_count}명 "
                f"({percent:.1f}%)이 {top_factor}을(를) 가장 중요하게 선택했습니다."
            )

            st.write(
                "이 결과는 이번 설문에 참여한 학생들의 응답을 바탕으로 한 것이며, "
                "모든 청소년의 생각을 대표하지는 않습니다."
            )

            st.divider()
            st.subheader("진로 선택 기준별 응답")
            st.bar_chart(counts)

            st.divider()
            st.subheader("장래 희망을 갖게 된 경로")

            for i, path in enumerate(df["career_path"].dropna(), start=1):
                if str(path).strip():
                    st.write(f"{i}. {path}")

    except Exception as e:
        st.error(f"최종 분석을 불러오지 못했습니다: {e}")
