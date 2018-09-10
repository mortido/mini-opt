from multiprocessing import Pool
import random
from itertools import product
from asyncio import events
import os

from mechanic.game import Game
from mechanic.strategy import FileClient

###########################################
maps = ['PillMap', 'PillHubbleMap', 'PillHillMap', 'PillCarcassMap', 'IslandMap', 'IslandHoleMap']
cars = ['Buggy', 'Bus', 'SquareWheelsBuggy']

games = [','.join(t) for t in product(maps, cars)]
games2 = games[::-1]

seed_1 = 42
seed_2 = 2707

###################################################

MAX_GENERATION = 10
MUTATION_PROB = 0.3
POPULATION_SIZE = 2

PROCESS_POOL = 3

###############################################
from abc import ABC, abstractmethod
import math


class Constant(ABC):
    def __init__(self, name, val):
        self.value = val
        self.name = name

    @abstractmethod
    def mutate(self):
        pass

    @abstractmethod
    def to_text(self):
        pass

    def __str__(self):
        return self.name + " = " + str(self.value)


class ZeroOneValue(Constant):
    def mutate(self):
        step = random.random() * 2.0 - 1.0
        self.value += step ** 3
        if self.value > 1.0:
            self.value = 2 - self.value
        if self.value < 0:
            self.value *= -1.0

    def to_text(self):
        return "(ZeroOneValue, \"{0}\", {1})".format(self.name, self.value)


class IntRange(Constant):
    def __init__(self, name, a, b, val):
        self._a = a
        self._b = b
        super().__init__(name, val)

    def mutate(self):
        self.value = random.randint(self._a, self._b)

    def to_text(self):
        return "(IntRange, \"{0}\", {1}, {2}, {3})".format(self.name, self._a, self._b, self.value)


class FloatValue(Constant):
    def mutate(self):

        if abs(self.value) < 0.000001:
            self.value = random.random() * 100.0 - 50.0
        else:
            step = random.random() * 2.0 - 1.0
            self.value *= math.exp(abs(step) * step ** 3)

    def to_text(self):
        return "(FloatValue, \"{0}\", {1})".format(self.name, self.value)


constants_proto = [(IntRange, "mutate_type", 0, 2, 0),
                   (IntRange, "crossover_type", 0, 1, 0),
                   (IntRange, "randomization_type", 0, 1, 0),
                   (IntRange, "aim_type", 0, 2, 0),
                   (IntRange, "aim_theta", 0, 2, 1),
                   (IntRange, "my_danger_theta", 0, 2, 1),
                   (IntRange, "enemy_danger_theta", 0, 2, 1),
                   (ZeroOneValue, "aim_safety_coeff", 1),
                   (ZeroOneValue, "aim_attack_coeff", 1),
                   (ZeroOneValue, "my_danger_coeff", 1),
                   (ZeroOneValue, "enemy_danger_coeff", 1),
                   (IntRange, "use_sigmoid", 0, 1, 0),
                   (FloatValue, "aim_safety_shift", 0),
                   (FloatValue, "aim_attack_shift", 0),
                   (FloatValue, "my_danger_shift", 0),
                   (FloatValue, "enemy_danger_shift", 0),
                   (ZeroOneValue, "aim_safety_sig_coeff", 1),
                   (ZeroOneValue, "aim_attack_sig_coeff", 1),
                   (ZeroOneValue, "my_danger_sig_coeff", 1),
                   (ZeroOneValue, "enemy_danger_sig_coeff", 1)]


# double mirror(double val)
# {
# if (val < 0)
# return -val;
# if (val > 1)
# return 2 - val;
# return val;
# }
#
# double rand_move()
# {
# double res = random() / (0.5 * RAND_MAX) - 1;
# return res * res * res * abs(res);
# }

def play_game(strat1, strat2, matches):
    fc = FileClient(strat1)
    sc = FileClient(strat2)
    game = Game([fc, sc], matches)

    loop = events.new_event_loop()
    while not game.game_complete:
        loop.run_until_complete(game.tick())
    fc.process.terminate()
    sc.process.terminate()
    return game.get_winner().id, game.get_winner().lives, game.tick_num


class Solution:
    def __init__(self, mutate=True, proto=None):
        self.fitness = 0
        self.values = []

        if proto is None:
            proto = constants_proto

        # create random
        for v in proto:
            self.values.append(v[0](*v[1:]))
            if mutate:
                self.values[-1].mutate()

    def copy(self):
        s = Solution()
        for i, v in enumerate(self.values):
            s.values[i].value = v.value
        return s

    def mutate(self):
        i = random.randint(0, len(constants_proto) - 1)
        # just a little bit lower chance to pick int range value
        if isinstance(self.values[i], IntRange):
            i = random.randint(0, len(constants_proto) - 1)
        self.values[i].mutate()

    def merge(self, solution):
        s = Solution()
        for i, v in enumerate(self.values):
            s.values[i].value = v.value if random.random() < 0.5 else solution.values[i].value
        return s

    def start_string(self, strat_path, seed):
        return strat_path + " " + " ".join(str(v.value) for v in self.values) + " " + str(seed)

    @staticmethod
    def evaluate(solution):
        # print("\n************************\nstarting", solution)
        fitness = 0
        winner, lives, tick = play_game(solution.start_string("strats/mini-ai-cup-3.exe", seed_1), "strats/ver_1.0.exe",
                                        games)
        if winner == 0:
            fitness += lives - tick / 20000
        winner, lives, tick = play_game("strats/ver_1.0.exe", solution.start_string("strats/mini-ai-cup-3.exe", seed_2),
                                        games2)
        if winner == 1:
            fitness += lives - tick / 20000
        return fitness

    @staticmethod
    def open(log_dir, name):
        path = os.path.join(log_dir, "solution_" + name)
        if not os.path.exists(path):
            return None

        with open(path, "r") as f:
            lines = f.readlines()
            s = Solution(False, eval("[" + ",".join(lines[1:]) + "]"))
            s.fitness = float(lines[0])
            return s

    def save(self, log_dir, name):
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir)
        path = os.path.join(log_dir, "solution_" + name)
        with open(path, "w") as f:
            f.write(str(self.fitness))
            f.write("\n")
            for v in self.values:
                f.write(v.to_text())
                f.write("\n")

    def __str__(self):
        s = "SOLUTION ["
        r = "\n"
        for v in self.values:
            s += r + str(v)
            r = ",\n"
        return s + "]"


###################################################

class Solver:

    def __init__(self, log_dir=None):
        self.generations = 0
        self.log_dir = log_dir
        self.process_pool = Pool(processes=PROCESS_POOL)

    def _on_generation_end(self, generation, best, population):
        # log progress, save best
        pass

    def solve(self, restore=False):
        prev_population = []
        curr_population = []
        self.generations = 0

        # TODO: add restoring from previous runs.
        # fill population with random solutions.
        for i in range(POPULATION_SIZE):
            sol = None
            if self.log_dir and restore:
                sol = Solution.open(self.log_dir, str(i))
            if not sol:
                sol = Solution()
            prev_population.append(sol)

        if self.log_dir and restore:
            best = Solution.open(self.log_dir, "BEST")
            if best is not None:
                # replace worst with the best to recalculate it to
                prev_population[-1] =  best

        # evaluate population
        prev_population = self.evaluate(prev_population)
        best = prev_population[0].copy()

        for generation in range(MAX_GENERATION):

            # copy best and mutate it
            curr_population.append(best.copy())
            curr_population[0].mutate()

            for i in range(POPULATION_SIZE - 1):
                parent_a, parent_b = self.get_parents(prev_population)
                curr_population.append(parent_a.merge(parent_b))

                if random.random() < MUTATION_PROB:
                    curr_population[-1].mutate()

            prev_population = self.evaluate(curr_population)
            curr_population.clear()

            if prev_population[0].fitness > best.fitness:
                best = prev_population[0].copy()

            print("###########################################")
            print("GENERATION", self.generations, "BEST", best.fitness)
            print("###########################################")
            print(best)
            print("^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^")

            if self.log_dir:
                best.save(self.log_dir, "BEST")

                for i in range(POPULATION_SIZE):
                    prev_population[i].save(self.log_dir, str(i))

            self.generations += 1

        return best

    def get_parents(self, population):
        # simple tournament selection
        a = min(random.randint(0, POPULATION_SIZE - 1), random.randint(0, POPULATION_SIZE - 1))
        b = min(random.randint(0, POPULATION_SIZE - 1), random.randint(0, POPULATION_SIZE - 1))
        return population[a], population[b]

    def evaluate(self, population):
        fitnesses = self.process_pool.map(Solution.evaluate, population)
        for i, f in enumerate(fitnesses):
            population[i].fitness = f
        return sorted(population, reverse=True, key=lambda s: s.fitness)
