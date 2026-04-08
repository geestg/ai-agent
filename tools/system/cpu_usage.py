import psutil
def cpu_usage(_):
    return f"CPU: {psutil.cpu_percent()}%"