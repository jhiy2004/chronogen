import datetime
from planning.models import Task, Planning

class TaskTracker:
    task_model: Task
    remaining_duration: datetime.timedelta
    days: dict[datetime.date, int]

    def __init__(self, planning: Planning, task: Task):
        self.task_model = task
        self.remaining_duration = datetime.timedelta(minutes=task.duration)
        self.days = {}

        curr = planning.start
        end = planning.end
        delta = datetime.timedelta(days=1)

        while curr <= end:
            self.days[curr] = task.max_day_duration
            curr += delta

    def decrement_remaining_duration(self, delta: datetime.timedelta):
        self.remaining_duration -= delta

    def decrement_day_duration(self, day: datetime.date, dur: int):
        self.days[day] -= dur

    def get_remainig_day_duration(self, day: datetime.date) -> int:
        return self.days[day]

    def get_remaining_duration(self) -> int:
        return self.remaining_duration // datetime.timedelta(minutes=1)
