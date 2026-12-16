"""Fixed timing, random search and a genetic algorithm (PyGAD)."""
import random
import pygad
from traffic_sim import make_cars, average_wait

FIXED = [30, 30, 0] * 9
SPACE = [range(10, 61), range(10, 61), range(0, 60)] * 9
TRAIN_SEEDS, TEST_SEEDS = (1, 2), (101, 102, 103, 104, 105)

def score(plan, cars_list):
    return sum(average_wait(plan, c) for c in cars_list) / len(cars_list)

def optimise(scenario, population=30, generations=30, seed=0, progress=None):
    train = [make_cars(scenario, s) for s in TRAIN_SEEDS]
    history = []

    def fitness(ga, solution, index):
        return -score([int(g) for g in solution], train)  # PyGAD maximises

    def on_generation(ga):
        history.append(-max(ga.last_generation_fitness))
        if progress:
            progress(ga.generations_completed / generations)

    rng = random.Random(seed)

    def mutate(children, ga):
        """Nudge timings: either one light, or the same setting at every light."""
        for child in children:
            for _ in range(rng.randint(1, 3)):
                gene, step = rng.randrange(27), rng.choice([-8, -4, -2, 2, 4, 8])
                genes = range(gene % 3, 27, 3) if rng.random() < .3 else [gene]
                for g in genes:
                    low, high = SPACE[g].start, SPACE[g].stop - 1
                    child[g] = min(high, max(low, child[g] + step))
        return children

    # Start with simple plans (every light the same), including the fixed one
    start = [FIXED] + [[rng.randrange(10, 46), rng.randrange(10, 46), 0] * 9
                       for _ in range(population - 1)]
    ga = pygad.GA(num_generations=generations, initial_population=start,
                  num_parents_mating=population // 2, fitness_func=fitness,
                  gene_type=int, parent_selection_type="tournament",
                  crossover_type="uniform", mutation_type=mutate, keep_elitism=2,
                  on_generation=on_generation, random_seed=seed, suppress_warnings=True)
    ga.run()
    best = [int(g) for g in ga.best_solution(ga.last_generation_fitness)[0]]

    # Random search gets about the same number of tries
    tries = [[rng.choice(s) for s in SPACE] for _ in range(population * generations)]
    best_random = min(start + tries, key=lambda p: score(p, train))

    test = [make_cars(scenario, s) for s in TEST_SEEDS]  # unseen traffic
    plans = {"Fixed timing": FIXED, "Random search": best_random, "Genetic algorithm": best}
    return {"plans": plans, "history": history,
            "results": {name: score(p, test) for name, p in plans.items()}}
