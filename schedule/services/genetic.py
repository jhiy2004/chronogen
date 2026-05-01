import random
from typing import Iterable, Callable

from schedule.domain.schedule import GeneratedSchedule
from schedule.domain.task_tracker import TaskTracker
from planning.models import Task, FreeTime, Planning

def schedule_breed(father: GeneratedSchedule, mother: GeneratedSchedule, empty_schedule_generator: Callable[[], GeneratedSchedule], mutation_rate: float) -> GeneratedSchedule:
    son  = empty_schedule_generator()

    task_dict = dict([(t.task_model, t) for t in son.task_trackers])

    qtd_freetimes = len(father.freetimes_blocks)
    for freetime_i in range(qtd_freetimes):
        mother_frags = mother.freetimes_blocks[freetime_i].fragments
        father_frags = father.freetimes_blocks[freetime_i].fragments

        qtd_mother_frags = len(mother_frags)
        qtd_father_frags = len(father_frags)
        max_frag = max(qtd_mother_frags, qtd_father_frags)

        for frag_i in range(max_frag):
            if frag_i >= qtd_mother_frags:
                t = task_dict[father_frags[frag_i].task_model]

                # Mutation!
                if random.random() < mutation_rate:
                    t = choose_task(son.task_trackers, [t])

            elif frag_i >= qtd_father_frags:
                t = task_dict[mother_frags[frag_i].task_model]

                # Mutation!
                if random.random() < mutation_rate:
                    t = choose_task(son.task_trackers, [t])

            else:
                tasks_options = [
                    task_dict[mother_frags[frag_i].task_model],
                    task_dict[father_frags[frag_i].task_model]
                ]

                # Mutation!
                if random.random() < mutation_rate:
                    t = choose_task(son.task_trackers, tasks_options)
                else:
                    t = choose_task(tasks_options)

            if t is None:
                print("Happened!!!")
                break

            son.freetimes_blocks[freetime_i].append_fragment(t)

    return son


def choose_task(tasks: list[TaskTracker], chosen: list[TaskTracker] = []) -> TaskTracker | None:
    can_choose = list(set(tasks).difference(chosen))
    max_choice = len(can_choose) - 1

    if max_choice < 0:
        return None

    choice = random.randint(0, max_choice)

    return can_choose[choice]


def empty_schedule_generator_closure(tasks: Iterable[Task], freetimes: Iterable[FreeTime], planning: Planning) -> Callable[[], GeneratedSchedule]:
    def empty_schedule_generator() -> GeneratedSchedule:
        generated = GeneratedSchedule(tasks, freetimes, planning)
        return generated

    return empty_schedule_generator

def generate_schedule(empty_schedule_generator) -> GeneratedSchedule:
    generated = empty_schedule_generator()

    for f in generated.freetimes_blocks:
        chosen = []
        while True:
            t = choose_task(generated.task_trackers, chosen)
            chosen.append(t)

            if t is None:
                break

            while True:
                res = f.append_fragment(t)
                if res is None:
                    break

    return generated


# Reference: https://medium.com/@afonsolelis/algor%C3%ADtimos-gen%C3%A9ticos-61805b619668
def genectic_algorithm_schedule(generations: int, mutation_rate: float, pop_size: int, empty_schedule_generator: Callable[[], GeneratedSchedule]) -> GeneratedSchedule | None:
    population = [generate_schedule(empty_schedule_generator) for _ in range(pop_size)]

    best_individual = None
    average_fitness_values = []
    max_fitness_values = []
    best_fitness = float('-inf')

    for _ in range(generations):
        fitness_values = [individual.fitness() for individual in population]

        average = sum(fitness_values) / pop_size
        max_fitness = max(fitness_values)

        average_fitness_values.append(average)
        max_fitness_values.append(max_fitness)

        if max_fitness > best_fitness:
            best_individual = population[fitness_values.index(max_fitness)]
            best_fitness = max_fitness

        selected_parents = random.choices(population, weights=[f / sum(fitness_values) for f in fitness_values], k=pop_size)

        new_population = []
        for _ in range(pop_size):
            parent1, parent2 = random.sample(selected_parents, 2)
            son = schedule_breed(parent1, parent2, empty_schedule_generator, mutation_rate)

            new_population.append(son)

        population = new_population
    return best_individual
