from django.forms.widgets import NumberInput, TextInput
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_POST, require_http_methods
from planning.models import FreeTime, Planning, Task, TaskDependency
from django.contrib.auth.decorators import login_required

from django import forms

class CreatePlanningForm(forms.Form):
    start = forms.DateField(label='Start date', widget=forms.SelectDateWidget)
    end = forms.DateField(label='End date', widget=forms.SelectDateWidget)

class TaskForm(forms.Form):
    name = forms.CharField(label='Name', max_length=100, widget=TextInput(attrs={'class': 'text-input'}))
    duration = forms.IntegerField(label='Duration (minutes)', widget=NumberInput(attrs={'class': 'number-input'}))
    min_alloc_duration = forms.IntegerField(label='Min allocation duration (minutes)', widget=NumberInput(attrs={'class': 'number-input'}))
    max_day_duration = forms.IntegerField(label='Max day duration (minutes)', widget=NumberInput(attrs={'class': 'number-input'}))
    depends_on = forms.MultipleChoiceField(label='Depends on', widget=forms.CheckboxSelectMultiple(attrs={'class': 'multi-choice-field'}), required=False)

    def __init__(self, *args, **kwargs):
        name = kwargs.pop('name', '')
        duration = kwargs.pop('duration', None)
        min_alloc_duration = kwargs.pop('min_alloc_duration', None)
        max_day_duration = kwargs.pop('max_day_duration', None)
        choices = kwargs.pop('choices', [])
        depends_on = kwargs.pop('depends_on', [])

        super().__init__(*args, **kwargs)

        self.fields['name'].initial = name
        self.fields['duration'].initial = duration
        self.fields['min_alloc_duration'].initial = min_alloc_duration
        self.fields['max_day_duration'].initial = max_day_duration
        self.fields['depends_on'].choices = choices
        self.fields['depends_on'].initial = depends_on


class FreetimeForm(forms.Form):
    start = forms.SplitDateTimeField(label='Start date', widget=forms.SplitDateTimeWidget(
        date_attrs={"type": "date"},
        time_attrs={"type": "time"},
    ))

    end = forms.SplitDateTimeField(label='End date', widget=forms.SplitDateTimeWidget(
        date_attrs={"type": "date"},
        time_attrs={"type": "time"},
    ))

@require_GET
@login_required
def list_plannings(request):
    user = request.user

    plannings = Planning.objects.filter(user=user)
    planning_list = []
    for p in plannings:
        planning_list.append({
            'id': p.pk,
            'start': p.start,
            'end': p.end,
        })

    context = {
        'planning_list': planning_list
    }

    return render(request, "planning/list_plannings.html", context)

# Create your views here.
@require_http_methods(['GET', 'POST'])
@login_required
def create_planning(request):
    if request.method == 'GET':
        context = {}
        context['form'] = CreatePlanningForm()
        return render(request, "planning/create_planning.html", context)

    if request.method == 'POST':
        user = request.user
        form = CreatePlanningForm(request.POST)

        if form.is_valid():
            start = form.cleaned_data["start"]
            end = form.cleaned_data["end"]

            planning = Planning(
                user=user,
                start=start,
                end=end
            )

            if not planning.is_valid_start_end():
                return HttpResponse("Invalid start and end date")

            planning.save()

            return HttpResponseRedirect(reverse('planning:create_planning'))
        return HttpResponse("Invalid form data")


@require_GET
@login_required
def detail_planning(request, id):
    user = request.user

    context = {}
    try:
        planning = Planning.objects.get(user=user, pk=id)
        tasks = Task.objects.filter(planning=planning)
        freetimes = FreeTime.objects.filter(planning=planning)

        context['planning'] = {
            'id': planning.pk,
            'start': planning.start,
            'end': planning.end,
            'tasks': tasks,
            'freetimes': freetimes,
        }
    except Planning.DoesNotExist:
        return HttpResponse("Planning doesn't exists")

    return render(request, "planning/detail_planning.html", context)

@require_http_methods(['POST', 'GET'])
@login_required
def create_task(request, planning_id):
    if request.method == 'GET':
        choices = [(t.pk, t.name) for t in Task.objects.filter(planning_id=planning_id)]

        context = {}

        context['title'] = 'Create Task'
        context['button'] = 'Create'
        context['method'] = 'post'
        context['form'] = TaskForm(choices=choices)
        return render(request, "planning/create_task.html", context)

    choices = [(t.pk, t.name) for t in Task.objects.filter(planning_id=planning_id)]
    form = TaskForm(request.POST, choices=choices)

    print(form.data)
    if form.is_valid():
        name = form.cleaned_data["name"]
        duration = form.cleaned_data["duration"]
        min_alloc_duration = form.cleaned_data["min_alloc_duration"]
        max_day_duration = form.cleaned_data["max_day_duration"]
        depends_on = form.cleaned_data["depends_on"]

        try:
            planning = Planning.objects.get(pk=planning_id)

            tasks = Task.objects.filter(pk__in=[i for i in depends_on if i != "empty"])

            task = Task(
                planning=planning,
                name=name,
                duration=duration,
                min_alloc_duration=min_alloc_duration,
                max_day_duration=max_day_duration,
            )

            if not task.is_valid_durations():
                return HttpResponse("Invalid durations")

            task.save()
            task.depends_on.set(tasks)

        except Planning.DoesNotExist:
            return HttpResponse("Planning doesn't exist")
        except Task.DoesNotExist:
            print(depends_on)
            return HttpResponse("Task doesn't exist")


        return HttpResponseRedirect(reverse('planning:detail_planning', kwargs={'id': planning_id}))

    return HttpResponse("Form isn't valid")

@require_http_methods(['POST', 'GET'])
@login_required
def create_freetime(request, planning_id):
    if request.method == 'GET':
        context = {}

        context['title'] = 'New Free time'
        context['button'] = 'Create'
        context['form'] = FreetimeForm()
        return render(request, "planning/create_freetime.html", context)

    form = FreetimeForm(request.POST)

    if form.is_valid():
        print(form.cleaned_data)
        start = form.cleaned_data["start"]
        end = form.cleaned_data["end"]

        try:
            planning = Planning.objects.get(pk=planning_id)

            free = FreeTime(
                planning=planning,
                start=start,
                end=end,
            )

            if not free.is_valid_start_end():
                return HttpResponse("Invalid start and end datetime")

            if not planning.contains_interval(free.start, free.end):
                return HttpResponse("planning doesn't contains this interval")

            frees = FreeTime.objects.all()
            for f in frees:
                if f.overlap(free):
                    return HttpResponse("freetime overlaps with another one")


            free.save()

        except Planning.DoesNotExist:
            return HttpResponse("Planning doesn't exist")

        return HttpResponseRedirect(reverse('planning:detail_planning', kwargs={'id': planning_id}))

    return HttpResponse("Form isn't valid")

@require_http_methods(['GET', 'POST'])
@login_required
def edit_task(request, planning_id, id):
    if request.method == 'GET':
        try:
            task = Task.objects.get(pk=id)

            choices = [(t.pk, t.name) for t in Task.objects.filter(planning_id=planning_id).exclude(pk=task.pk)]
            depends_on = [td.depends_on.pk for td in TaskDependency.objects.filter(task=task)]

            context = {}

            context['title'] = 'Edit Task'
            context['button'] = 'Edit'
            context['method'] = 'post'
            context['form'] = TaskForm(
                name=task.name,
                duration=task.duration,
                min_alloc_duration=task.min_alloc_duration,
                max_day_duration=task.max_day_duration,
                choices=choices,
                depends_on=depends_on,
            )

            return render(request, 'planning/create_task.html', context)
        except Task.DoesNotExist:
            return HttpResponse(f'Failed to find task with id: {id}')

    choices = [(t.pk, t.name) for t in Task.objects.filter(planning_id=planning_id)]
    form = TaskForm(request.POST, choices=choices)
    if form.is_valid():
        name = form.cleaned_data["name"]
        duration = form.cleaned_data["duration"]
        min_alloc_duration = form.cleaned_data["min_alloc_duration"]
        max_day_duration = form.cleaned_data["max_day_duration"]
        depends_on = form.cleaned_data["depends_on"]

        try:
            tasks = Task.objects.filter(pk__in=[i for i in depends_on if i != "empty"])

            task = Task.objects.get(pk=id)
            task.name = name
            task.duration = duration
            task.min_alloc_duration = min_alloc_duration
            task.max_day_duration = max_day_duration

            if not task.is_valid_durations():
                return HttpResponse("Invalid durations")

            task.save()

            task.depends_on.set(tasks)

        except Planning.DoesNotExist:
            return HttpResponse("Planning doesn't exist")
        except Task.DoesNotExist:
            print(depends_on)
            return HttpResponse("Task doesn't exist")


        return HttpResponseRedirect(reverse('planning:detail_planning', kwargs={'id': planning_id}))

    return HttpResponse(f'Bad')

@login_required
def delete_task(request, planning_id, id):
    try:
        task = Task.objects.get(pk=id)

        dependencies = TaskDependency.objects.filter(depends_on=task)
        if dependencies.count() > 0:
            names = [d.task.name for d in dependencies]
            return HttpResponse('Tasks: ' + ','.join(names) + f'depends on task with id: {id}')

        task.depends_on.clear()
        task.delete()

        return HttpResponseRedirect(reverse('planning:detail_planning', kwargs={'id': planning_id}))
    except Task.DoesNotExist:
        return HttpResponse('Task not found')

@require_http_methods(['GET', 'POST'])
@login_required
def edit_freetime(request, planning_id, id):
    if request.method == 'GET':
        try:
            freetime = FreeTime.objects.get(pk=id)

            context = {}
            context['title'] = 'Edit Free Time'
            context['button'] = 'Edit'
            context['form'] = FreetimeForm(initial={'start': freetime.start, 'end': freetime.end})
            return render(request, 'planning/create_freetime.html', context)
        except FreeTime.DoesNotExist:
            return HttpResponse(f'Failed to get a freetime with id: {id}')

    form = FreetimeForm(request.POST)
    if form.is_valid():
        data = form.cleaned_data
        start = data['start']
        end = data['end']

        try:
            planning = Planning.objects.get(pk=planning_id)
            freetime = FreeTime.objects.get(pk=id)

            freetime.start = start
            freetime.end = end

            if not freetime.is_valid_start_end():
                return HttpResponse('End should be later than start')

            if not planning.contains_interval(freetime.start, freetime.end):
                return HttpResponse("Planning doesn't contains the interval")

            freetimes = FreeTime.objects.filter(planning_id=planning_id)
            for f in freetimes:
                if f.overlap(freetime):
                    return HttpResponse('Overlapping')

            freetime.save()

            return HttpResponseRedirect(reverse('planning:detail_planning', kwargs={'id': planning_id}))
        except FreeTime.DoesNotExist:
            return HttpResponse(f'Failed to get a freetime with id: {id}')
        except Planning.DoesNotExist:
            return HttpResponse(f'Failed to get a planning with id: {planning_id}')

    return HttpResponse('Not a valid form')


@login_required
def delete_freetime(request, planning_id, id):
    try:
        freetime = FreeTime.objects.get(pk=id)
        freetime.delete()

        return HttpResponseRedirect(reverse('planning:detail_planning', kwargs={'id': planning_id}))
    except FreeTime.DoesNotExist:
        return HttpResponse('Freetime not found')
