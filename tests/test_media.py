"""Real local media workflow, not provider mocks."""
import io
import json
import shutil
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

from karmina.studio import Studio, StudioError
from karmina.media import MediaStudio


class MediaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixtures = tempfile.TemporaryDirectory()
        cls.clip = Path(cls.fixtures.name) / 'clip.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i',
                        'color=c=red:s=160x90:r=24:d=2', '-f', 'lavfi', '-i',
                        'sine=frequency=440:duration=2', '-c:v', 'libx264',
                        '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-shortest', str(cls.clip)], check=True)
        cls.payload = cls.clip.read_bytes()

    @classmethod
    def tearDownClass(cls):
        cls.fixtures.cleanup()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.studio = Studio(Path(self.tmp.name) / 'studio.sqlite3')
        self.p = self.studio.create('alice', {'title': 'Film', 'brief': 'Original test footage', 'mode': 'animation', 'language': 'en'})
        self.media = MediaStudio(self.studio)

    def tearDown(self):
        self.media.close()
        self.tmp.cleanup()

    def upload(self, **kw):
        return self.media.upload('alice', self.p['id'], io.BytesIO(self.payload), len(self.payload), 'clip.mp4', True, **kw)

    def test_upload_rights_signatures_scoping_and_no_public_paths(self):
        with self.assertRaisesRegex(StudioError, 'rights_required'):
            self.media.upload('alice', self.p['id'], io.BytesIO(self.payload), len(self.payload), 'clip.mp4', False)
        with self.assertRaisesRegex(StudioError, 'invalid_media'):
            self.media.upload('alice', self.p['id'], io.BytesIO(b'<script>'), 8, 'clip.mp4', True)
        with self.assertRaisesRegex(StudioError, 'invalid_input'):
            self.media.upload('alice', self.p['id'], io.BytesIO(self.payload), len(self.payload), '../../escape.mp4', True)
        a = self.upload()
        self.assertEqual(a['kind'], 'video')
        self.assertTrue(a['has_audio'])
        self.assertNotIn('path', a)
        self.assertEqual(len(self.media.state('alice', self.p['id'])['assets']), 1)
        with self.assertRaisesRegex(StudioError, 'not_found'):
            self.media.file('bob', self.p['id'], 'assets', a['id'])
        self.assertEqual(self.media.file('alice', self.p['id'], 'assets', a['id'])[0].read_bytes(), self.payload)

    def test_cut_revision_validation_and_immutable_export(self):
        a = self.upload()
        entry = {'asset_id': a['id'], 'start': 0.25, 'duration': 0.75}
        cut = self.media.save_cut('alice', self.p['id'], 0, [entry])
        self.assertEqual(cut['revision'], 1)
        for entries in [[{**entry, 'asset_id': 'foreign'}], [{**entry, 'start': -1}], [{**entry, 'duration': float('nan')}], [{**entry, 'duration': 10}], []]:
            with self.assertRaises(StudioError):
                self.media.save_cut('alice', self.p['id'], 1, entries)
        with self.assertRaisesRegex(StudioError, 'version_conflict'):
            self.media.save_cut('alice', self.p['id'], 0, [entry])
        job = self.media.render('alice', self.p['id'], cut['id'])
        self.assertEqual(job['id'], self.media.render('alice', self.p['id'], cut['id'])['id'])
        self.media.save_cut('alice', self.p['id'], 1, [{**entry, 'duration': 0.5}])
        end = time.monotonic() + 30
        while time.monotonic() < end:
            job = self.media.state('alice', self.p['id'])['exports'][0]
            if job['status'] in ('succeeded', 'failed'):
                break
            time.sleep(.05)
        self.assertEqual(job['status'], 'succeeded', job)
        self.assertEqual(job['cut_id'], cut['id'])
        self.assertEqual(job['provider_calls'], 0)
        output, mime = self.media.file('alice', self.p['id'], 'exports', job['id'])
        self.assertEqual(mime, 'video/mp4')
        result = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(output)]))
        self.assertAlmostEqual(float(result['format']['duration']), .75, delta=.15)
        self.assertTrue(any(s['codec_name'] == 'h264' for s in result['streams']))
        self.assertTrue(any(s['codec_name'] == 'aac' for s in result['streams']))
        subprocess.run(['ffmpeg', '-v', 'error', '-i', str(output), '-f', 'null', '-'], check=True)
        self.assertEqual(self.media.state('alice', self.p['id'])['cuts'][1]['entries'], [entry])

    def test_storage_limits_short_upload_and_foreign_assets(self):
        with self.assertRaisesRegex(StudioError, 'invalid_input'):
            self.media.upload('alice', self.p['id'], io.BytesIO(b'x'), 101 * 1024 * 1024, 'x.mp4', True)
        with self.assertRaisesRegex(StudioError, 'invalid_media'):
            self.media.upload('alice', self.p['id'], io.BytesIO(b'x'), 5, 'x.mp4', True)
        a = self.upload()
        other = self.studio.create('alice', {'title': 'Other', 'brief': 'Other film', 'mode': 'photorealistic', 'language': 'ru'})
        with self.assertRaisesRegex(StudioError, 'not_found'):
            self.media.save_cut('alice', other['id'], 0, [{'asset_id': a['id'], 'start': 0, 'duration': 1}])
        self.assertEqual(self.media.state('alice', self.p['id'])['cuts'], [])


if __name__ == '__main__':
    unittest.main()
