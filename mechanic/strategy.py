import json

import random
import os
import asyncio
from subprocess import Popen, PIPE, STDOUT

class Client(object):
    def get_command(self):
        pass

    def close(self):
        pass

    def send_message(self, t, d):
        pass

    def get_solution_id(self):
        return random.randint(11000, 12000)


class FileClient(Client):
    def __init__(self, path_to_script):
        self.process = Popen(path_to_script, stdout=PIPE, stdin=PIPE, stderr=STDOUT)#, preexec_fn=os.setsid)
        self.last_message = None

    def send_message(self, t, d):
        msg = {
            'type': t,
            'params': d
        }
        msg_bytes = '{}\n'.format(json.dumps(msg)).encode()

        self.process.stdin.write(msg_bytes)
        self.process.stdin.flush()

    @asyncio.coroutine
    def get_command(self):
        try:
            line = self.process.stdout.readline().decode('utf-8')
            state = json.loads(line)
            return state
        except Exception as e:
            return {'debug': str(e)}
