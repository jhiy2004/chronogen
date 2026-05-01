# Chronogen

Chronogen is an application that generates schedules based on a selected range of days, available free-time blocks,
and tasks with custom constraints. Each task requires a name, a total required duration, a minimum session duration,
and a maximum amount of time that can be allocated in a single day.

To generate schedules, Chronogen uses a genetic algorithm that optimizes the use of available free time by minimizing
wasted time blocks while respecting all task constraints.

The algorithm is configured with a population size, number of generations, and mutation rate. It starts by generating
a random population of valid schedules. Schedules with lower waste have a higher chance of being selected as parents for
the next generation.

New schedules are created by breeding two parent schedules. The child inherits task choices based on the parents,
while random mutations may occur during breeding to introduce diversity and improve the search for better solutions.

After multiple generations, Chronogen returns an optimized schedule with efficient use of the available time.

---

## Technologies
- Python
- Django
- SQLite
- HTML / CSS
- Genetic Algorithm

---

## Project Structure

```bash
chronogen/
├── chronogen/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── planning/
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   ├── templates/planning/
│   └── static/planning/
├── schedule/
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   ├── domain/
│   ├── services/
│   └── templates/schedule/
├── templates/
│   └── registration/
└── manage.py
```

---

## Installation

```bash
git clone ...
cd chronogen
python -m venv venv
source venv/bin/activate   # Linux
venv\Scripts\activate      # Windows

pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

---

## Database Diagram

![Database diagram](./db_diagram.svg)

---

## Applications

### Planning

The **planning** app contains the models and routes responsible for managing:

- Planning
- FreeTime
- Task
- TaskDependency

#### Routes

- `/planning/create`  
  Form page to create a new planning by defining the start and end dates.

- `/planning/:planning_id`  
  Displays all information related to a planning, including tasks, free-time blocks, and an option to generate a schedule.

- `/planning/:planning_id/task`  
  Form page to create a new task, including name, total duration, minimum session duration, maximum daily duration, and dependencies.

- `/planning/:planning_id/free`  
  Form page to create a new free-time block by defining start and end datetimes.

- `/planning/:planning_id/task/edit/:id`  
  Form page to edit an existing task.

- `/planning/:planning_id/task/delete/:id`  
  Deletes a task.

- `/planning/:planning_id/freetime/edit/:id`  
  Form page to edit an existing free-time block.

- `/planning/:planning_id/freetime/delete/:id`  
  Deletes a free-time block.

---

### Schedule

The **schedule** app contains the models and routes responsible for managing:

- Schedule
- ScheduleTask

#### Routes

- `/planning/:planning_id/schedule`  
  Generates and previews a schedule using the genetic algorithm.

- `/planning/:planning_id/:schedule_id`  
  Displays all information related to a saved schedule.

- `/planning/:planning_id/save`  
  Saves the generated schedule preview.

---

## Screenshots
![List Plannings](./screenshots/list_plannings.png)
![Detail Planning](./screenshots/detail_planning.png)
![Create Task](./screenshots/create_task.png)
![Create Freetime](./screenshots/create_freetime.png)
![Preview Schedule](./screenshots/preview_schedule.png)
