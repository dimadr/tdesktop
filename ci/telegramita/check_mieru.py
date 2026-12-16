import json
import os
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path


def check(binary, directory, protocol):
    with socket.socket() as listener:
        listener.bind(('127.0.0.1', 0))
        port = listener.getsockname()[1]
    binding = {'protocol': protocol, 'port': 443}
    server = {'ipAddress': '127.0.0.1', 'portBindings': [binding]}
    profile = {
        'profileName': 'telegramita',
        'user': {'name': 'local-check', 'password': 'local-check-only'},
        'servers': [server],
        'mtu': 1400,
    }
    config = directory / 'client.json'
    config.write_text(json.dumps({
        'profiles': [profile], 'activeProfile': 'telegramita', 'rpcPort': 0,
        'socks5Port': port, 'socks5ListenLAN': False,
        'advancedSettings': {'noCheckUpdate': True}, 'loggingLevel': 'INFO',
    }), encoding='utf-8')
    env = dict(os.environ, MIERU_CONFIG_JSON_FILE=str(config))
    proc = subprocess.Popen([binary, 'run'], env=env, cwd=directory)
    try:
        deadline = time.monotonic() + 15
        while proc.poll() is None and time.monotonic() < deadline:
            try:
                client = socket.create_connection(('127.0.0.1', port), timeout=1)
            except OSError:
                time.sleep(0.15)
                continue
            with client:
                client.settimeout(4)
                client.sendall(b'\x05\x01\x00')
                with client.makefile('rb') as stream:
                    if stream.read(2) != b'\x05\x00':
                        raise RuntimeError('SOCKS5 negotiation failed')
            break
        else:
            raise RuntimeError(f'{protocol} profile failed, exit={proc.poll()}')
    finally:
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait(timeout=5)
    print(f'{protocol} profile, local SOCKS5 handshake and process stop passed')


with tempfile.TemporaryDirectory() as temp:
    for transport in ('TCP', 'UDP'):
        check(sys.argv[1], Path(temp), transport)
