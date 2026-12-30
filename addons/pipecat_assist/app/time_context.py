"""Time context for live sessions and fresh web searches."""

from datetime import datetime


def local_time_context() -> str:
    """Include the host's UTC offset even when the time zone name is ambiguous."""
    now = datetime.now().astimezone()
    return f"Local date and time: {now:%A}, {now.isoformat(sep=' ', timespec='minutes')}."
