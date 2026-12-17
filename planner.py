import json
import os
import uuid
from datetime import date, datetime, timedelta

DATA_FILE = "study_calendar_data.json"

PALETTE = [
    "#F28B82", "#F6BD60", "#84A59D", "#9B8AC4",
    "#78A6D0", "#E5989B", "#A8B86E", "#D6A36A"
]

RECIPES = {
    "burger": {
        "name": "햄버거",
        "stages": [
            ("🥬", "재료 준비하기"),
            ("🥩", "패티 굽기"),
            ("🍅", "채소 올리기"),
            ("🍞", "빵 덮기"),
            ("🍔", "햄버거 완성!")
        ]
    },
    "ramen": {
        "name": "라면",
        "stages": [
            ("🍲", "냄비 준비하기"),
            ("💧", "물 끓이기"),
            ("🍜", "면 넣기"),
            ("🥚", "고명 올리기"),
            ("🍜", "라면 완성!")
        ]
    },
    "pizza": {
        "name": "피자",
        "stages": [
            ("🫓", "도우 만들기"),
            ("🍅", "소스 바르기"),
            ("🧀", "치즈 올리기"),
            ("🍄", "토핑 올리기"),
            ("🍕", "피자 완성!")
        ]
    },
    "crepe": {
        "name": "크레페",
        "stages": [
            ("🥣", "반죽 준비하기"),
            ("🥞", "반죽 굽기"),
            ("🍓", "과일 준비하기"),
            ("🍫", "토핑 올리기"),
            ("🥞", "크레페 완성!")
        ]
    }
}


def new_id():
    return str(uuid.uuid4())[:8]


def today():
    return date.today()


def date_string(value):
    if isinstance(value, date):
        return value.isoformat()
    return str(value)


def to_date(value):
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value))


def default_state():
    return {
        "subjects": [],
        "schedule": {},
        "pomodoro_logs": [],
        "selected_dish": "burger",
        "last_plan_note": ""
    }


def save_state(state):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)


def load_state():
    if not os.path.exists(DATA_FILE):
        return default_state()

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            state = json.load(f)

        defaults = default_state()
        for key, value in defaults.items():
            if key not in state:
                state[key] = value

        return state
    except Exception:
        return default_state()


def get_subject(state, subject_id):
    for subject in state["subjects"]:
        if subject["id"] == subject_id:
            return subject
    return None


def add_subject(state, name, exam_date, color=None):
    subject = {
        "id": new_id(),
        "name": name,
        "color": color or PALETTE[len(state["subjects"]) % len(PALETTE)],
        "exam_date": date_string(exam_date),
        "done": False,
        "units": []
    }
    state["subjects"].append(subject)
    save_state(state)
    return subject


def update_subject(state, subject_id, name, exam_date, color):
    subject = get_subject(state, subject_id)
    if subject:
        subject["name"] = name
        subject["exam_date"] = date_string(exam_date)
        subject["color"] = color
        save_state(state)


def delete_subject(state, subject_id):
    state["subjects"] = [
        s for s in state["subjects"] if s["id"] != subject_id
    ]
    save_state(state)


def add_unit(state, subject_id, title, amount, minutes):
    subject = get_subject(state, subject_id)
    if not subject:
        return

    subject["units"].append({
        "id": new_id(),
        "title": title,
        "amount": amount,
        "minutes": max(10, int(minutes)),
        "done": False,
        "pomodoros": 0
    })
    subject["done"] = False
    save_state(state)


def delete_unit(state, subject_id, unit_id):
    subject = get_subject(state, subject_id)
    if subject:
        subject["units"] = [
            u for u in subject["units"] if u["id"] != unit_id
        ]
        subject["done"] = False
        save_state(state)


def toggle_unit_done(state, subject_id, unit_id, value):
    subject = get_subject(state, subject_id)
    if subject:
        for unit in subject["units"]:
            if unit["id"] == unit_id:
                unit["done"] = value
                break

        subject["done"] = (
            bool(subject["units"])
            and all(u["done"] for u in subject["units"])
        )
        save_state(state)


def toggle_subject_done(state, subject_id, value):
    subject = get_subject(state, subject_id)
    if not subject:
        return

    subject["done"] = value

    for unit in subject["units"]:
        unit["done"] = value

    save_state(state)


def subject_progress(subject):
    if subject.get("done"):
        return 100

    units = subject.get("units", [])
    if not units:
        return 0

    completed = sum(1 for unit in units if unit.get("done"))
    return int(completed / len(units) * 100)


def compute_progress(state):
    subjects = state["subjects"]

    if not subjects:
        return {
            "overall": 0,
            "subjects": [],
            "dish": 0
        }

    progress_list = []
    for subject in subjects:
        pct = subject_progress(subject)
        progress_list.append({
            "id": subject["id"],
            "name": subject["name"],
            "progress": pct,
            "color": subject["color"]
        })

    overall = round(
        sum(item["progress"] for item in progress_list)
        / len(progress_list)
    )

    return {
        "overall": overall,
        "subjects": progress_list,
        "dish": overall
    }


def build_reverse_rotation_plan(state, base_date=None):
    base = base_date or today()
    subjects = []

    for subject in state["subjects"]:
        try:
            exam = to_date(subject["exam_date"])
        except Exception:
            continue

        if exam >= base and not subject.get("done", False):
            subjects.append((subject, exam))

    subjects.sort(key=lambda x: (x[1], x[0]["name"]))

    schedule = {}

    for subject, exam in subjects:
        key = date_string(exam)
        schedule.setdefault(key, {"exam": [], "study": []})
        schedule[key]["exam"].append(subject["name"])

    if not subjects:
        state["schedule"] = schedule
        state["last_plan_note"] = "등록된 공부 과목이 없습니다."
        save_state(state)
        return

    # 시험이 가까운 과목을 우선하되 하루에 한 과목만 배정
    end_date = max(exam for _, exam in subjects)
    current = base
    cycle_index = 0

    while current < end_date:
        active = [
            (subject, exam)
            for subject, exam in subjects
            if exam > current and not subject.get("done", False)
        ]

        if not active:
            current += timedelta(days=1)
            continue

        # 내일 시험인 과목이 있으면 우선 배정
        tomorrow = current + timedelta(days=1)
        priority = [
            item for item in active if item[1] == tomorrow
        ]

        if priority:
            chosen = priority[0][0]
        else:
            chosen = active[cycle_index % len(active)][0]
            cycle_index += 1

        pending = [
            unit for unit in chosen["units"]
            if not unit.get("done", False)
        ]

        if pending:
            unit = pending[0]
            title = unit["title"]
            minutes = unit["minutes"]
            unit_id = unit["id"]
        else:
            title = "핵심 내용 복습"
            minutes = 50
            unit_id = None

        key = date_string(current)
        schedule.setdefault(key, {"exam": [], "study": []})
        schedule[key]["study"] = [{
            "subject_id": chosen["id"],
            "subject": chosen["name"],
            "unit_id": unit_id,
            "unit": title,
            "minutes": minutes
        }]

        current += timedelta(days=1)

    state["schedule"] = schedule
    state["last_plan_note"] = "시험 날짜를 기준으로 하루에 한 과목씩 배정했습니다."
    save_state(state)


def get_day_schedule(state, selected_date):
    return state.get("schedule", {}).get(
        date_string(selected_date),
        {"exam": [], "study": []}
    )


def record_pomodoro(state, subject_id, unit_id, minutes):
    subject = get_subject(state, subject_id)
    if not subject:
        return

    unit_name = "자유 복습"

    if unit_id:
        for unit in subject["units"]:
            if unit["id"] == unit_id:
                unit_name = unit["title"]
                unit["pomodoros"] = unit.get("pomodoros", 0) + 1

                if unit["pomodoros"] * minutes >= unit["minutes"]:
                    unit["done"] = True

                break

        subject["done"] = (
            bool(subject["units"])
            and all(u["done"] for u in subject["units"])
        )

    state["pomodoro_logs"].insert(0, {
        "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "subject": subject["name"],
        "unit": unit_name,
        "minutes": int(minutes)
    })

    state["pomodoro_logs"] = state["pomodoro_logs"][:100]
    save_state(state)