from core.tool_registry import TOOLS
from core.memory import (
    set_current_dir,
    set_last_file,
    set_location
)
from config.settings import DEBUG


def execute_plan(plan):
    results = []

    for step in plan:
        action = step.get("action")
        input_data = step.get("input", "")

        tool = TOOLS.get(action)

        if not tool:
            results.append({
                "action": action,
                "status": "error",
                "error": "tool tidak ditemukan"
            })
            continue

        try:
            # =========================
            # FILE CREATE
            # =========================
            if action == "file_create":
                content = step.get("content", "")
                if "|" not in input_data:
                    input_data = f"{input_data}|{content}"

            # =========================
            # FILE UPDATE
            # =========================
            elif action == "file_update":
                content = step.get("content", "")
                mode = step.get("mode", "overwrite")

                if not content:
                    raise Exception("content kosong")

                if "|" in input_data:
                    path = input_data.split("|")[0]
                else:
                    path = input_data

                if mode == "overwrite":
                    input_data = f"{path}|{content}"

                elif mode == "update":
                    old_content = TOOLS["file_read"](path)
                    new_content = old_content + "\n" + content
                    input_data = f"{path}|{new_content}"

            # =========================
            # FILE RENAME (FIX FINAL)
            # =========================
            elif action == "file_rename":
                # jika sudah format lengkap → jangan ubah
                if "|" not in input_data:
                    new_name = step.get("content", "")
                    if not new_name:
                        raise Exception("nama baru kosong")

                    input_data = f"{input_data}|{new_name}"

            # =========================
            # EXECUTE TOOL
            # =========================
            result = tool(input_data)

            # =========================
            # MEMORY UPDATE
            # =========================
            if action == "create_folder":
                set_current_dir(input_data)

            if action in ["file_create", "file_update", "file_rename"]:
                path = input_data.split("|")[0]
                set_last_file(path)

            if action == "weather_today":
                set_location(input_data)

            # =========================
            # ERROR DETECTION (FIX)
            # =========================
            if isinstance(result, str) and (
                "ERROR" in result or
                "tidak ditemukan" in result.lower()
            ):
                results.append({
                    "action": action,
                    "status": "error",
                    "error": result
                })
            else:
                results.append({
                    "action": action,
                    "status": "success",
                    "result": result
                })

        except Exception as e:
            results.append({
                "action": action,
                "status": "error",
                "error": str(e)
            })

    return results