import shutil
import os

def delete_folder(path: str):
    if not os.path.exists(path):
        return "folder tidak ditemukan"

    shutil.rmtree(path)
    return f"folder dihapus: {path}"