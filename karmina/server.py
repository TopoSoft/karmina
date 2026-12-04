"""Loopback-only development server. Not a production authentication boundary."""
import argparse
import json
import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

from .studio import AGENTS, Studio, StudioError
from .media import MediaStudio
from .budget import BudgetLedger

WEB = Path(__file__).parent / 'web'
LOCAL_TENANT = 'local-director'
STATIC_FILES = {
    '/': ('index.html', 'text/html; charset=utf-8'),
    '/studio': ('index.html', 'text/html; charset=utf-8'),
    '/app.js': ('app.js', 'text/javascript; charset=utf-8'),
    '/i18n.js': ('i18n.js', 'text/javascript; charset=utf-8'),
    '/experience-i18n.js': ('experience-i18n.js', 'text/javascript; charset=utf-8'),
    '/budget.js': ('budget.js', 'text/javascript; charset=utf-8'),
    '/budget-i18n.js': ('budget-i18n.js', 'text/javascript; charset=utf-8'),
    '/media.js': ('media.js', 'text/javascript; charset=utf-8'),
    '/media-i18n.js': ('media-i18n.js', 'text/javascript; charset=utf-8'),
    '/style.css': ('style.css', 'text/css; charset=utf-8'),
    '/media.css': ('media.css', 'text/css; charset=utf-8'),
    '/assets/crew.png': ('assets/crew.png', 'image/png'),
    '/assets/cinema.png': ('assets/cinema.png', 'image/png'),
    '/assets/manrope.ttf': ('assets/manrope.ttf', 'font/ttf'),
    '/assets/unbounded.ttf': ('assets/unbounded.ttf', 'font/ttf'),
    '/assets/manrope-OFL.txt': ('assets/manrope-OFL.txt', 'text/plain; charset=utf-8'),
    '/assets/unbounded-OFL.txt': ('assets/unbounded-OFL.txt', 'text/plain; charset=utf-8'),
}


def make_server(path, port=8787):
    studio = Studio(path)
    budget = BudgetLedger(studio)
    media = MediaStudio(studio)

    class Handler(BaseHTTPRequestHandler):
        def setup(self):
            super().setup()
            self.connection.settimeout(30)

        def log_message(self, *_args):
            pass

        def send(self, status, body, content_type='application/json; charset=utf-8'):
            if not isinstance(body, bytes):
                body = json.dumps(body, ensure_ascii=False).encode()
            self.send_response(status)
            self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('Content-Security-Policy', "default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'")
            self.end_headers()
            self.wfile.write(body)

        def guard(self):
            host = f'127.0.0.1:{self.server.server_port}'
            if self.headers.get('Host') != host:
                raise StudioError('forbidden', 403)
            origin = self.headers.get('Origin')
            if origin and origin != f'http://{host}':
                raise StudioError('forbidden', 403)
            if self.headers.get('Sec-Fetch-Site') == 'cross-site':
                raise StudioError('forbidden', 403)

        def body(self):
            if self.headers.get('Content-Type', '').split(';')[0] != 'application/json':
                raise StudioError('invalid_input', 415)
            try:
                length = int(self.headers.get('Content-Length', '0'))
                if not 0 < length <= 100000:
                    raise StudioError('invalid_input', 413)
                result = json.loads(self.rfile.read(length))
            except (ValueError, UnicodeError):
                raise StudioError('invalid_input') from None
            if not isinstance(result, dict):
                raise StudioError('invalid_input')
            return result

        def media_file(self, path, kind):
            size = path.stat().st_size
            start, end, status = 0, size - 1, 200
            requested = self.headers.get('Range')
            if requested:
                match = re.fullmatch(r'bytes=(\d+)-(\d*)', requested)
                if not match:
                    raise StudioError('invalid_input', 416)
                start = int(match[1])
                end = min(int(match[2]), end) if match[2] else end
                if not 0 <= start <= end < size:
                    raise StudioError('invalid_input', 416)
                status = 206
            self.send_response(status)
            self.send_header('Content-Type', kind)
            self.send_header('Content-Length', str(end - start + 1))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('Content-Security-Policy', "default-src 'none'; frame-ancestors 'none'")
            self.send_header('Accept-Ranges', 'bytes')
            if status == 206:
                self.send_header('Content-Range', f'bytes {start}-{end}/{size}')
            self.end_headers()
            try:
                with path.open('rb') as source:
                    source.seek(start)
                    remaining = end - start + 1
                    while remaining:
                        chunk = source.read(min(1024 * 1024, remaining))
                        if not chunk:
                            break
                        self.wfile.write(chunk)
                        remaining -= len(chunk)
            except (BrokenPipeError, ConnectionResetError):
                pass

        def dispatch(self):
            try:
                self.guard()
                path = urlsplit(self.path).path
                if self.command == 'GET' and path in STATIC_FILES:
                    name, kind = STATIC_FILES[path]
                    return self.send(200, (WEB / name).read_bytes(), kind)
                if self.command == 'GET' and path == '/api/config':
                    return self.send(200, {'agents': AGENTS, 'runtime': 'local_template', 'ohagent_available': False, 'authentication': 'loopback_single_user', 'media_generation': False, 'local_media_assembly': True})
                if path == '/api/projects':
                    if self.command == 'GET':
                        return self.send(200, {'projects': studio.list(LOCAL_TENANT)})
                    return self.send(201, studio.create(LOCAL_TENANT, self.body()))
                parts = path.strip('/').split('/')
                if len(parts) >= 3 and parts[:2] == ['api', 'projects']:
                    project_id = parts[2]
                    if len(parts) == 4 and parts[3] == 'budget':
                        if self.command == 'GET':
                            return self.send(200, budget.state(LOCAL_TENANT, project_id))
                        data = self.body()
                        if set(data) != {'version', 'limit_microusd', 'confirmed'}:
                            raise StudioError('invalid_input')
                        return self.send(200, budget.approve(LOCAL_TENANT, project_id, data['version'], data['limit_microusd'], data['confirmed']))
                    if self.command == 'GET' and len(parts) == 4 and parts[3] == 'media':
                        return self.send(200, media.state(LOCAL_TENANT, project_id))
                    if self.command == 'POST' and len(parts) == 4 and parts[3] == 'assets':
                        if self.headers.get('Content-Type') != 'application/octet-stream' or self.headers.get('Transfer-Encoding'):
                            raise StudioError('invalid_input', 415)
                        try:
                            length = int(self.headers.get('Content-Length', '0'))
                        except ValueError:
                            raise StudioError('invalid_input') from None
                        return self.send(201, media.upload(LOCAL_TENANT, project_id, self.rfile, length,
                            unquote(self.headers.get('X-File-Name', '')), self.headers.get('X-Rights-Confirmed') == 'yes'))
                    if self.command == 'POST' and len(parts) == 4 and parts[3] in ('cuts', 'renders'):
                        data = self.body()
                        if parts[3] == 'cuts' and set(data) == {'version', 'entries'}:
                            return self.send(201, media.save_cut(LOCAL_TENANT, project_id, data['version'], data['entries']))
                        if parts[3] == 'renders' and set(data) == {'cut_id'} and isinstance(data['cut_id'], str):
                            return self.send(202, media.render(LOCAL_TENANT, project_id, data['cut_id']))
                        raise StudioError('invalid_input')
                    if self.command == 'GET' and len(parts) == 6 and parts[3] in ('assets', 'exports') and parts[5] == 'file':
                        return self.media_file(*media.file(LOCAL_TENANT, project_id, parts[3], parts[4]))
                    if self.command == 'GET' and len(parts) == 3:
                        return self.send(200, studio.get(LOCAL_TENANT, project_id))
                    if self.command == 'GET' and len(parts) == 4 and parts[3] == 'export':
                        return self.send(200, studio.export(LOCAL_TENANT, project_id))
                    if self.command == 'POST' and len(parts) == 6 and parts[3] == 'steps':
                        data = self.body()
                        if set(data) - {'version', 'content', 'runtime'}:
                            raise StudioError('invalid_input')
                        if parts[5] == 'draft':
                            return self.send(200, studio.draft(LOCAL_TENANT, project_id, parts[4], data.get('version'), data.get('content'), data.get('runtime', 'local_template')))
                        if parts[5] == 'approve':
                            return self.send(200, studio.approve(LOCAL_TENANT, project_id, parts[4], data.get('version')))
                raise StudioError('not_found', 404)
            except StudioError as error:
                self.send(error.status, {'error': error.code})
            except Exception:
                self.send(500, {'error': 'internal_error'})

        do_GET = dispatch
        do_POST = dispatch

    class LocalServer(ThreadingHTTPServer):
        def server_close(self):
            super().server_close()
            media.close()

    server = LocalServer(('127.0.0.1', port), Handler)
    server.daemon_threads = True
    return server


def main():
    parser = argparse.ArgumentParser(description='Karmina local development studio')
    parser.add_argument('--port', type=int, default=8787)
    parser.add_argument('--database', default=os.environ.get('KARMINA_DATABASE', 'data/studio.sqlite3'))
    args = parser.parse_args()
    server = make_server(args.database, args.port)
    print(f'Karmina: http://127.0.0.1:{server.server_port} (local templates, no AI calls)', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == '__main__':
    main()
