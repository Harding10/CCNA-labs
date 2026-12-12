"""API REST pédagogique en mémoire, strictement limitée à localhost."""

import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen


INITIAL = {
    "sw-01": {
        "id": "sw-01",
        "nom": "Commutateur de laboratoire",
        "etat": "actif",
    }
}
DEVICES = {}


class APIHandler(BaseHTTPRequestHandler):
    def log_message(self, _format, *args):
        pass

    def send_json(self, status, data=None):
        body = b"" if data is None else json.dumps(data).encode("utf-8")
        self.send_response(status)
        if data is not None:
            self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if body:
            self.wfile.write(body)

    def read_json(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > 16_384:
                raise ValueError("taille JSON invalide")
            value = json.loads(self.rfile.read(length))
            if not isinstance(value, dict):
                raise ValueError("un objet JSON est requis")
            return value
        except (ValueError, json.JSONDecodeError):
            return None

    def handle_api(self, method):
        parts = self.path.strip("/").split("/")
        if parts[:2] != ["api", "devices"] or len(parts) not in (2, 3):
            self.send_json(404, {"erreur": "ressource absente"})
            return
        device_id = parts[2] if len(parts) == 3 else None

        if method == "GET":
            if device_id is None:
                self.send_json(200, list(DEVICES.values()))
            elif device_id in DEVICES:
                self.send_json(200, DEVICES[device_id])
            else:
                self.send_json(404, {"erreur": "équipement absent"})
            return

        if method == "POST" and device_id is None:
            item = self.read_json()
            if item is None or not isinstance(item.get("id"), str):
                self.send_json(400, {"erreur": "objet JSON avec id requis"})
            elif item["id"] in DEVICES:
                self.send_json(400, {"erreur": "id déjà utilisé"})
            else:
                DEVICES[item["id"]] = item
                self.send_json(201, item)
            return

        if method in ("PUT", "PATCH") and device_id is not None:
            item = self.read_json()
            if item is None or device_id not in DEVICES:
                self.send_json(400 if item is None else 404,
                               {"erreur": "JSON invalide" if item is None
                                else "équipement absent"})
            elif method == "PUT" and item.get("id", device_id) != device_id:
                self.send_json(400, {"erreur": "id incohérent"})
            elif method == "PUT":
                item["id"] = device_id
                DEVICES[device_id] = item
                self.send_json(200, item)
            else:
                DEVICES[device_id].update(item)
                self.send_json(200, DEVICES[device_id])
            return

        if method == "DELETE" and device_id is not None:
            if device_id not in DEVICES:
                self.send_json(404, {"erreur": "équipement absent"})
            else:
                del DEVICES[device_id]
                self.send_json(204)
            return
        self.send_json(404, {"erreur": "route absente"})

    def do_GET(self):
        self.handle_api("GET")

    def do_POST(self):
        self.handle_api("POST")

    def do_PUT(self):
        self.handle_api("PUT")

    def do_PATCH(self):
        self.handle_api("PATCH")

    def do_DELETE(self):
        self.handle_api("DELETE")


def request(base, method, path, payload=None):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    req = Request(base + path, data=data, method=method)
    if data is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urlopen(req, timeout=3) as response:
            body = response.read()
            return response.status, json.loads(body) if body else None
    except HTTPError as error:
        with error:
            body = error.read()
        return error.code, json.loads(body) if body else None


class APITests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), APIHandler)
        cls.thread = threading.Thread(target=cls.server.serve_forever,
                                      daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=3)

    def setUp(self):
        DEVICES.clear()
        DEVICES.update({key: value.copy() for key, value in INITIAL.items()})

    def test_get_et_404(self):
        status, collection = request(self.base, "GET", "/api/devices")
        self.assertEqual(status, 200)
        self.assertEqual(collection[0]["id"], "sw-01")
        self.assertEqual(request(self.base, "GET", "/api/devices/absent")[0],
                         404)

    def test_post_put_patch_delete(self):
        status, created = request(
            self.base, "POST", "/api/devices",
            {"id": "sw-02", "nom": "SW2", "etat": "actif"},
        )
        self.assertEqual(status, 201)
        self.assertEqual(created["id"], "sw-02")

        status, replaced = request(
            self.base, "PUT", "/api/devices/sw-02",
            {"nom": "SW2 renommé", "etat": "actif"},
        )
        self.assertEqual(status, 200)
        self.assertEqual(replaced["nom"], "SW2 renommé")

        status, updated = request(
            self.base, "PATCH", "/api/devices/sw-02",
            {"etat": "maintenance"},
        )
        self.assertEqual(status, 200)
        self.assertEqual(updated["etat"], "maintenance")
        self.assertEqual(updated["nom"], "SW2 renommé")

        self.assertEqual(request(
            self.base, "DELETE", "/api/devices/sw-02")[0], 204)
        self.assertEqual(request(
            self.base, "GET", "/api/devices/sw-02")[0], 404)

    def test_json_invalide(self):
        req = Request(
            self.base + "/api/devices",
            data=b'{"id":',
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with self.assertRaises(HTTPError) as raised:
            urlopen(req, timeout=3)
        self.assertEqual(raised.exception.code, 400)
        raised.exception.close()


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--serve", action="store_true")
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.serve:
        DEVICES.clear()
        DEVICES.update({key: value.copy() for key, value in INITIAL.items()})
        server = ThreadingHTTPServer(("127.0.0.1", 8765), APIHandler)
        print("API locale : http://127.0.0.1:8765/api/devices (Ctrl-C pour arrêter)")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            server.server_close()
    else:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(APITests)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        raise SystemExit(not result.wasSuccessful())


if __name__ == "__main__":
    main()
