#!/usr/bin/python
"""Authenticate only on a connection accepted by the unit's main process."""
import base64
import http.client
import json
import os
import socket
import struct
import time
from pathlib import Path

from ansible.module_utils.basic import AnsibleModule


def proc_endpoint(endpoint):
    # Linux prints each 32-bit word of an address in host byte order.
    host, port = endpoint[:2]
    packed = socket.inet_pton(socket.AF_INET6 if ':' in host else socket.AF_INET, host)
    words = struct.unpack('=4I' if len(packed) == 16 else '=I', packed)
    return ''.join('%08X' % word for word in words) + ':%04X' % port


def accepted_by(sock, pid):
    # Match the reverse four-tuple of this exact connection. Checking a
    # listening port alone would allow a different process to rebind it.
    server = proc_endpoint(sock.getpeername())
    client = proc_endpoint(sock.getsockname())
    table = '/proc/net/tcp6' if sock.family == socket.AF_INET6 else '/proc/net/tcp'
    with open(table) as rows:
        for row in rows:
            fields = row.split()
            if fields[1:4] == [server, client, '01'] and fields[9] != '0':
                target = 'socket:[%s]' % fields[9]
                for fd in Path('/proc/%d/fd' % pid).iterdir():
                    try:
                        if os.readlink(str(fd)) == target:
                            return True
                    except FileNotFoundError:
                        continue
    return False


def probe(host, port, pid, password):
    with socket.create_connection((host, port), timeout=4) as sock:
        # OpenCode may defer accept until the first bytes arrive. Send only
        # the request line, keeping the headers private until ownership is known.
        sock.sendall(b'GET /api/location HTTP/1.1\r\n')
        for _ in range(10):
            if accepted_by(sock, pid):
                break
            time.sleep(0.05)
        else:
            raise ValueError('Unverified connection')
        token = base64.b64encode(('opencode:' + password).encode()).decode('ascii')
        address = sock.getpeername()[0]
        if sock.family == socket.AF_INET6:
            address = '[' + address + ']'
        headers = 'Host: %s:%d\r\nAuthorization: Basic %s\r\nConnection: close\r\n\r\n'
        sock.sendall((headers % (address, port, token)).encode('ascii'))
        with http.client.HTTPResponse(sock) as response:
            response.begin()
            if response.status != 200:
                raise ValueError('API unavailable')
            location = json.loads(response.read(65536))
        if not isinstance(location, dict) or not isinstance(location.get('directory'), str):
            raise ValueError('Unexpected API response')


def main():
    module = AnsibleModule(argument_spec=dict(
        unit=dict(required=True), host=dict(required=True),
        port=dict(type='int', required=True), password=dict(required=True, no_log=True),
    ))
    args = module.params
    rc, output, _ = module.run_command([
        'systemctl', '--user', 'show', '--property=ActiveState,MainPID', args['unit']
    ])
    state = dict(line.split('=', 1) for line in output.splitlines() if '=' in line)
    try:
        pid = int(state.get('MainPID', '0'))
        if rc or state.get('ActiveState') != 'active' or pid <= 0:
            raise ValueError('Inactive service')
        probe(args['host'], args['port'], pid, args['password'])
    except (OSError, ValueError, http.client.HTTPException):
        module.fail_json(msg='Could not verify the OpenCode service and API')
    module.exit_json(changed=False)


if __name__ == '__main__':
    main()
