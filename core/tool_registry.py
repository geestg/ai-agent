from tools.system.cpu_usage import cpu_usage
from tools.system.time_today import time_today
from tools.web.fetch_webpage import fetch_webpage
from tools.web.internet_search import internet_search
from tools.weather.weather_today import weather_today
from tools.file.file_crud import (
    file_create,
    file_read,
    file_update,
    file_delete,
    file_rename
)
from tools.file.create_folder import create_folder
from tools.file.delete_folder import delete_folder
from tools.file.file_crud import file_insert_line


TOOLS = {
    "cpu_usage": cpu_usage,
    "time_today": time_today,
    "fetch_webpage": fetch_webpage,
    "internet_search": internet_search,
    "weather_today": weather_today,
    "file_create": file_create,
    "file_read": file_read,
    "file_update": file_update,
    "file_delete": file_delete,
    "file_rename": file_rename,
    "file_insert_line": file_insert_line,
    "create_folder": create_folder,
    "delete_folder": delete_folder,
}