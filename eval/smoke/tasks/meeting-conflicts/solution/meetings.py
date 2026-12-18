from dataclasses import dataclass


@dataclass
class Meeting:
    title: str
    start: int  # minutes since midnight
    end: int

    def __post_init__(self):
        if self.end <= self.start:
            raise ValueError(f"meeting {self.title!r} must end after it starts")
