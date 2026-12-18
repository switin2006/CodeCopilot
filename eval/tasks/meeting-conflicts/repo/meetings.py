from dataclasses import dataclass


@dataclass
class Meeting:
    title: str
    start: int  # minutes since midnight
    end: int
