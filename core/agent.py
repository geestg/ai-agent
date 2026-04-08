from core.planner import create_plan
from core.executor import execute_plan
from core.memory import set_location


def detect_location(text):
    keywords = ["kabupaten", "jl.", "sumatera", "laguboti"]
    if any(k in text.lower() for k in keywords):
        return text
    return None


def is_done(results):
    if not results:
        return False

    for r in results:
        if r.get("status") == "error":
            return False

    return True


def run_agent(user_input: str):
    loc = detect_location(user_input)
    if loc:
        set_location(loc)

    context = {
        "history": [],
        "last_observation": None,
    }

    results = []  # 🔥 FIX PENTING (biar gak crash)

    max_loop = 5

    for step in range(max_loop):
        print(f"\n===== LOOP {step+1} =====")

        plan = create_plan(user_input, context)

        if isinstance(plan, dict) and plan.get("type") == "chat":
            print(plan["response"])
            return

        print("PLAN:", plan)

        if plan is None:
            print("NO ACTION")
            return

        if not plan:
            print("PLAN KOSONG → LANJUT MIKIR")
            continue

        results = execute_plan(plan)

        print("RESULT:", results)

        context["last_observation"] = results
        context["history"].append({
            "plan": plan,
            "result": results
        })

        if is_done(results):
            print("TASK SELESAI")
            break

    return results