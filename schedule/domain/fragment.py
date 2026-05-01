import datetime
from planning.models import Task, FreeTime
import random
from .task_tracker import TaskTracker

class Fragment:
    task_model: Task
    start: datetime.datetime
    end: datetime.datetime

    def __init__(self, task: Task, start: datetime.datetime, end: datetime.datetime):
        self.task_model = task
        self.start = start
        self.end = end

    def to_dict(self):
        return {
            'id': self.task_model.pk,
            'start': self.start.isoformat(),
            'end': self.end.isoformat(),
        }

class FreeTimeBlock:
    freetime_model: FreeTime
    fragments: list[Fragment]
    current_start: datetime.datetime

    def __init__(self, freetime: FreeTime):
        self.freetime_model = freetime
        self.current_start = freetime.start
        self.fragments = []

    def to_dict(self):
        return {
            'id': self.freetime_model.pk,
            'fragments': [f.to_dict() for f in self.fragments]
        }

    def get_remaining(self) -> int:
        remaining_freetime = (self.freetime_model.end - self.current_start) // datetime.timedelta(minutes=1)
        return remaining_freetime

    def append_fragment(self, task: TaskTracker) -> Fragment | None:
        remaining_freetime = self.get_remaining()
        print(f"Remaining Free time: {remaining_freetime}")

        remaining_task_duration = task.get_remaining_duration()
        print(f"Remaining Task Duration: {remaining_task_duration}")

        day = self.freetime_model.start.date()
        remaining_day_duration = task.get_remainig_day_duration(day)
        print(f"Remaining day duration for task: {remaining_day_duration}")

        min_dur = task.task_model.min_alloc_duration
        max_dur = min(remaining_freetime, remaining_day_duration)
        max_dur = min(max_dur, remaining_task_duration)

        if max_dur < min_dur:
            return None

        chosen_dur = random.randint(min_dur, max_dur)
        print(f"Chosen duration: {chosen_dur}")

        start = self.current_start
        end = self.current_start + datetime.timedelta(minutes=chosen_dur)

        task.decrement_day_duration(day, chosen_dur)
        task.decrement_remaining_duration(datetime.timedelta(minutes=chosen_dur))
        fragment = Fragment(task.task_model, start, end)
        self.current_start = end

        self.fragments.append(fragment)

        return fragment
