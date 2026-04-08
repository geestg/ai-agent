CURRENT_DIR = ""
LAST_FILE = ""
CURRENT_LOCATION = "Laguboti"

def set_current_dir(path: str):
    global CURRENT_DIR
    CURRENT_DIR = path

def get_current_dir():
    return CURRENT_DIR


def set_last_file(path: str):
    global LAST_FILE
    LAST_FILE = path

def get_last_file():
    return LAST_FILE

def set_location(loc: str):
    global CURRENT_LOCATION
    CURRENT_LOCATION = loc

def get_location():
    return CURRENT_LOCATION