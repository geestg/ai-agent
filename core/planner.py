import json
import re
from core.llm import call_llm
from config.settings import DEBUG

VALID_ACTIONS = [
    "cpu_usage",
    "time_today",
    "fetch_webpage",
    "internet_search",
    "weather_today",
    "file_create",
    "file_read",
    "file_update",
    "file_delete",
    "file_insert_line",
    "create_folder",
    "delete_folder",
    "file_rename"
]

# =========================
# CONTENT EXTRACTION (FIX QUOTES)
# =========================

def extract_content_from_user(user_input: str):
    # 1. ambil teks dalam tanda kutip
    quote_match = re.search(r'"(.*?)"', user_input)
    if quote_match:
        return quote_match.group(1)

    # 2. pola lama
    patterns = [
        r"(menjadi|jadi|isi jadi)\s+(.+)",
        r"(ubah menjadi)\s+(.+)",
        r"(ganti menjadi)\s+(.+)",
        r"(isi file.*dengan teks)\s+(.+)",
        r"(dengan isi)\s+(.+)",
        r"(isi)\s+(.+)"
    ]

    for p in patterns:
        match = re.search(p, user_input, re.IGNORECASE)
        if match:
            return match.group(len(match.groups())).strip()

    # 🔥 3. FALLBACK CERDAS (INI YANG LO BUTUH)
    match = re.search(r"(tambah.*?)(?:pada|di)\s*(?:baris|line)", user_input, re.IGNORECASE)
    if match:
        text = match.group(1)

        # buang kata depan
        text = re.sub(r"(tambah(kan)?|pesan|teks|baru)", "", text, flags=re.IGNORECASE)

        return text.strip()

    return None


# =========================
# LINE PARSER
# =========================

def extract_line_number(user_input: str):
    match = re.search(r"(?:line|baris)\s*(?:ke)?\s*(\d+)", user_input, re.IGNORECASE)
    if match:
        return match.group(1)
    return None


# =========================
# RENAME PARSER
# =========================

def extract_new_filename(user_input: str):
    match = re.search(r"menjadi\s+(\S+)", user_input, re.IGNORECASE)
    if match:
        return match.group(1)
    return None


# =========================
# INTENT DETECTION
# =========================

def detect_intent(user_input: str):
    text = user_input.lower()

    if "edit" in text:
        return "overwrite"
    if "update" in text:
        return "update"

    return "overwrite"


# =========================
# SHORTCUT LOGIC
# =========================

def shortcut_plan(user_input: str):
    text = user_input.lower()

    if ("baris" in text or "line" in text) and ("tambah" in text or "tambahkan" in text):
        line = extract_line_number(user_input)
        content = extract_content_from_user(user_input)

        match = re.search(r"(\S+\.\w+)", user_input)
        path = match.group(1) if match else "testing.txt"

        if not line:
            line = "1"

        if not content:
            content = " "

        return [{
            "action": "file_insert_line",
            "input": f"{path}|{line}|{content}"
        }]

    return None


# =========================
# INJECT FIX (FINAL)
# =========================

def inject_missing_content(step, user_input):
    action = step.get("action")

    # FILE UPDATE
    if action == "file_update":
        content = extract_content_from_user(user_input)
        if content:
            step["content"] = content
        step["mode"] = detect_intent(user_input)

    # FILE CREATE
    elif action == "file_create":
        content = extract_content_from_user(user_input)
        if content:
            step["content"] = content

    # FILE RENAME
    elif action == "file_rename":
        new_name = extract_new_filename(user_input)
        if new_name:
            step["content"] = new_name

    # 🔥 FILE INSERT LINE (FIX FINAL)
    elif action == "file_insert_line":
        line = extract_line_number(user_input)
        content = extract_content_from_user(user_input)

        # 🔥 ambil path dari user
        match = re.search(r"(\S+\.\w+)", user_input)
        if match:
            path = match.group(1)
        else:
            path = "testing.txt"

        # 🔥 FIX: jangan biarin kosong
        if line:
            if not content:
                content = " "

            step["input"] = f"{path}|{line}|{content}"

    return step


# =========================
# CLEAN OUTPUT
# =========================

def clean_llm_output(text):
    match = re.search(r"(\[.*\]|\{.*\})", text, re.DOTALL)
    return match.group(0) if match else None


def is_valid_step(step):
    action = step.get("action")
    input_data = step.get("input")

    if not action or action not in VALID_ACTIONS:
        return False

    if input_data is None:
        return False

    return True


# =========================
# CONTEXT BUILDER
# =========================

def build_context(context):
    history_text = ""

    for h in context.get("history", []):
        history_text += f"\nPlan: {h['plan']}\nResult: {h['result']}\n"

    observation = context.get("last_observation")

    return history_text, observation


# =========================
# MAIN
# =========================

def create_plan(user_input: str, context: dict):

    # STEP 1: shortcut dulu
    shortcut = shortcut_plan(user_input)
    if shortcut:
        return [inject_missing_content(step, user_input) for step in shortcut]

    history_text, observation = build_context(context)

    prompt = f"""
User: {user_input}

History:
{history_text}

Last Observation:
{observation}

INSTRUKSI:
- Jika task belum selesai → lanjutkan
- Jika error → perbaiki
- Jika sudah selesai → output []
- JANGAN berhenti setelah file_read jika masih perlu action

Jika hanya chat → balas biasa (bukan JSON)
"""

    raw = call_llm(prompt)

    if DEBUG:
        print("RAW:", raw)

    raw_clean = raw.strip()

    # CHAT MODE
    if not (raw_clean.startswith("[") or raw_clean.startswith("{")):
        return {
            "type": "chat",
            "response": raw
        }

    cleaned = clean_llm_output(raw)

    if not cleaned:
        return []

    try:
        plan = json.loads(cleaned)

        if isinstance(plan, dict):
            plan = [plan]

        filtered = []

        for step in plan:
            step = inject_missing_content(step, user_input)

            if is_valid_step(step):
                filtered.append(step)

        return filtered

    except Exception as e:
        if DEBUG:
            print("ERROR PARSE:", e)
        return []