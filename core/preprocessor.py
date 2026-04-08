import re

def enrich_input(user_input: str):
    # deteksi file + isi
    match = re.search(r'file\s+(\S+).*isi\s+(.*)', user_input, re.IGNORECASE)

    if match:
        filename = match.group(1)
        content = match.group(2)

        return f"Buat file {filename} dengan content: {content}"

    return user_input