"""Local, provider-free media assembly. Not a public upload or SaaS boundary."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import threading
from uuid import UUID, uuid4

from .studio import StudioError, now

MAX_UPLOAD = 100 * 1024 * 1024
MAX_PROJECT = 1024 * 1024 * 1024
FORMATS = {'.mp4': ('mov', 'video/mp4'), '.png': ('png_pipe', 'image/png'),
           '.jpg': ('jpeg_pipe', 'image/jpeg'), '.jpeg': ('jpeg_pipe', 'image/jpeg')}


def run_media(arguments, timeout=30):
    """No shell, network protocols or arbitrary user options. Resource containment.

    This is NOT a complete hostile-decoder sandbox. Use trusted own files only.
    prlimit is required rather than silently dropping the resource limits.
    """
    if not shutil.which('prlimit') or not shutil.which(arguments[0]):
        raise StudioError('media_unavailable', 503)
    try:
        result = subprocess.run(['prlimit', '--as=2147483648', '--cpu=120',
                                 '--fsize=268435456', '--nofile=64', '--', *arguments],
                                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                stderr=subprocess.DEVNULL, timeout=timeout, check=True,
                                env={'PATH': os.defpath, 'HOME': '/nonexistent', 'LANG': 'C',
                                     'OPENBLAS_NUM_THREADS': '1', 'OMP_NUM_THREADS': '1'})
        return result.stdout
    except (subprocess.SubprocessError, OSError):
        raise StudioError('invalid_media') from None


def probe(path, suffix):
    result = json.loads(run_media(['ffprobe', '-v', 'error', '-threads', '1',
        '-max_alloc', '67108864', '-protocol_whitelist', 'file', '-f', FORMATS[suffix][0],
        '-show_entries', 'stream=codec_type,codec_name,width,height:format=duration',
        '-of', 'json', str(path)]))
    streams = result.get('streams', [])
    video = next((s for s in streams if s.get('codec_type') == 'video'), None)
    if not video or not 1 <= video.get('width', 0) <= 4096 or not 1 <= video.get('height', 0) <= 4096:
        raise StudioError('invalid_media')
    if len(streams) > 8:
        raise StudioError('invalid_media')
    kind = 'video' if suffix == '.mp4' else 'image'
    duration = float(result.get('format', {}).get('duration', 0))
    if kind == 'video' and (not math.isfinite(duration) or not 0 < duration <= 600):
        raise StudioError('invalid_media')
    return {'kind': kind, 'width': video['width'], 'height': video['height'],
            'duration': duration if kind == 'video' else None,
            'has_audio': any(s.get('codec_type') == 'audio' for s in streams)}


class MediaStudio:
    def __init__(self, studio):
        self.studio = studio
        self.root = Path(studio.path).resolve().parent / 'media'
        self.root.mkdir(mode=0o700, exist_ok=True)
        self.root.chmod(0o700)
        self.owner = (self.root / '.owner.lock').open('a')
        os.chmod(self.owner.name, 0o600)
        try:
            fcntl.flock(self.owner, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            self.owner.close()
            raise StudioError('media_busy', 409) from None
        self.work = threading.Lock()
        self.pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix='karmina-render')
        with closing(studio.connect()) as db, db:
            for table in ('media_assets', 'media_cuts', 'media_exports'):
                db.execute(f'CREATE TABLE IF NOT EXISTS {table} (tenant_id TEXT NOT NULL, project_id TEXT NOT NULL, id TEXT NOT NULL, data TEXT NOT NULL, PRIMARY KEY (tenant_id, project_id, id))')
            # Never silently rerun a possibly interrupted render after restart.
            for tenant, project, job_id, raw in db.execute('SELECT * FROM media_exports').fetchall():
                job = json.loads(raw)
                if job['status'] in ('queued', 'running'):
                    job.update(status='failed', error='render_interrupted')
                    self._update(db, tenant, project, job)
            # Exclusive ownership makes startup reconciliation safe from active workers.
            for tenant, project in db.execute('SELECT tenant_id, id FROM projects').fetchall():
                directory = self._directory(tenant, project)
                assets = self._records(db, 'media_assets', tenant, project)
                jobs = self._records(db, 'media_exports', tenant, project)
                keep = {a['id'] + a['suffix'] for a in assets}
                keep.update(j['id'] + '.mp4' for j in jobs if j['status'] == 'succeeded')
                for path in directory.iterdir():
                    if path.is_symlink():
                        continue
                    if path.is_dir() and path.name.startswith('render-'):
                        shutil.rmtree(path)
                    elif path.is_file() and path.name not in keep and path.suffix in FORMATS:
                        try:
                            owned = str(UUID(path.stem)) == path.stem
                        except ValueError:
                            owned = False
                        if owned:
                            path.unlink()

    def close(self):
        self.pool.shutdown(wait=True)
        if not self.owner.closed:
            fcntl.flock(self.owner, fcntl.LOCK_UN)
            self.owner.close()

    def _directory(self, tenant, project):
        key = hashlib.sha256(f'{tenant}\0{project}'.encode()).hexdigest()
        directory = self.root / key
        directory.mkdir(mode=0o700, exist_ok=True)
        return directory

    def _records(self, db, table, tenant, project):
        return [json.loads(row[0]) for row in db.execute(
            f'SELECT data FROM {table} WHERE tenant_id=? AND project_id=? ORDER BY rowid DESC', (tenant, project))]

    def _record(self, db, table, tenant, project, record_id):
        row = db.execute(f'SELECT data FROM {table} WHERE tenant_id=? AND project_id=? AND id=?',
                         (tenant, project, record_id)).fetchone()
        if not row:
            raise StudioError('not_found', 404)
        return json.loads(row[0])

    def state(self, tenant, project):
        self.studio.get(tenant, project)
        with closing(self.studio.connect()) as db:
            return {key: self._records(db, table, tenant, project) for key, table in
                    [('assets', 'media_assets'), ('cuts', 'media_cuts'), ('exports', 'media_exports')]}

    def upload(self, tenant, project, stream, length, name, rights):
        self.studio.get(tenant, project)
        if rights is not True:
            raise StudioError('rights_required')
        if (type(length) is not int or not 0 < length <= MAX_UPLOAD or
                not isinstance(name, str) or not name or len(name) > 160 or
                any(c in name for c in ('/', '\\', '\x00')) or any(ord(c) < 32 for c in name)):
            raise StudioError('invalid_input')
        suffix = Path(name).suffix.lower()
        if suffix not in FORMATS:
            raise StudioError('invalid_media')
        # Serializing imports and renders bounds disk and decoder concurrency.
        if not self.work.acquire(blocking=False):
            raise StudioError('media_busy', 409)
        target = None
        try:
            with closing(self.studio.connect()) as db:
                assets = self._records(db, 'media_assets', tenant, project)
            disk_size = sum(p.stat().st_size for p in self._directory(tenant, project).rglob('*') if p.is_file() and not p.is_symlink())
            if len(assets) >= 50 or disk_size + length > MAX_PROJECT:
                raise StudioError('storage_limit', 413)
            asset_id = str(uuid4())
            target = self._directory(tenant, project) / (asset_id + suffix)
            digest = hashlib.sha256()
            with target.open('xb') as output:
                target.chmod(0o600)
                remaining = length
                while remaining:
                    chunk = stream.read(min(1024 * 1024, remaining))
                    if not chunk:
                        raise StudioError('invalid_media')
                    remaining -= len(chunk)
                    digest.update(chunk)
                    output.write(chunk)
            with target.open('rb') as source:
                magic = source.read(16)
            valid = ((suffix == '.mp4' and magic[4:8] == b'ftyp') or
                     (suffix == '.png' and magic.startswith(b'\x89PNG\r\n\x1a\n')) or
                     (suffix in ('.jpg', '.jpeg') and magic.startswith(b'\xff\xd8\xff')))
            if not valid:
                raise StudioError('invalid_media')
            metadata = probe(target, suffix)
            asset = {'id': asset_id, 'name': name, 'suffix': suffix, 'size': length,
                     'sha256': digest.hexdigest(), 'rights_confirmed': True,
                     'created_at': now(), **metadata}
            with closing(self.studio.connect()) as db, db:
                db.execute('INSERT INTO media_assets VALUES (?, ?, ?, ?)',
                           (tenant, project, asset_id, json.dumps(asset)))
            target = None
            return asset
        finally:
            if target is not None:
                target.unlink(missing_ok=True)
            self.work.release()

    def save_cut(self, tenant, project, version, entries):
        self.studio.get(tenant, project)
        if type(version) is not int or version < 0 or not isinstance(entries, list) or not 1 <= len(entries) <= 20:
            raise StudioError('invalid_input')
        with closing(self.studio.connect()) as db, db:
            db.execute('BEGIN IMMEDIATE')
            cuts = self._records(db, 'media_cuts', tenant, project)
            if version != (cuts[0]['revision'] if cuts else 0):
                raise StudioError('version_conflict', 409)
            normalized = []
            for entry in entries:
                if not isinstance(entry, dict) or set(entry) != {'asset_id', 'start', 'duration'} or not isinstance(entry['asset_id'], str):
                    raise StudioError('invalid_input')
                asset = self._record(db, 'media_assets', tenant, project, entry['asset_id'])
                start, duration = entry['start'], entry['duration']
                if any(type(n) not in (int, float) or not math.isfinite(n) for n in (start, duration)):
                    raise StudioError('invalid_input')
                if start < 0 or not .25 <= duration <= 30 or (asset['kind'] == 'video' and start + duration > asset['duration'] + .01) or (asset['kind'] == 'image' and start != 0):
                    raise StudioError('invalid_input')
                normalized.append({'asset_id': asset['id'], 'start': start, 'duration': duration})
            total = sum(e['duration'] for e in normalized)
            if total > 120:
                raise StudioError('invalid_input')
            cut = {'id': str(uuid4()), 'revision': version + 1, 'entries': normalized,
                   'duration': total, 'created_at': now(), 'format': '720p24', 'provider_calls': 0}
            db.execute('INSERT INTO media_cuts VALUES (?, ?, ?, ?)', (tenant, project, cut['id'], json.dumps(cut)))
        return cut

    def render(self, tenant, project, cut_id):
        self.studio.get(tenant, project)
        with closing(self.studio.connect()) as db, db:
            db.execute('BEGIN IMMEDIATE')
            cut = self._record(db, 'media_cuts', tenant, project, cut_id)
            jobs = self._records(db, 'media_exports', tenant, project)
            previous = next((j for j in jobs if j['cut_id'] == cut_id), None)
            if previous:
                return previous
            if len(jobs) >= 20:
                raise StudioError('storage_limit', 413)
            if any(j['status'] in ('queued', 'running') for row in db.execute('SELECT data FROM media_exports') for j in [json.loads(row[0])]):
                raise StudioError('media_busy', 409)
            job = {'id': str(uuid4()), 'cut_id': cut_id, 'cut_revision': cut['revision'],
                   'status': 'queued', 'provider_calls': 0, 'created_at': now()}
            db.execute('INSERT INTO media_exports VALUES (?, ?, ?, ?)', (tenant, project, job['id'], json.dumps(job)))
        self.pool.submit(self._render, tenant, project, cut, job.copy())
        return job

    def _update(self, db, tenant, project, job):
        db.execute('UPDATE media_exports SET data=? WHERE tenant_id=? AND project_id=? AND id=?',
                   (json.dumps(job), tenant, project, job['id']))

    def _render(self, tenant, project, cut, job):
        output = self._directory(tenant, project) / (job['id'] + '.mp4')
        try:
            with self.work:
                job['status'] = 'running'
                with closing(self.studio.connect()) as db, db:
                    self._update(db, tenant, project, job)
                with tempfile.TemporaryDirectory(prefix='render-', dir=self._directory(tenant, project)) as temporary:
                    work = Path(temporary)
                    for i, entry in enumerate(cut['entries']):
                        with closing(self.studio.connect()) as db:
                            asset = self._record(db, 'media_assets', tenant, project, entry['asset_id'])
                        source = self._directory(tenant, project) / (asset['id'] + asset['suffix'])
                        command = ['ffmpeg', '-v', 'error', '-nostdin', '-threads', '1', '-filter_threads', '1',
                                   '-max_alloc', '67108864', '-protocol_whitelist', 'file', '-f', FORMATS[asset['suffix']][0]]
                        if asset['kind'] == 'image':
                            command += ['-loop', '1', '-framerate', '24']
                        else:
                            command += ['-ss', str(entry['start'])]
                        command += ['-i', str(source)]
                        command += ['-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo']
                        if asset['has_audio']:
                            command += ['-filter_complex', '[1:a][0:a]amix=inputs=2:duration=first:normalize=0[audio]']
                        command += ['-map', '0:v:0', '-map', '[audio]' if asset['has_audio'] else '1:a:0',
                                    '-t', str(entry['duration']), '-vf',
                                    'scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=24',
                                    '-c:v', 'libx264', '-threads', '1', '-preset', 'ultrafast', '-crf', '23',
                                    '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-ar', '48000', '-ac', '2',
                                    '-map_metadata', '-1', '-map_chapters', '-1', '-movflags', '+faststart',
                                    str(work / f'{i}.mp4')]
                        run_media(command, 120)
                    listing = work / 'clips.txt'
                    listing.write_text(''.join(f"file '{i}.mp4'\n" for i in range(len(cut['entries']))))
                    run_media(['ffmpeg', '-v', 'error', '-nostdin', '-protocol_whitelist', 'file',
                               '-f', 'concat', '-safe', '1', '-i', str(listing), '-c', 'copy',
                               '-map_metadata', '-1', '-movflags', '+faststart', str(output)], 120)
                    output.chmod(0o600)
                    info = probe(output, '.mp4')
                    if not info['has_audio'] or abs(info['duration'] - cut['duration']) > .25 * len(cut['entries']):
                        raise StudioError('invalid_media')
                    job.update(status='succeeded', size=output.stat().st_size, duration=info['duration'], finished_at=now())
        except Exception:
            output.unlink(missing_ok=True)
            job.update(status='failed', error='render_failed', finished_at=now())
        with closing(self.studio.connect()) as db, db:
            self._update(db, tenant, project, job)

    def file(self, tenant, project, collection, record_id):
        self.studio.get(tenant, project)
        if collection not in ('assets', 'exports'):
            raise StudioError('not_found', 404)
        with closing(self.studio.connect()) as db:
            record = self._record(db, 'media_' + collection, tenant, project, record_id)
        if collection == 'exports' and record['status'] != 'succeeded':
            raise StudioError('not_found', 404)
        suffix = record['suffix'] if collection == 'assets' else '.mp4'
        path = self._directory(tenant, project) / (record['id'] + suffix)
        if not path.is_file():
            raise StudioError('not_found', 404)
        return path, FORMATS[suffix][1]
