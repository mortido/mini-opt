from multiprocessing import Pool
from itertools import product
from asyncio import events
import platform

from mechanic.game import Game
from mechanic.strategy import FileClient

###########################################
maps = ['PillMap', 'PillCarcassMap', 'IslandHoleMap', 'PillHubbleMap', 'PillHillMap', 'IslandMap']
# cars = ['Buggy', 'SquareWheelsBuggy', 'Bus']
# cars = ['Bus']
cars = ['Buggy']
# cars = ['SquareWheelsBuggy']

LIVES_PER_MAP_PER_SIDE = 25
PROCESS_POOL = 3

TEST_STRAT = "../mini-ai-cup-3/cmake-build-release/mini-ai-cup-3"
# TEST_STRAT = "./strats/ver_2_1_1"
COPETE_STRAT = "./strats/ver_2_1_1"

if platform.system() == "Windows":
    TEST_STRAT += ".exe"
    COPETE_STRAT += ".exe"


def play_game(strat1, strat2, matches):
    fc = FileClient(strat1)
    sc = FileClient(strat2)
    game = Game([fc, sc], matches)

    loop = events.new_event_loop()
    while not game.game_complete:
        loop.run_until_complete(game.tick())

    fc.send_message("end_game", {})
    sc.send_message("end_game", {})

    fc.process.wait()
    sc.process.wait()

    return game.all_players[0].lives, game.all_players[1].lives, game.tick_num


def evaluate(match):
    # Спички
    matches = [",".join(match) for _ in range(LIVES_PER_MAP_PER_SIDE * 2)]
    result_1 = play_game(TEST_STRAT, COPETE_STRAT, matches)
    result_2 = play_game(COPETE_STRAT, TEST_STRAT, matches)

    test_lives = result_1[0] + result_2[1]
    compete_lives = result_1[1] + result_2[0]
    played_games = LIVES_PER_MAP_PER_SIDE * 4 - test_lives - compete_lives
    avg_ticks_per_match = (result_1[2] + result_2[2]) / played_games

    result = (test_lives, compete_lives, avg_ticks_per_match)
    print(match, result, "WINRATE: {0:.2f}%".format(100 * (LIVES_PER_MAP_PER_SIDE*2-compete_lives) / played_games))
    return match, result


if __name__ == "__main__":
    pool = Pool(processes=PROCESS_POOL)
    results = pool.map(evaluate, product(maps, cars))
