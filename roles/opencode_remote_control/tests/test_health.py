"""Loopback tests for the actual TCP ownership check. No systemd required."""
import os
import socket
import sys
import threading
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'library'))
from opencode_rc_health import probe


class HealthTest(unittest.TestCase):
    def request(self, pid, body=b'{"directory":"/tmp"}', family=socket.AF_INET):
        host = '::1' if family == socket.AF_INET6 else '127.0.0.1'
        self.received = b''
        with socket.socket(family) as listener:
            listener.bind((host, 0))
            listener.listen()
            listener.settimeout(4)

            def serve():
                with listener.accept()[0] as peer:
                    peer.settimeout(4)
                    while b'\r\n\r\n' not in self.received:
                        data = peer.recv(4096)
                        if not data:
                            return
                        self.received += data
                    peer.sendall(b'HTTP/1.1 200 OK\r\nConnection: close\r\n\r\n' + body)

            worker = threading.Thread(target=serve)
            worker.start()
            try:
                probe(host, listener.getsockname()[1], pid, 'test-only')
            finally:
                worker.join()

    def test_managed_connection(self):
        self.request(os.getpid())
        self.assertIn(b'Authorization: Basic ', self.received)

    @unittest.skipUnless(socket.has_ipv6, 'IPv6 unavailable')
    def test_ipv6(self):
        self.request(os.getpid(), family=socket.AF_INET6)

    def test_wrong_owner_gets_no_credentials(self):
        with self.assertRaises((ValueError, PermissionError)):
            self.request(os.getppid())
        self.assertEqual(self.received, b'GET /api/location HTTP/1.1\r\n')

    def test_unrelated_response(self):
        with self.assertRaises(ValueError):
            self.request(os.getpid(), b'{"ok":true}')


if __name__ == '__main__':
    unittest.main()
