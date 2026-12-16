"""A small traffic simulator: a 3x3 grid of signalled intersections."""
import random

SIZE, TRAVEL, LOST, HEADWAY, DURATION = 3, 12, 3, 2, 600
MOVES = {"N": (-1, 0), "S": (1, 0), "E": (0, 1), "W": (0, -1)}  # heading of a car
LEFT = {"N": "W", "W": "S", "S": "E", "E": "N"}
RIGHT = {v: k for k, v in LEFT.items()}
# Chance per second that a car enters at each edge road
SCENARIOS = {
    "Quiet night": {"N": .03, "S": .03, "E": .03, "W": .03},
    "Morning rush (heavy eastbound)": {"N": .06, "S": .06, "E": .22, "W": .08},
    "Busy downtown": {"N": .12, "S": .12, "E": .12, "W": .12},
}

def make_cars(scenario, seed):
    """Create the same list of arriving cars for any given seed."""
    rng, cars = random.Random(seed), []
    for t in range(DURATION):
        for heading, rate in SCENARIOS[scenario].items():
            for lane in range(SIZE):
                if rng.random() < rate:
                    r, c = {"N": (SIZE - 1, lane), "S": (0, lane),
                            "E": (lane, 0), "W": (lane, SIZE - 1)}[heading]
                    turns, h = [], heading
                    for _ in range(20):  # route: 70% straight, 15% each turn
                        x = rng.random()
                        h = h if x < .7 else LEFT[h] if x < .85 else RIGHT[h]
                        turns.append(h)
                    cars.append((t, r, c, heading, turns))
    return cars

def is_green(t, heading, ns, ew, offset):
    p = (t + offset) % (ns + ew + 2 * LOST)
    if heading in "NS":
        return p < ns
    return ns + LOST <= p < ns + LOST + ew

def average_wait(plan, cars):
    """plan = [north-south green, east-west green, offset] for each of 9 lights."""
    queues = {(r, c, h): [] for r in range(SIZE) for c in range(SIZE) for h in MOVES}
    due = {}
    for t, r, c, h, turns in cars:
        due.setdefault(t, []).append((r, c, h, turns, 0))
    waited = 0
    for t in range(DURATION):
        for r, c, h, turns, step in due.pop(t, []):
            queues[r, c, h].append((turns, step))
        for (r, c, h), q in queues.items():
            i = 3 * (r * SIZE + c)
            if q and t % HEADWAY == 0 and is_green(t, h, *plan[i:i + 3]):
                turns, step = q.pop(0)
                nh = turns[step % len(turns)]
                nr, nc = r + MOVES[nh][0], c + MOVES[nh][1]
                if 0 <= nr < SIZE and 0 <= nc < SIZE:
                    due.setdefault(t + TRAVEL, []).append((nr, nc, nh, turns, step + 1))
            waited += len(q)  # every queued car waits one more second
    return waited / max(len(cars), 1)
