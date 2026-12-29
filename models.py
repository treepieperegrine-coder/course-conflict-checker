from __future__ import annotations
from typing import List

DAYS = ["", "週一", "週二", "週三", "週四", "週五"]
CLOCKS = [
    ("", ""),
    ("08:10", "09:00"), ("09:10", "10:00"), ("10:10", "11:00"), ("11:10", "12:00"),
    ("13:30", "14:20"), ("14:30", "15:20"), ("15:30", "16:20"), ("16:30", "17:20"),
    ("17:30", "18:20"), ("18:30", "19:20"),
]


class Course:
    def __init__(
        self,
        code: str,
        name: str,
        campus: str,
        category: str,
        credits: int,
        day: int,
        periods: List[int],
        enrolled: int = 0,
        capacity: int = 30,
    ) -> None:
        self.code = code
        self.name = name
        self.campus = campus
        self.category = category
        self.credits = credits
        self.day = day
        self.periods = list(periods)
        self.start_period = self.periods[0]
        self.end_period = self.periods[-1]
        self.enrolled_count = enrolled
        self.capacity = capacity
        self.waitlist = None  # 可於 main.py 掛載 WaitlistQueue(code)

    def time_label(self) -> str:
        p = ",".join(str(x) for x in self.periods)
        return f"{DAYS[self.day]} 第{p}節 ({CLOCKS[self.start_period][0]}-{CLOCKS[self.end_period][1]})"

    def overlaps_with(self, other: Course) -> bool:
        if self.day != other.day:
            return False
        for p1 in self.periods:
            for p2 in other.periods:
                if p1 == p2:
                    return True
        return False

    def commute_conflict_with(self, other: Course) -> bool:
        """跨校區緊鄰節次通勤衝堂檢測"""
        if self.day != other.day or self.campus == other.campus:
            return False
        return (self.end_period + 1 == other.start_period) or (other.end_period + 1 == self.start_period)

    def is_full(self) -> bool:
        return self.enrolled_count >= self.capacity

    def __repr__(self) -> str:
        return f"Course({self.code}, {self.name}, {self.campus}, {self.time_label()})"
