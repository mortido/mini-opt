import requests
from lxml import html
import sys

solution = 14041

RANKED_PAGES_MAX = '//div[@id="ranked-games"]//ul[@class="pagination"]/li[last()]/a/@data-id'
UNRANKED_PAGES_MAX = '//div[@id="unranked-games"]//ul[@class="pagination"]/li[last()]/a/@data-id'

RANKED_SESSION_PATH = '//div[@id="ranked-games"]//tr[@class="session-item"]'
UNRANKED_SESSION_PATH = '//div[@id="unranked-games"]//tr[@class="session-item"]'


def process_session(tree, is_unranked=False):
    # tree.xpath('./td/a[@class="profile-link"]')
    winners_lives = int(tree.xpath('./td[last()-1]/text()')[0].strip())
    names = [s.strip()[:-2] for s in tree.xpath('./td/a[@class="profile-link"]/text()') if len(s.strip()) > 1]
    if is_unranked:
        names = names[1:]

    if len(names) != 2:
        # that guy without name.....
        print("NO NAME ERROR!")

    solutions = [int(s.strip()[1:-1]) for s in tree.xpath('./td/a[position()=2 or position()=4]/text()')]

    is_we_win = solution == solutions[0]

    print(solutions, is_we_win)

    return 0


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
while page <= 1:  # max(rp_max, urp_max):
    if rp_max >= page:
        for session in tree.xpath(RANKED_SESSION_PATH):
            process_session(session)

    if urp_max >= page:
        for session in tree.xpath(UNRANKED_SESSION_PATH):
            process_session(session, True)
    page += 1
    response = requests.get(url_pattern.format(solution, page, page))
    tree = html.fromstring(response.text)





