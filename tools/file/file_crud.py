import os
from core.memory import get_current_dir, get_last_file
from config.settings import DEBUG


def resolve_path(path: str):
    path = path.replace("/", "\\")

    if path.lower() in ["file", "folder", "path", "", "this", "that"]:
        last = get_last_file()
        if last:
            return last

    if not os.path.isabs(path):
        base = get_current_dir()
        if base:
            path = os.path.join(base, path)

    return os.path.normpath(path)


# =========================
# CREATE
# =========================
def file_create(data: str):
    if "|" not in data:
        path = resolve_path(data)
        content = ""
    else:
        path, content = data.split("|", 1)
        path = resolve_path(path)

    folder = os.path.dirname(path)
    if folder and not os.path.exists(folder):
        os.makedirs(folder, exist_ok=True)

    if DEBUG:
        print(f"[DEBUG] create: {path}")

    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

    return f"file dibuat: {path}"


# =========================
# READ
# =========================
def file_read(path: str):
    path = resolve_path(path)

    if not os.path.exists(path):
        return "file tidak ditemukan"

    with open(path, "r", encoding="utf-8") as f:
        return f.read()


# =========================
# UPDATE (overwrite)
# =========================
def file_update(data: str):
    if "|" not in data:
        return "ERROR: format salah"

    path, content = data.split("|", 1)
    path = resolve_path(path)

    if not os.path.exists(path):
        return "file tidak ditemukan"

    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

    return f"file diupdate: {path}"


# =========================
# DELETE
# =========================
def file_delete(path: str):
    path = resolve_path(path)

    if not os.path.exists(path):
        return "file tidak ditemukan"

    os.remove(path)
    return f"file dihapus: {path}"


# =========================
# RENAME 
# =========================
def file_rename(data: str):
    if "|" not in data:
        return "ERROR: format salah (old_path|new_name)"

    old_path, new_name = data.split("|", 1)
    old_path = resolve_path(old_path)

    if not os.path.exists(old_path):
        return "file tidak ditemukan"

    folder = os.path.dirname(old_path)
    new_path = os.path.join(folder, new_name)

    os.rename(old_path, new_path)

    return f"file diubah nama: {new_path}"


# =========================
# 🔥 INSERT LINE (FINAL FIX NO BUG)
# =========================
def file_insert_line(data: str):
    # format: path|line|text
    if data.count("|") < 2:
        return "ERROR: format salah"

    path, line_no, text = data.split("|", 2)
    path = resolve_path(path)

    if not os.path.exists(path):
        return "file tidak ditemukan"

    # 🔥 FIX: baca file dengan kontrol newline
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    # pastikan selalu ada newline di akhir
    if not content.endswith("\n"):
        content += "\n"

    lines = content.splitlines(keepends=True)

    try:
        line_no = int(line_no)
    except:
        return "ERROR: line harus angka"

    if line_no < 1:
        return "ERROR: line tidak valid"

    # 🔥 pastikan jumlah line cukup
    while len(lines) < line_no:
        lines.append("\n")

    # insert tepat
    lines.insert(line_no - 1, text + "\n")

    with open(path, "w", encoding="utf-8") as f:
        f.writelines(lines)

    return "OK insert line"