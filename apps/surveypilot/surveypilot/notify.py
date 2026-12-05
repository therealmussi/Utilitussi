import subprocess
import sys


def system_notify(title: str, message: str) -> bool:
    if sys.platform != "darwin":
        return False
    script = (
        f'display notification "{message}" with title "{title}"'
    )
    try:
        subprocess.run(
            ["osascript", "-e", script], check=True, capture_output=True
        )
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False
