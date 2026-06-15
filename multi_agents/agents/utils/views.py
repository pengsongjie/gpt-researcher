from colorama import Fore, Style
from enum import Enum


class AgentColor(Enum):
    RESEARCHER = Fore.LIGHTBLUE_EX
    EDITOR = Fore.YELLOW
    WRITER = Fore.LIGHTGREEN_EX
    PUBLISHER = Fore.MAGENTA
    REVIEWER = Fore.CYAN
    REVISOR = Fore.LIGHTWHITE_EX
    MASTER = Fore.LIGHTYELLOW_EX


def print_agent_output(output:str, agent: str="RESEARCHER"):
    print(f"{AgentColor[agent].value}{agent}: {output}{Style.RESET_ALL}")


async def log_agent_output(
    message: str,
    *,
    agent: str = "RESEARCHER",
    log_type: str = "logs",
    step: str = "",
    websocket=None,
    stream_output=None,
):
    """Log agent output via websocket stream or console fallback.

    Replaces the repeated ``if self.websocket and self.stream_output …``
    pattern used across multi-agent classes.
    """
    if websocket and stream_output:
        await stream_output(log_type, step, message, websocket)
    else:
        print_agent_output(message, agent=agent)