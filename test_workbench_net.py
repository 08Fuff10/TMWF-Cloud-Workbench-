import json
import struct
import time
import unittest
from unittest.mock import patch
from workbench_net import assess, encode, frame, query, read_frame, request, MAX_FRAME


class FakeSocket:
    def __init__(self, data):
        self.data = data
    def __enter__(self):
        return self
    def __exit__(self, *args):
        return False
    def settimeout(self, value):
        pass
    def sendall(self, value):
        self.sent = value
    def recv(self, size):
        size = min(size, 3)
        part, self.data = self.data[:size], self.data[size:]
        return part


class NetApiTests(unittest.TestCase):
    def test_request_allowlist(self):
        self.assertEqual(request("status"), {"APIFunc": "IsWorkbenchRunning"})
        self.assertEqual(request("validate", "PC")["Configuration"], "PC")
        for action, config in [("delete", None), ("validate", "ALL"), ("status", "PC")]:
            with self.assertRaises(ValueError):
                request(action, config)

    def test_protocol(self):
        raw = encode(request("status"))
        self.assertEqual(raw[:4], struct.pack("<i", 1))
        self.assertIn(frame("JsonRPC"), raw)
        self.assertIn(b"IsWorkbenchRunning", raw)

    def test_fragmented_response(self):
        reply = {"Success": True, "Errors": [], "Warnings": []}
        sock = FakeSocket(frame("Ok") + frame(json.dumps(reply)))
        with patch("workbench_net.socket.create_connection", return_value=sock) as connect:
            self.assertEqual(query("validate", "PC"), reply)
            self.assertEqual(connect.call_args.args[0], ("127.0.0.1", 5775))

    def test_bad_frames(self):
        for raw in [struct.pack("<i", -1), struct.pack("<i", MAX_FRAME + 1), frame("abc")[:-1]]:
            with self.assertRaises(ValueError):
                read_frame(FakeSocket(raw), time.monotonic() + 1)

    def test_bad_json_and_status(self):
        for status, raw in [("Error", "{}"), ("Ok", '{"Success":true,"Success":false}'), ("Ok", '{"x":NaN}')]:
            with patch("workbench_net.socket.create_connection", return_value=FakeSocket(frame(status) + frame(raw))):
                with self.assertRaises(ValueError):
                    query("status")

    def test_fail_closed(self):
        for reply in [None, {}, {"Success": "true", "Errors": [], "Warnings": []},
                      {"Success": True, "Errors": []}]:
            self.assertEqual(assess("validate", reply)["status"], "unconfirmed")
        self.assertEqual(assess("validate", {"Success": True, "Errors": [{}], "Warnings": []})["status"], "validation_failed")
        self.assertEqual(assess("validate", {"Success": False, "Errors": [], "Warnings": []})["status"], "validation_failed")

    def test_success_is_not_release_proof(self):
        result = assess("validate", {"Success": True, "Errors": [], "Warnings": [{}]})
        self.assertEqual(result["status"], "native_validation_reported_success")
        self.assertEqual(result["warning_count"], 1)
        self.assertFalse(result["project_identity_verified"])
        self.assertFalse(result["release_ready"])

    def test_status(self):
        self.assertEqual(assess("status", {"IsRunning": True, "ScriptsCompiled": False})["status"], "running")
        self.assertEqual(assess("status", {"IsRunning": 1, "ScriptsCompiled": True})["status"], "unconfirmed")


if __name__ == "__main__":
    unittest.main()
