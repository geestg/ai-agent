from core.agent import run_agent

def start_cli():
    while True:
        user = input(">> ")

        if user in ["exit", "quit"]:
            break

        run_agent(user)