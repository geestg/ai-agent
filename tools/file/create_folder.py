import os

def create_folder(path: str):
    os.makedirs(path, exist_ok=True)
    return f"folder dibuat: {path}"