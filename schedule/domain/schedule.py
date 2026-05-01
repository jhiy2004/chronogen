from .fragment import FreeTimeBlock
from .task_tracker import TaskTracker
from typing import Iterable
from planning.models import Task, FreeTime, Planning

class GeneratedSchedule:
    freetimes_blocks: list[FreeTimeBlock]
    task_trackers: list[TaskTracker]

    def __init__(self, tasks: Iterable[Task], freetimes: Iterable[FreeTime], planning: Planning):
        self.freetimes_blocks = [FreeTimeBlock(f) for f in freetimes]
        self.task_trackers = [TaskTracker(planning, t) for t in tasks]

    def fitness(self) -> int:
        waste = 0
        for f in self.freetimes_blocks:
            remaining = f.get_remaining()
            waste += remaining

        return -waste

    def to_dict(self):
        return {
            'freetimes': [f.to_dict() for f in self.freetimes_blocks]
        }
