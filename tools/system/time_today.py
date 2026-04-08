from datetime import datetime
def time_today(_):
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")