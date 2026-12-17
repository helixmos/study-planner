
import streamlit as st
import planner
import time
import calendar
from datetime import date, timedelta


def show_title(title):
    st.set_page_config(
        page_title=title,
        page_icon="🍅",
        layout="wide"
    )

    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Gowun+Dodum&display=swap');

    html, body, [class*="css"] {
        font-family: 'Gowun Dodum', sans-serif;
    }

    .stApp {
        background:
          radial-gradient(circle at 10% 10%, #fff9e9 0, transparent 30%),
          radial-gradient(circle at 90% 20%, #f8e6d3 0, transparent 25%),
          linear-gradient(135deg, #f8efdf, #f4e3cf 55%, #f9f0df);
        color: #594637;
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    .block-container {
        padding-top: 2rem;
        max-width: 1200px;
    }

    .kitchen-title {
        background: #fffaf0;
        border: 2px solid #e8d4b9;
        border-radius: 22px;
        padding: 22px;
        text-align: center;
        box-shadow: 0 5px 15px #9a77501c;
        margin-bottom: 18px;
    }

    .kitchen-title h1 {
        color: #805d43;
        font-size: 32px;
        margin: 0;
    }

    .kitchen-title p {
        color: #a58a70;
        margin: 8px 0 0 0;
    }

    .paper-card {
        background: #fffaf0;
        border: 2px solid #ead8c0;
        border-radius: 20px;
        padding: 20px;
        margin-bottom: 14px;
        box-shadow: 0 4px 12px #9a775015;
    }

    .dish-stage {
        background: #fffaf0;
        border: 2px dashed #d8b995;
        border-radius: 24px;
        text-align: center;
        padding: 28px 15px;
        margin: 12px 0;
    }

    .dish-emoji {
        font-size: 75px;
        line-height: 1.5;
    }

    .tomato-clock {
        width: 245px;
        height: 245px;
        margin: 15px auto;
        border-radius: 50%;
        background: conic-gradient(
            #e94b43 var(--progress),
            #f3d8ce 0
        );
        display: flex;
        align-items: center;
        justify-content: center;
        box-shadow: 0 8px 20px #b75c4a30;
        position: relative;
    }

    .tomato-clock::before {
        content: "";
        width: 205px;
        height: 205px;
        border-radius: 50%;
        background: #fffaf0;
        position: absolute;
    }

    .tomato-time {
        z-index: 1;
        font-size: 39px;
        font-weight: bold;
        color: #d94a42;
    }

    .tomato-caption {
        z-index: 1;
        position: absolute;
        margin-top: 55px;
        color: #a58a70;
        font-size: 13px;
    }

    div.stButton > button {
        border-radius: 13px;
        border: 1px solid #e1c8aa;
        background: #fff6e8;
        color: #795a42;
        font-weight: bold;
        min-height: 42px;
    }

    div.stButton > button:hover {
        background: #f8e4d0;
        border-color: #d6a987;
        color: #795a42;
    }

    div[data-testid="stMetric"] {
        background: #fffaf0;
        border: 1px solid #ead8c0;
        padding: 14px;
        border-radius: 15px;
    }

    .wood-divider {
        height: 5px;
        background: #d9b995;
        border-radius: 10px;
        margin: 15px 0;
    }

    .calendar-heading {
        text-align: center;
        color: #805d43;
        font-size: 22px;
        font-weight: bold;
        padding: 8px;
    }

    .calendar-weekday {
        text-align: center;
        color: #a08062;
        font-weight: bold;
        padding: 5px 0;
    }

    </style>
    """, unsafe_allow_html=True)


def save(state):
    planner.save_state(state)


def show_header():
    st.markdown("""
    <div class="kitchen-title">
      <h1>🍳 오늘도 맛있게 공부하기 🍅</h1>
      <p>공부를 하나씩 완성하면 오늘의 요리도 완성돼요!</p>
    </div>
    """, unsafe_allow_html=True)


def render_navigation():
    col1, col2 = st.columns(2)

    with col1:
        if st.button("📋 공부 계획 짜기", use_container_width=True):
            st.session_state.active_tab = "plan"
            st.rerun()

    with col2:
        if st.button("🍅 공부 하기", use_container_width=True):
            st.session_state.active_tab = "study"
            st.rerun()

    st.markdown(
        '<div class="wood-divider"></div>',
        unsafe_allow_html=True
    )


def render_cooking(state):
    progress = planner.compute_progress(state)["dish"]
    dish_key = state.get("selected_dish", "burger")
    recipe = planner.RECIPES.get(
        dish_key, planner.RECIPES["burger"]
    )

    stage_index = min(4, progress // 20)
    emoji, description = recipe["stages"][stage_index]

    st.markdown(f"""
    <div class="dish-stage">
      <div style="font-size:15px;color:#9d8269;">오늘의 요리</div>
      <div style="font-size:28px;font-weight:bold;color:#805d43;">
        {recipe["name"]}
      </div>
      <div class="dish-emoji">{emoji}</div>
      <div style="font-size:18px;color:#805d43;font-weight:bold;">
        {description}
      </div>
      <div style="color:#a58a70;margin-top:8px;">
        공부 진행도 {progress}%
      </div>
    </div>
    """, unsafe_allow_html=True)

    st.progress(progress / 100)

    if progress >= 100:
        st.success("🎉 오늘의 요리가 완성됐어요! 정말 수고했어요!")
    elif progress >= 80:
        st.info("거의 다 완성됐어요! 마지막 힘을 내봐요.")
    elif progress >= 60:
        st.info("맛있는 요리가 되어가고 있어요!")
    elif progress >= 40:
        st.info("요리가 점점 모습을 갖추고 있어요.")
    elif progress >= 20:
        st.info("첫 번째 재료가 준비됐어요!")
    else:
        st.caption("공부를 시작하면 요리가 만들어지기 시작해요.")


def render_subjects(state):
    st.subheader("📚 내 과목 목록")

    if not state["subjects"]:
        st.info("아직 등록한 과목이 없어요. 과목을 추가해 주세요!")
        return

    for subject in state["subjects"]:
        with st.container(border=True):
            top1, top2 = st.columns([3, 2])

            with top1:
                st.markdown(
                    f"### <span style='color:{subject['color']}'>●</span> "
                    f"{subject['name']}",
                    unsafe_allow_html=True
                )
                st.caption(f"시험 날짜: {subject['exam_date']}")

            with top2:
                st.metric(
                    "진행도",
                    f"{planner.subject_progress(subject)}%"
                )

            checked = st.checkbox(
                "이 과목 공부 완료!",
                value=subject.get("done", False),
                key=f"subject_done_{subject['id']}"
            )

            if checked != subject.get("done", False):
                planner.toggle_subject_done(
                    state, subject["id"], checked
                )
                st.rerun()

            if subject["units"]:
                st.markdown("**단원별 공부 체크**")

                for unit in subject["units"]:
                    unit_cols = st.columns([4, 1])

                    with unit_cols[0]:
                        unit_checked = st.checkbox(
                            f"{unit['title']} ({unit['minutes']}분)",
                            value=unit.get("done", False),
                            key=f"unit_{subject['id']}_{unit['id']}"
                        )

                    with unit_cols[1]:
                        if st.button(
                            "삭제",
                            key=f"del_unit_{subject['id']}_{unit['id']}"
                        ):
                            planner.delete_unit(
                                state, subject["id"], unit["id"]
                            )
                            st.rerun()

                    if unit_checked != unit.get("done", False):
                        planner.toggle_unit_done(
                            state, subject["id"],
                            unit["id"], unit_checked
                        )
                        st.rerun()

            else:
                st.caption("등록된 단원이 없어요.")

            with st.expander("과목 수정 및 단원 관리"):
                with st.form(f"edit_{subject['id']}"):
                    new_name = st.text_input(
                        "과목 이름", value=subject["name"]
                    )
                    new_exam = st.date_input(
                        "시험 날짜",
                        value=planner.to_date(subject["exam_date"]),
                        key=f"exam_{subject['id']}"
                    )
                    new_color = st.selectbox(
                        "과목 색상",
                        planner.PALETTE,
                        index=(
                            planner.PALETTE.index(subject["color"])
                            if subject["color"] in planner.PALETTE
                            else 0
                        ),
                        key=f"color_{subject['id']}"
                    )

                    if st.form_submit_button("과목 정보 저장"):
                        if new_name.strip():
                            planner.update_subject(
                                state, subject["id"],
                                new_name.strip(), new_exam, new_color
                            )
                            st.success("수정했어요!")
                            st.rerun()

                st.markdown("**새 단원 추가**")

                with st.form(f"unit_form_{subject['id']}"):
                    unit_title = st.text_input("단원 이름")
                    amount = st.number_input(
                        "문제 수 또는 페이지 수",
                        min_value=1, value=10
                    )
                    minutes = st.number_input(
                        "예상 공부 시간(분)",
                        min_value=10, value=50, step=5
                    )

                    if st.form_submit_button("단원 추가"):
                        if unit_title.strip():
                            planner.add_unit(
                                state, subject["id"],
                                unit_title.strip(),
                                int(amount), int(minutes)
                            )
                            st.rerun()

                if st.button(
                    "이 과목 삭제",
                    key=f"delete_subject_{subject['id']}"
                ):
                    planner.delete_subject(state, subject["id"])
                    st.rerun()


def render_add_subject(state):
    with st.expander(
        "➕ 새로운 과목 추가",
        expanded=not state["subjects"]
    ):
        with st.form("add_subject_form"):
            name = st.text_input("과목 이름")
            exam_date = st.date_input(
                "시험 날짜",
                value=date.today() + timedelta(days=7),
                min_value=date.today()
            )
            color = st.selectbox(
                "과목 색상",
                planner.PALETTE,
                index=len(state["subjects"]) % len(planner.PALETTE)
            )

            if st.form_submit_button("과목 등록"):
                if name.strip():
                    planner.add_subject(
                        state, name.strip(), exam_date, color
                    )
                    st.success("과목을 추가했어요!")
                    st.rerun()
                else:
                    st.warning("과목 이름을 입력해 주세요.")


def render_calendar(state):
    st.subheader("🗓️ 시험까지 공부 달력")

    today = date.today()
    start_date = today - timedelta(days=today.weekday())

    # 마지막 시험 날짜 찾기
    exam_dates = []

    for subject in state.get("subjects", []):
        exam_date = subject.get("exam_date")

        if exam_date:
            if isinstance(exam_date, str):
                exam_date = date.fromisoformat(exam_date)

            exam_dates.append(exam_date)

    if exam_dates:
        last_exam = max(exam_dates)
    else:
        last_exam = today + timedelta(days=6)

    # 마지막 시험이 있는 주의 일요일까지 표시
    end_date = last_exam + timedelta(
        days=6 - last_exam.weekday()
    )

    # 달력 디자인
    st.markdown("""
    <style>
    .study-calendar {
        display: grid;
        grid-template-columns: repeat(7, minmax(0, 1fr));
        gap: 8px;
        margin-bottom: 18px;
    }

    .study-day {
        background: #fff9f0;
        border: 1px solid #e8d7bf;
        border-radius: 12px;
        padding: 9px 7px;
        min-height: 125px;
        color: #66513d;
        overflow-wrap: anywhere;
    }

    .study-day.today {
        border: 2px solid #c58d57;
        background: #fff1df;
    }

    .study-date {
        font-size: 13px;
        font-weight: 700;
        padding-bottom: 7px;
        margin-bottom: 7px;
        border-bottom: 1px solid #eadbc8;
    }

    .study-event {
        font-size: 12px;
        line-height: 1.5;
        margin-bottom: 7px;
    }

    .study-label {
        font-weight: 700;
        color: #a66c36;
    }

    .exam-label {
        font-weight: 700;
        color: #bd725b;
    }

    .week-title {
        font-size: 15px;
        font-weight: 700;
        color: #806448;
        margin: 18px 0 9px 0;
    }

    @media (max-width: 600px) {
        .study-calendar {
            gap: 4px;
        }
        .study-day {
            padding: 5px 3px;
            min-height: 110px;
        }
        .study-date {
            font-size: 11px;
        }
        .study-event {
            font-size: 10px;
        }
    }
    </style>
    """, unsafe_allow_html=True)

    weekdays = ["월", "화", "수", "목", "금", "토", "일"]

    # 요일 제목
    header = "<div class='study-calendar'>"
    for weekday in weekdays:
        header += (
            f"<div class='study-date' "
            f"style='text-align:center'>{weekday}</div>"
        )
    header += "</div>"

    st.markdown(header, unsafe_allow_html=True)

    # 이번 주부터 마지막 시험 주까지 표시
    current_date = start_date

    while current_date <= end_date:
        week_end = current_date + timedelta(days=6)

        st.markdown(
            f"<div class='week-title'>"
            f"{current_date.strftime('%m월 %d일')} ~ "
            f"{week_end.strftime('%m월 %d일')}"
            f"</div>",
            unsafe_allow_html=True
        )

        calendar_html = "<div class='study-calendar'>"

        for i in range(7):
            day_date = current_date + timedelta(days=i)
            day_schedule = planner.get_day_schedule(state, day_date)

            today_class = " today" if day_date == today else ""

            calendar_html += (
                f"<div class='study-day{today_class}'>"
                f"<div class='study-date'>"
                f"{day_date.day}일"
                f"{' · 오늘' if day_date == today else ''}"
                f"</div>"
            )

            if day_schedule.get("study"):
                calendar_html += (
                    "<div class='study-event'>"
                    "<div class='study-label'>📖 공부</div>"
                )

                for item in day_schedule["study"]:
                    calendar_html += (
                        f"<b>{item['subject']}</b><br>"
                        f"{item['unit']}<br>"
                        f"{item['minutes']}분"
                    )

                calendar_html += "</div>"

            if day_schedule.get("exam"):
                calendar_html += (
                    "<div class='study-event'>"
                    "<div class='exam-label'>📝 시험</div>"
                )

                for exam in day_schedule["exam"]:
                    calendar_html += f"{exam}<br>"

                calendar_html += "</div>"

            if not day_schedule.get("study") and not day_schedule.get("exam"):
                calendar_html += (
                    "<div style='font-size:11px;color:#b5a18b'>"
                    "일정 없음</div>"
                )

            calendar_html += "</div>"

        calendar_html += "</div>"
        st.markdown(calendar_html, unsafe_allow_html=True)

        current_date += timedelta(days=7)


def render_progress(state):
    st.subheader("📊 전체 공부 진행도")

    result = planner.compute_progress(state)

    st.metric("전체 진행도", f"{result['overall']}%")
    st.progress(result["overall"] / 100)

    for item in result["subjects"]:
        st.write(f"**{item['name']}**")
        st.progress(item["progress"] / 100)


def render_plan_page(state):
    show_header()
    render_navigation()

    left, right = st.columns([1, 1.2])

    with left:
        render_add_subject(state)
        render_subjects(state)

    with right:
        # 달력 계획표 만들기 버튼
        if st.button(
            "🗓️ 달력 계획표 만들기",
            use_container_width=True
        ):
            planner.build_reverse_rotation_plan(state)
            st.success("달력 계획표를 만들었어요!")
            st.rerun()

        # 전체 초기화 버튼
        if st.button(
            "🗑️ 전체 초기화",
            use_container_width=True,
            key="show_reset_confirm"
        ):
            st.session_state.confirm_full_reset = True

        if st.session_state.get("confirm_full_reset", False):
            st.warning(
                "정말 전체 데이터를 초기화할까요? "
                "등록한 과목, 단원, 공부 계획, 공부 기록이 모두 삭제됩니다."
            )

            confirm_col1, confirm_col2 = st.columns(2)

            with confirm_col1:
                if st.button(
                    "네, 전체 초기화",
                    use_container_width=True,
                    key="confirm_full_reset_yes"
                ):
                    state.clear()
                    state.update(planner.default_state())
                    planner.save_state(state)

                    st.session_state.confirm_full_reset = False
                    st.rerun()

            with confirm_col2:
                if st.button(
                    "취소",
                    use_container_width=True,
                    key="confirm_full_reset_no"
                ):
                    st.session_state.confirm_full_reset = False
                    st.rerun()

        render_calendar(state)
        render_progress(state)
        render_cooking(state)


def render_timer(seconds, total_seconds, running):
    remaining = max(0, seconds)
    progress = remaining / total_seconds if total_seconds else 0
    angle = progress * 360

    minutes, secs = divmod(remaining, 60)
    label = "집중하는 시간" if running else "타이머"

    st.markdown(f"""
    <div class="tomato-clock" style="--progress:{angle}deg;">
      <div class="tomato-time">{minutes:02d}:{secs:02d}</div>
      <div class="tomato-caption">{label}</div>
    </div>
    """, unsafe_allow_html=True)


def render_study_page(state):
    show_header()
    render_navigation()

    if not state["subjects"]:
        st.info("먼저 공부 계획 페이지에서 과목을 등록해 주세요.")
        return

    left, right = st.columns([1, 1.2])

    with left:
        # 오늘 공부할 과목 크게 표시
        st.markdown("""
        <div style="
            background:#fff1df;
            border:2px solid #d9b995;
            border-radius:18px;
            padding:16px 20px;
            margin-bottom:15px;
            text-align:center;
        ">
            <div style="font-size:25px;font-weight:bold;color:#805d43;">
                📖 오늘 할 공부
            </div>
            <div style="font-size:13px;color:#a58a70;margin-top:5px;">
                오늘의 공부 목표를 확인해 보세요!
            </div>
        </div>
        """, unsafe_allow_html=True)

        today_schedule = planner.get_day_schedule(state, date.today())

        if today_schedule.get("study"):
            for item in today_schedule["study"]:
                st.markdown(f"""
                <div style="
                    background:#fffaf0;
                    border:2px solid #d9b995;
                    border-radius:20px;
                    padding:28px 22px;
                    margin-bottom:18px;
                    box-shadow:0 4px 12px #9a775015;
                    text-align:center;
                ">
                  <div style="font-size:17px;color:#a58a70;">
                    오늘의 공부 과목
                  </div>
                  <div style="
                    font-size:32px;
                    font-weight:bold;
                    color:#805d43;
                    margin:12px 0;
                  ">
                    {item['subject']}
                  </div>
                  <div style="
                    font-size:20px;
                    color:#8d7156;
                    margin-bottom:10px;
                  ">
                    📚 {item['unit']}
                  </div>
                  <div style="
                    font-size:18px;
                    color:#c16e50;
                    font-weight:bold;
                  ">
                    ⏱ 예상 공부 시간: {item['minutes']}분
                  </div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info(
                "오늘의 자동 공부 계획이 없어요. "
                "공부 계획 페이지에서 달력 계획표를 만들어 주세요."
            )

        subjects = state["subjects"]
        subject_names = [s["name"] for s in subjects]

        subject_name = st.selectbox(
            "공부할 과목 선택",
            subject_names,
            key="study_subject"
        )

        subject = next(
            s for s in subjects if s["name"] == subject_name
        )

        units = subject["units"]
        unit_options = ["자유 복습"] + [
            u["title"] for u in units
        ]

        unit_name = st.selectbox(
            "공부할 단원",
            unit_options,
            key="study_unit"
        )

        unit_id = None
        if unit_name != "자유 복습":
            unit_id = next(
                u["id"] for u in units if u["title"] == unit_name
            )

        st.markdown("### 🍳 오늘의 요리")

        dish_options = {
            "햄버거": "burger",
            "라면": "ramen",
            "피자": "pizza",
            "크레페": "crepe"
        }

        selected_dish = st.selectbox(
            "만들고 싶은 요리",
            list(dish_options.keys()),
            index=list(dish_options.values()).index(
                state.get("selected_dish", "burger")
            )
        )

        if state.get("selected_dish") != dish_options[selected_dish]:
            state["selected_dish"] = dish_options[selected_dish]
            save(state)

        render_cooking(state)

    with right:
        st.subheader("🍅 뽀모도로 타이머")

        preset = st.radio(
            "타이머 설정",
            ["25분 집중 / 5분 휴식", "50분 집중 / 10분 휴식"],
            horizontal=True,
            key="timer_preset"
        )

        focus_minutes = 25 if preset.startswith("25") else 50
        total_seconds = focus_minutes * 60

        if "timer_end" not in st.session_state:
            st.session_state.timer_end = None

        if "timer_running" not in st.session_state:
            st.session_state.timer_running = False

        if "timer_remaining" not in st.session_state:
            st.session_state.timer_remaining = total_seconds

        if "timer_preset_value" not in st.session_state:
            st.session_state.timer_preset_value = preset

        if st.session_state.timer_preset_value != preset:
            st.session_state.timer_running = False
            st.session_state.timer_end = None
            st.session_state.timer_remaining = total_seconds
            st.session_state.timer_preset_value = preset

        if not st.session_state.timer_running:
            st.session_state.timer_remaining = min(
                st.session_state.timer_remaining,
                total_seconds
            )

        # 타이머 화면은 이 fragment 안에서 딱 한 번만 표시
        @st.fragment(
            run_every="1s" if st.session_state.timer_running else None
        )
        def timer_display():
            if st.session_state.timer_running:
                remaining = max(
                    0,
                    int(st.session_state.timer_end - time.time())
                )
                st.session_state.timer_remaining = remaining

                if remaining <= 0:
                    st.session_state.timer_running = False
                    st.session_state.timer_end = None
                    st.session_state.timer_finished = True
                    st.rerun()
            else:
                remaining = st.session_state.timer_remaining

            render_timer(
                remaining,
                total_seconds,
                st.session_state.timer_running
            )

        timer_display()

        if st.session_state.get("timer_finished", False):
            st.success("🎉 집중 시간이 끝났어요! 잠시 쉬어 주세요.")
            st.session_state.timer_finished = False

        col1, col2, col3 = st.columns(3)

        with col1:
            if st.button("▶ 시작", use_container_width=True):
                if not st.session_state.timer_running:
                    if st.session_state.timer_remaining <= 0:
                        st.session_state.timer_remaining = total_seconds

                    st.session_state.timer_end = (
                        time.time() + st.session_state.timer_remaining
                    )
                    st.session_state.timer_running = True
                    st.rerun()

        with col2:
            if st.button("Ⅱ 일시정지", use_container_width=True):
                if st.session_state.timer_running:
                    st.session_state.timer_remaining = max(
                        0,
                        int(st.session_state.timer_end - time.time())
                    )
                    st.session_state.timer_running = False
                    st.session_state.timer_end = None
                    st.rerun()

        with col3:
            if st.button("↻ 초기화", use_container_width=True):
                st.session_state.timer_running = False
                st.session_state.timer_end = None
                st.session_state.timer_remaining = total_seconds
                st.rerun()

        st.markdown("---")

        if st.button(
            "✅ 집중 공부 기록 저장",
            use_container_width=True
        ):
            if st.session_state.timer_running:
                st.warning("타이머를 먼저 멈춰 주세요.")
            else:
                planner.record_pomodoro(
                    state, subject["id"], unit_id, focus_minutes
                )
                st.success(
                    f"{focus_minutes}분 공부 기록을 저장했어요!"
                )
                st.rerun()

        st.subheader("📝 최근 공부 기록")

        logs = state.get("pomodoro_logs", [])[:5]

        if logs:
            for log in logs:
                st.write(
                    f"🍅 {log['time']} · {log['subject']} / "
                    f"{log['unit']} · {log['minutes']}분"
                )
        else:
            st.caption("아직 기록이 없어요.")


def render_calendar_and_progress_page(state):
    render_plan_page(state)


def render_pomodoro_page(state):
    render_study_page(state)
