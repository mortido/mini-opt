import requests
from lxml import html
import sys
import json

solution = 14418
MAX_PARSING_PAGE = 5
PARSE_UNRANKED = True

tops = ['Алексей Дичковский', 'Денис Уткин', 'Владимир Киселев']

RANKED_PAGES_MAX = '//div[@id="ranked-games"]//ul[@class="pagination"]/li[last()]/a/@data-id'
UNRANKED_PAGES_MAX = '//div[@id="unranked-games"]//ul[@class="pagination"]/li[last()]/a/@data-id'

RANKED_SESSION_PATH = '//div[@id="ranked-games"]//tr[@class="session-item"]'
UNRANKED_SESSION_PATH = '//div[@id="unranked-games"]//tr[@class="session-item"]'

MAPS = dict((i + 1, m) for i, m in
            enumerate(['PillMap', 'PillHubbleMap', 'PillHillMap', 'PillCarcassMap', 'IslandMap', 'IslandHoleMap']))
CARS = dict((i + 1, c) for i, c in enumerate(['Buggy', 'Bus', 'SquareWheelsBuggy']))

PLAYERS = {}

map_stat = {}
car_stat = {}
map_car_stat = {}
solutions_stat = {}
map_car_top_stat = {}

matches_count = 0
draws_count = 0
match_wins = 0
game_wins = 0
games_count = 0

def process_session(tree, is_unranked=False):
    global matches_count
    global draws_count
    global match_wins
    global game_wins
    global games_count

    # tree.xpath('./td/a[@class="profile-link"]')
    winners_lives = int(tree.xpath('./td[last()-1]/text()')[0].strip())
    names = [s.strip()[:-2] for s in tree.xpath('./td/a[@class="profile-link"]/text()') if len(s.strip()) > 1]
    if is_unranked:
        names = names[1:]

    if len(names) != 2:
        # that guy without name.....
        print("NO NAME ERROR!")
        return

    solutions = [int(s.strip()[1:-1]) for s in tree.xpath('./td/a[position()=2 or position()=4]/text()')]

    PLAYERS[solutions[0]] = names[0]
    PLAYERS[solutions[1]] = names[1]

    have_we_won = solution == solutions[0]

    replay_url = tree.xpath('./td[last()]/a/@data-href')

    if len(replay_url) == 0:
        print("Unfinished session... continue.")
        return

    replay = None
    try:
        replay = requests.get(replay_url[0]).json()['visio_info']
    except:
        print("REQUEST EROR", solutions)
        return

    our_id = 0
    enemy_id = 0
    current_map_id = 0
    current_car_id = 0
    current_lives_1 = 5
    current_lives_2 = 5

    player_wins = {}
    player_loses = {}
    player_draws = {}

    for line in replay:
        if line['type'] == 'tick':
            continue
        if line['type'] == 'new_match':
            if current_map_id != 0:
                # TODO: draw game
                if current_lives_2 > line['params']['lives']['2'] and current_lives_1 > line['params']['lives']['1']:
                    temp_map = player_draws.get(current_map_id, {})
                    temp_car = temp_map.get(current_car_id, 0)
                    temp_car += 1
                    temp_map[current_car_id] = temp_car
                    player_draws[current_map_id] = temp_map
                elif current_lives_1 > line['params']['lives']['1']:
                    temp_map = player_loses.get(current_map_id, {})
                    temp_car = temp_map.get(current_car_id, 0)
                    temp_car += 1
                    temp_map[current_car_id] = temp_car
                    player_loses[current_map_id] = temp_map
                else:
                    temp_map = player_wins.get(current_map_id, {})
                    temp_car = temp_map.get(current_car_id, 0)
                    temp_car += 1
                    temp_map[current_car_id] = temp_car
                    player_wins[current_map_id] = temp_map

                current_lives_1 = line['params']['lives']['1']
                current_lives_2 = line['params']['lives']['2']

            current_map_id = line['params']['proto_map']['external_id']
            current_car_id = line['params']['proto_car']['external_id']

        elif line['type'] == 'end_game':
            if line['params']['2'] > 0:
                our_id = int(have_we_won)
                enemy_id = 1 - our_id

                temp_map = player_loses.get(current_map_id, {})
                temp_car = temp_map.get(current_car_id, 0)
                temp_car += 1
                temp_map[current_car_id] = temp_car
                player_loses[current_map_id] = temp_map
            else:
                enemy_id = int(have_we_won)
                our_id = 1 - enemy_id

                temp_map = player_wins.get(current_map_id, {})
                temp_car = temp_map.get(current_car_id, 0)
                temp_car += 1
                temp_map[current_car_id] = temp_car
                player_wins[current_map_id] = temp_map

    if our_id:
        temp = player_loses
        player_loses = player_wins
        player_wins = temp


    for mp in player_wins:
        m = player_wins[mp]
        for car in m:
            v = m[car]

            a = car_stat.get(car, [0, 0, 0])
            a[0] += v
            car_stat[car] = a

            a = map_stat.get(mp, [0, 0, 0])
            a[0] += v
            map_stat[mp] = a

            a = solutions_stat.get(solutions[have_we_won], [0, 0, 0])
            a[0] += v
            solutions_stat[solutions[have_we_won]] = a

            a = map_car_stat.get(mp, {})
            b = a.get(car, [0, 0, 0])
            b[0] += v
            a[car] = b
            map_car_stat[mp] = a

            if names[have_we_won] in tops:
                a = map_car_top_stat.get(mp, {})
                b = a.get(car, [0, 0, 0])
                b[0] += v
                a[car] = b
                map_car_top_stat[mp] = a

            match_wins += v
            matches_count += v

    for mp in player_loses:
        m = player_loses[mp]
        for car in m:
            v = m[car]

            a = car_stat.get(car, [0, 0, 0])
            a[1] += v
            car_stat[car] = a

            a = map_stat.get(mp, [0, 0, 0])
            a[1] += v
            map_stat[mp] = a

            a = solutions_stat.get(solutions[have_we_won], [0, 0, 0])
            a[1] += v
            solutions_stat[solutions[have_we_won]] = a

            a = map_car_stat.get(mp, {})
            b = a.get(car, [0, 0, 0])
            b[1] += v
            a[car] = b
            map_car_stat[mp] = a

            if names[have_we_won] in tops:
                a = map_car_top_stat.get(mp, {})
                b = a.get(car, [0, 0, 0])
                b[1] += v
                a[car] = b
                map_car_top_stat[mp] = a

            matches_count += v

    for mp in player_draws:
        m = player_draws[mp]
        for car in m:
            v = m[car]

            a = car_stat.get(car, [0, 0, 0])
            a[2] += v
            car_stat[car] = a

            a = map_stat.get(mp, [0, 0, 0])
            a[2] += v
            map_stat[mp] = a

            a = solutions_stat.get(solutions[have_we_won], [0, 0, 0])
            a[2] += v
            solutions_stat[solutions[have_we_won]] = a

            a = map_car_stat.get(mp, {})
            b = a.get(car, [0, 0, 0])
            b[2] += v
            a[car] = b
            map_car_stat[mp] = a

            if names[have_we_won] in tops:
                a = map_car_top_stat.get(mp, {})
                b = a.get(car, [0, 0, 0])
                b[2] += v
                a[car] = b
                map_car_top_stat[mp] = a

            matches_count += v
            draws_count += v

    print(solutions, have_we_won, solutions[1 - have_we_won], solutions[have_we_won])
    # print(player_loses)
    # print(player_wins)

    games_count += 1
    game_wins += int(have_we_won)


if len(sys.argv) > 1:
    solution = int(sys.argv[1])

url_pattern = "https://aicups.ru/solution/{0}/?rp={1}&up={2}"
response = requests.get(url_pattern.format(solution, 1, 1))
tree = html.fromstring(response.text)

rp_max = tree.xpath(RANKED_PAGES_MAX)
urp_max = tree.xpath(UNRANKED_PAGES_MAX)
rp_max = int(rp_max[0]) if len(rp_max) else 1
urp_max = int(urp_max[0]) if len(urp_max) else 1

page = 1
while page <= min(MAX_PARSING_PAGE, max(rp_max, urp_max)):
    if rp_max >= page:
        for session in tree.xpath(RANKED_SESSION_PATH):
            process_session(session)

    if PARSE_UNRANKED and urp_max >= page:
        for session in tree.xpath(UNRANKED_SESSION_PATH):
            process_session(session, True)

    page += 1
    response = requests.get(url_pattern.format(solution, page, page))
    tree = html.fromstring(response.text)


def print_winrate(winrates):
    for name, rate, count, draws in sorted(winrates, reverse=True, key=lambda x: x[1]):
        print("{0:-<50} {1:.2f}% of {2} and {3} draws".format(name, rate, count, draws))
    print('======================================================')


print('======================================================')
print('{0} ({1})\t\tGAME_WINRATE: {2:.2f}% of {3}\tMATCH_WINRATE:{4:.2f}% of {5}'.format(PLAYERS[solution], solution,
                                                                                         100 * game_wins / games_count,
                                                                                         games_count,
                                                                                         100 * match_wins / matches_count,
                                                                                         matches_count))
print('======================================================')
print('MAPS:')
rates = []
for i in map_stat:
    count = sum(map_stat[i])
    rates.append((MAPS[i], 100 * map_stat[i][0] / count, count, map_stat[i][2]))

print_winrate(rates)

print('CARS:')
rates = []
for i in car_stat:
    count = sum(car_stat[i])
    rates.append((CARS[i], 100 * car_stat[i][0] / count, count, car_stat[i][2]))

print_winrate(rates)

print('MAPS-CARS:')
rates = []
for i in map_car_stat:
    for j in map_car_stat[i]:
        count = sum(map_car_stat[i][j])
        rates.append(("{0}-{1}".format(MAPS[i], CARS[j]), 100 * map_car_stat[i][j][0] / count, count, map_car_stat[i][j][2]))
print_winrate(rates)

print('SOLUTIONS (match winrate):')
rates = []
for i in solutions_stat:
    count = sum(solutions_stat[i])
    rates.append(("{0} ({1})".format(PLAYERS[i], i), 100 * solutions_stat[i][0] / count, count, solutions_stat[i][2]))
print_winrate(rates)

print('AGAINST TOP:')
rates = []
for i in map_car_top_stat:
    for j in map_car_top_stat[i]:
        count = sum(map_car_top_stat[i][j])
        rates.append(("{0}-{1}".format(MAPS[i], CARS[j]), 100 * map_car_top_stat[i][j][0] / count, count, map_car_top_stat[i][j][2]))
print_winrate(rates)