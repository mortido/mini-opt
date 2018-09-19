from multiprocessing import Pool
import random
from itertools import product
from asyncio import events
import os

from mechanic.game import Game
from mechanic.strategy import FileClient

###########################################
maps = ['PillMap', 'PillCarcassMap', 'IslandHoleMap', 'PillHubbleMap', 'PillHillMap', 'IslandMap',
        'PillMap', 'PillCarcassMap', 'IslandHoleMap', 'PillHubbleMap', 'PillHillMap', 'IslandMap',
        'PillMap', 'PillCarcassMap', 'IslandHoleMap', 'PillHubbleMap', 'PillHillMap', 'IslandMap',
        'PillMap', 'PillCarcassMap', 'IslandHoleMap', 'PillHubbleMap', 'PillHillMap', 'IslandMap',
        'PillMap', 'PillCarcassMap', 'IslandHoleMap', 'PillHubbleMap', 'PillHillMap', 'IslandMap',
        'PillMap', 'PillCarcassMap', 'IslandHoleMap', 'PillHubbleMap', 'PillHillMap', 'IslandMap', ]
cars = ['Buggy']  # , 'SquareWheelsBuggy']#]#, 'Bus']#Bus

games = [','.join(t) for t in product(maps, cars)]
games2 = games[::-1]

seed_1 = 42
seed_2 = 2707

###################################################

SURVIVED = 5
MAX_GENERATION = 1000
MUTATION_PROB = 0.3
POPULATION_SIZE = 18

PROCESS_POOL = 2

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
        self.value += abs(step) * step ** 3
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
            # step = random.random() - 0.5
            self.value *= math.exp(abs(step) * step ** 3)

    def to_text(self):
        return "(FloatValue, \"{0}\", {1})".format(self.name, self.value)


# VERSION 1.0
# constants_proto = [(IntRange, "mutate_type", 0, 2, 0),
#                    (IntRange, "crossover_type", 0, 1, 0),
#                    (IntRange, "randomization_type", 0, 1, 0),
#                    (IntRange, "aim_type", 0, 2, 0),
#                    (IntRange, "aim_theta", 0, 2, 1),
#                    (IntRange, "my_danger_theta", 0, 2, 1),
#                    (IntRange, "enemy_danger_theta", 0, 2, 1),
#                    (ZeroOneValue, "aim_safety_coeff", 1),
#                    (ZeroOneValue, "aim_attack_coeff", 1),
#                    (ZeroOneValue, "my_danger_coeff", 1),
#                    (ZeroOneValue, "enemy_danger_coeff", 1),
#                    (IntRange, "use_sigmoid", 0, 1, 0),
#                    (FloatValue, "aim_safety_shift", 0),
#                    (FloatValue, "aim_attack_shift", 0),
#                    (FloatValue, "my_danger_shift", 0),
#                    (FloatValue, "enemy_danger_shift", 0),
#                    (ZeroOneValue, "aim_safety_sig_coeff", 1),
#                    (ZeroOneValue, "aim_attack_sig_coeff", 1),
#                    (ZeroOneValue, "my_danger_sig_coeff", 1),
#                    (ZeroOneValue, "enemy_danger_sig_coeff", 1)]

# # VERSION 2.1
# constants_proto = [(FloatValue, "a", -9000),
#                    (FloatValue, "b", 8000),
#                    (FloatValue, "c", 500),
#                    (FloatValue, "d", 500),
#                    (FloatValue, "h", 1.9),
#                    (FloatValue, "i", 50),
#                    (ZeroOneValue, "e", 1.0),
#                    (ZeroOneValue, "f", 0.9),
# (IntRange, "mult_1", 0, 1, 0)
#                    ]

# VERSION 2.2
constants_proto = [(FloatValue, "a", 0.15),
                   (FloatValue, "b", 700),
                   (FloatValue, "c", -0.95),
                   (FloatValue, "d", 0.005),
                   (FloatValue, "e", 5),
                   (FloatValue, "f", 150),
                   (FloatValue, "g", -100),
                   (FloatValue, "h", -20),
                   (FloatValue, "i", 0.05),
                   (FloatValue, "j", 0.3),
                   (FloatValue, "k", 2.5),
                   ]
# (FloatValue, "a", 200.0)
# (FloatValue, "b", 2.4287872000553765)
# (FloatValue, "c", 69.35556699387328)
# (FloatValue, "d", 1.4637013475869713)
# (FloatValue, "e", 0.9993466454939748)
# (FloatValue, "f", 0.6756274573542866)
# (FloatValue, "g", 99.65275138429726)
# (FloatValue, "h", 1.0)
import os
import signal
import platform


# import pyglet
# import pymunk.pyglet_util
# import argparse
#
# from asyncio import events
#
# window = pyglet.window.Window(1200, 800, vsync=False)
# draw_options = pymunk.pyglet_util.DrawOptions()
# _ = pyglet.clock.ClockDisplay(interval=0.016)
#
# loop = events.new_event_loop()
# events.set_event_loop(loop)
#
# @window.event
# def on_draw():
#     pyglet.gl.glClearColor(255, 255, 255, 255)
#     window.clear()
#     game.draw(draw_options)
#     if not game.game_complete:
#         future_message = loop.run_until_complete(game.tick())
#     else:
#         winner = game.get_winner()
#         if winner:
#             pyglet.text.Label("Player {} win".format(winner.id), font_name='Times New Roman',
#                               font_size=36,
#                               color=(255, 0, 0, 255),
#                               x=600, y=500,
#                               anchor_x='center', anchor_y='center').draw()
#         else:
#             pyglet.text.Label("Draw", font_name='Times New Roman',
#                               font_size=36,
#                               color=(255, 0, 0, 255),
#                               x=600, y=500,
#                               anchor_x='center', anchor_y='center').draw()
#
# pyglet.app.run()

def play_game(strat1, strat2, matches):
    # fc = FileClient(strat1)
    fc = FileClient(strat1)
    sc = FileClient(strat2)
    game = Game([fc, sc], matches)

    loop = events.new_event_loop()
    while not game.game_complete:
        loop.run_until_complete(game.tick())

    fc.send_message("end_game", {})
    sc.send_message("end_game", {})

    # fc.process.kill()
    # sc.process.kill()
    fc.process.wait()
    sc.process.wait()

    # if fc.process.is_alive():
    #     os.kill(fc.process.pid, signal.SIGTERM)
    #
    # if sc.process.is_alive():
    #     os.kill(sc.process.pid, signal.SIGTERM)

    # os.killpg(os.getpgid(fc.process.pid), signal.SIGTERM)
    # os.killpg(os.getpgid(sc.process.pid), signal.SIGTERM)
    return game.all_players[0].lives, game.all_players[1].lives, game.tick_num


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
        s.fitness = self.fitness
        return s

    def mutate(self):
        # while random.random() < 0.5:
        #     i = random.randint(0, len(constants_proto) - 1)
        #     self.values[i].mutate()

        for i in range(len(self.values)):
            # i = random.randint(0, len(constants_proto) - 1)
            # # just a little bit lower chance to pick int range value
            # if isinstance(self.values[i], IntRange):
            #     i = random.randint(0, len(constants_proto) - 1)
            # if isinstance(self.values[i], IntRange) and random.random() < 0.9:
            #     continue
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
        # compete = "./strats/smartguy"
        compete = "./strats/ver_2_1_1"
        # test_strat = "./strats/opt_ver_1_0"
        test_strat = "./strats/opt_ver_2_4"

        if platform.system() == "Windows":
            compete += ".exe"
            test_strat += ".exe"
        # print("\n************************\nstarting")
        fitness = 0
        lives_1, lives_2, tick = play_game(solution.start_string(test_strat, seed_1).split(), compete, games)
        fitness += lives_1 - lives_2 - tick / 20000
        # lives_1, lives_2, tick = play_game(compete, solution.start_string(test_strat, seed_2).split(), games2)
        # fitness += lives_2 - lives_1 - tick / 20000
        # print(
        #     "m_t={0}, cr_t={1}, rnd_t={2}, aim_t={3}, aim_th={4}, my_dng_th={5}, en_dng_th={6}, aim_safety_c={7:.4f}, aim_attack_c={8:.4f}, m_dng_c={9:.4f}, en_dng_c={10:.4f}, sig={11} :{12:.4f}".format(
        #         solution.values[0].value, solution.values[1].value, solution.values[2].value, solution.values[3].value,
        #         solution.values[4].value, solution.values[5].value, solution.values[6].value, solution.values[7].value,
        #         solution.values[8].value, solution.values[9].value, solution.values[10].value,
        #         solution.values[11].value,
        #         fitness
        #     ))

        print(", ".join("{0}={1}".format(v.name, v.value) for v in solution.values) + ":", fitness)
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

        best_ones = []
        # try restore prev run
        if self.log_dir and restore:
            for j in range(SURVIVED):
                best = Solution.open(self.log_dir, "BEST_" + str(j))
                if best is not None:
                    # prev_population.append(best)
                    best_ones.append(best)
                    print(j, "best solution restored")

            for i in range(POPULATION_SIZE):
                sol = Solution.open(self.log_dir, str(i))
                if sol is not None:
                    print(len(prev_population), " solution restored")
                    prev_population.append(sol)

        # fill population with random solutions.
        if len(prev_population) == 0:
            for i in range(POPULATION_SIZE):
                prev_population.append(Solution())

            # evaluate population
            prev_population = self.evaluate(prev_population)
            for j in range(SURVIVED):
                best_ones.append(prev_population[j].copy())

        print("^v^v^v^v^v^v^v^v^v^v^v^v^v^v^v^v^v^v^v^v^v^v^v^v^v")
        print("Preparation ended ", len(best_ones), len(prev_population))
        print("^v^v^v^v^v^v^v^v^v^v^v^v^v^v^v^v^v^v^v^v^v^v^v^v^v")

        for generation in range(MAX_GENERATION):

            # copy best and mutate it
            # curr_population.append(best.copy())
            # curr_population[0].mutate()
            idx = 0

            temp = prev_population
            prev_population = []
            for prev in temp:
                if prev.fitness > 0:
                    prev_population.append(prev)
                else:
                    print("filtered with fitness", prev.fitness)

            prev_population = best_ones + prev_population
            curr_population.append(best_ones[0].copy())
            curr_population[-1].mutate()
            idx += 1
            # for b in best_ones:
            #     curr_population.append(b.copy())
            #     curr_population[-1].mutate()
            #     idx += 1

            for i in range(idx, POPULATION_SIZE):
                parent_a, parent_b = self.get_parents(prev_population)
                curr_population.append(parent_a.merge(parent_b))
                curr_population[-1].mutate()

            prev_population = self.evaluate(curr_population)
            curr_population.clear()

            i = 0
            j = 0
            while i < SURVIVED:
                if len(best_ones) == i:
                    best_ones.append(prev_population[j].copy())
                    i += 1
                    j += 1
                    continue

                if best_ones[i].fitness < prev_population[j].fitness:
                    best_ones = best_ones[:i] + [prev_population[j].copy()] + best_ones[i:-1]
                    i += 1
                    j += 1
                else:
                    i += 1

            # if prev_population[0].fitness > best.fitness:
            #     best = prev_population[0].copy()

            print("###########################################")
            print("GENERATION", self.generations)
            print("###########################################")
            for i, b in enumerate(best_ones):
                print(i, " >>>> ", b.fitness, b)
            print("^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^")

            if self.log_dir:
                # best_ones[0].save(self.log_dir, "BEST")

                for i, p in enumerate(prev_population):
                    p.save(self.log_dir, str(i))
                for i, b in enumerate(best_ones):
                    b.save(self.log_dir, "BEST_" + str(i))

            self.generations += 1

        return best_ones[0]

    def get_parents(self, population):
        # simple tournament selection
        a = min(random.randint(0, len(population) - 1), random.randint(0, len(population) - 1))
        b = min(random.randint(0, len(population) - 1), random.randint(0, len(population) - 1))
        return population[a], population[b]

    def evaluate(self, population):

        fitnesses = self.process_pool.map(Solution.evaluate, population)
        for i, f in enumerate(fitnesses):
            population[i].fitness = f
        return sorted(population, reverse=True, key=lambda s: s.fitness)
