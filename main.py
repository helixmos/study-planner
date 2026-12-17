import streamlit as st
import planner
import ui

ui.show_title("오늘도 맛있게 공부하기")

if "state" not in st.session_state:
    st.session_state.state = planner.load_state()

if "active_tab" not in st.session_state:
    st.session_state.active_tab = "plan"

state = st.session_state.state

if st.session_state.active_tab == "plan":
    ui.render_calendar_and_progress_page(state)

elif st.session_state.active_tab == "study":
    ui.render_pomodoro_page(state)