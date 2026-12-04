import http.client
import json
from pathlib import Path
import subprocess
import tempfile
import threading
import time
import unittest

from karmina.server import make_server


class MediaHttpTests(unittest.TestCase):
    def test_real_upload_cut_render_range_and_origin_guard(self):
        with tempfile.TemporaryDirectory() as temporary:
            clip = Path(temporary) / 'source.mp4'
            subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'color=c=blue:s=160x90:r=24:d=1',
                            '-c:v', 'libx264', '-pix_fmt', 'yuv420p', str(clip)], check=True)
            server = make_server(Path(temporary) / 'studio.sqlite3', 0)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            def request(method, path, body=None, headers=None):
                conn = http.client.HTTPConnection('127.0.0.1', server.server_port, timeout=30)
                conn.request(method, path, body, headers or {})
                response = conn.getresponse()
                result = response.status, response.read(), dict(response.getheaders())
                conn.close()
                return result
            def post(path, value):
                return request('POST', path, json.dumps(value), {'Content-Type': 'application/json'})
            try:
                _, raw, _ = post('/api/projects', {'title': 'HTTP film', 'brief': 'Own test footage', 'mode': 'animation', 'language': 'en'})
                project = json.loads(raw)
                base = '/api/projects/' + project['id']
                self.assertEqual(request('GET', base + '/media')[0], 200)
                headers = {'Content-Type': 'application/octet-stream', 'X-File-Name': 'source.mp4', 'X-Rights-Confirmed': 'yes'}
                self.assertEqual(request('POST', base + '/assets', clip.read_bytes(), {**headers, 'Origin': 'https://evil.example'})[0], 403)
                self.assertEqual(request('POST', base + '/assets', clip.read_bytes(), {**headers, 'X-Rights-Confirmed': 'no'})[0], 400)
                status, raw, _ = request('POST', base + '/assets', clip.read_bytes(), headers)
                self.assertEqual(status, 201, raw)
                asset = json.loads(raw)
                file_url = base + '/assets/' + asset['id'] + '/file'
                status, body, response_headers = request('GET', file_url, headers={'Range': 'bytes=0-15'})
                self.assertEqual(status, 206)
                self.assertEqual(body, clip.read_bytes()[:16])
                self.assertEqual(response_headers['Cache-Control'], 'no-store')
                self.assertEqual(request('GET', file_url, headers={'Range': 'bytes=99999999-'})[0], 416)
                self.assertEqual(request('GET', base + '/assets/missing/file')[0], 404)
                self.assertEqual(request('GET', '/media/source.mp4')[0], 404)
                _, raw, _ = post(base + '/cuts', {'version': 0, 'entries': [{'asset_id': asset['id'], 'start': 0, 'duration': .5}]})
                cut = json.loads(raw)
                status, raw, _ = post(base + '/renders', {'cut_id': cut['id']})
                self.assertEqual(status, 202, raw)
                job = json.loads(raw)
                end = time.monotonic() + 30
                while time.monotonic() < end:
                    state = json.loads(request('GET', base + '/media')[1])
                    if state['exports'][0]['status'] in ('succeeded', 'failed'):
                        break
                    time.sleep(.05)
                self.assertEqual(state['exports'][0]['status'], 'succeeded', state)
                status, video, response_headers = request('GET', base + '/exports/' + job['id'] + '/file')
                self.assertEqual(status, 200)
                self.assertEqual(response_headers['Content-Type'], 'video/mp4')
                self.assertEqual(video[4:8], b'ftyp')
                self.assertEqual(post(base + '/cuts', {'version': 1, 'entries': [], 'tenant_id': 'other'})[0], 400)
            finally:
                server.shutdown()
                server.server_close()
                thread.join()


if __name__ == '__main__':
    unittest.main()
