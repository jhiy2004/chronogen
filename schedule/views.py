import datetime

from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from .models import Schedule, ScheduleTask
from planning.models import FreeTime, Planning, Task
from .services.genetic import empty_schedule_generator_closure, genectic_algorithm_schedule

@require_http_methods(['GET', 'POST'])
@login_required
def create_schedule(request, planning_id):
    try:
        planning = Planning.objects.get(pk=planning_id)
        tasks = Task.objects.filter(planning_id=planning_id)
        freetimes = FreeTime.objects.filter(planning_id=planning_id)

        total_task_duration = 0
        for t in tasks:
            total_task_duration += t.duration

        total_freetimes_duration = 0
        for f in freetimes:
            total_freetimes_duration += (f.end - f.start) / datetime.timedelta(minutes=1)

        if total_freetimes_duration < total_task_duration:
            return HttpResponse(f"Impossible to build a schedule, tasks duration exceed freetimes duration: {total_freetimes_duration} < {total_task_duration}")

        empty_schedule_generator = empty_schedule_generator_closure(tasks, freetimes, planning)


        gen = genectic_algorithm_schedule(5, 0.10, 100, empty_schedule_generator)

        if gen is None:
            return HttpResponse("Fuck")

        waste = 0
        context = {}
        context['planning_id'] = planning_id
        context['days'] = {}
        for f in gen.freetimes_blocks:
            str_day = f.current_start.strftime("%Y-%m-%d")
            if str_day not in context['days'].keys():
                context['days'][str_day] = {
                    'name': str_day,
                    'fragments': [],
                    'remaining': 0,
                }

            remaining = f.get_remaining()
            waste += remaining

            day = context['days'][str_day]
            day['remaining'] += remaining
            for frag in f.fragments:
                start = frag.start.strftime("%H:%M:%S")
                end = frag.end.strftime("%H:%M:%S")
                dur = (frag.end - frag.start) // datetime.timedelta(minutes=1)

                day['fragments'].append({
                    'name': frag.task_model.name,
                    'start': start,
                    'end': end,
                    'duration': dur,
                })

        context['waste'] = waste
        context['remaining'] = []
        for t in gen.task_trackers:
            context['remaining'].append({
                'name': t.task_model.name,
                'remaining': t.get_remaining_duration()
            })

        request.session["schedule_preview"] = gen.to_dict()

        return render(request, 'schedule/preview_schedule.html', context)
    except Planning.DoesNotExist:
        return HttpResponse("Fail")


@login_required
@require_POST
def save_schedule(request, planning_id):
    data = request.session.get("schedule_preview")

    if not data:
        return HttpResponse("Preview expired")

    # reconstruir e salvar
    planning = Planning.objects.get(pk=planning_id)

    schedule = Schedule(planning=planning)
    schedule.save()

    for block in data['freetimes']:
        try:
            freetime = FreeTime.objects.get(pk=block['id'])

            for frag in block['fragments']:
                task = Task.objects.get(pk=frag['id'])
                start = datetime.datetime.fromisoformat(frag['start'])
                end = datetime.datetime.fromisoformat(frag['end'])

                schedule_task = ScheduleTask(schedule=schedule, task=task, start=start, end=end)

                if not schedule_task.is_valid_start_end():
                    return HttpResponse("Schedule task doesn't have a valid start and end datetime")

                if not schedule_task.fits_in(freetime):
                    return HttpResponse("Doesn't fit inside freetime")

                schedule_task.save()
        except FreeTime.DoesNotExist:
            HttpResponse("Freetime doesn't exist")
        except Task.DoesNotExist:
            HttpResponse("Task doesn't exist")


    return HttpResponseRedirect(reverse('planning:detail_planning', kwargs={'id': planning_id}))

@require_GET
@login_required
def detail_schedule(request, planning_id, schedule_id):
    return HttpResponse("Hit")
