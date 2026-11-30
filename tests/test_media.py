"""Real local media workflow, not provider mocks."""
import io
import json
import subprocess
import tempfile
import time
import unittest
from unittest.mock import patch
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
        cls.image = Path(cls.fixtures.name) / 'drawing.png'
        subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'color=c=green:s=160x90',
                        '-frames:v', '1', '-threads', '1', str(cls.image)], check=True)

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

    def test_short_source_audio_survives_later_trim(self):
        path = Path(self.tmp.name) / 'short-audio.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i',
                        'color=c=red:s=160x90:r=24:d=3', '-f', 'lavfi', '-i',
                        'sine=frequency=440:duration=0.3', '-c:v', 'libx264',
                        '-pix_fmt', 'yuv420p', '-c:a', 'aac', str(path)], check=True)
        content = path.read_bytes()
        asset = self.media.upload('alice', self.p['id'], io.BytesIO(content), len(content), 'short.mp4', True)
        cut = self.media.save_cut('alice', self.p['id'], 0, [
            {'asset_id': asset['id'], 'start': 1, 'duration': 1},
            {'asset_id': asset['id'], 'start': 0, 'duration': 1}])
        self.media.render('alice', self.p['id'], cut['id'])
        job = self.wait_for_job()
        self.assertEqual(job['status'], 'succeeded')
        output, _ = self.media.file('alice', self.p['id'], 'exports', job['id'])
        pcm = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(output),
              '-ss', '1.1', '-t', '0.1', '-vn', '-f', 's16le', '-ac', '1', '-ar', '8000', '-'])
        import array
        samples = array.array('h', pcm)
        self.assertTrue(samples)
        self.assertGreater(max(abs(s) for s in samples), 100)

    def test_restart_reconciles_owned_files_and_excludes_second_worker(self):
        asset = self.upload()
        directory = self.media._directory('alice', self.p['id'])
        from uuid import uuid4
        orphan = directory / (str(uuid4()) + '.mp4')
        orphan.write_bytes(b'partial')
        temporary = directory / 'render-abandoned'
        temporary.mkdir()
        (temporary / '0.mp4').write_bytes(b'partial')
        unrelated = directory / 'keep.txt'
        unrelated.write_text('not a generated asset')
        with self.assertRaisesRegex(StudioError, 'media_busy'):
            MediaStudio(self.studio)
        self.media.close()
        self.media = MediaStudio(self.studio)
        self.assertFalse(orphan.exists())
        self.assertFalse(temporary.exists())
        self.assertTrue(unrelated.exists())
        self.assertEqual(self.media.file('alice', self.p['id'], 'assets', asset['id'])[0].read_bytes(), self.payload)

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

    def wait_for_job(self):
        end = time.monotonic() + 30
        while time.monotonic() < end:
            job = self.media.state('alice', self.p['id'])['exports'][0]
            if job['status'] in ('succeeded', 'failed'):
                return job
            time.sleep(.05)
        self.fail('Render did not complete')

    def test_real_image_video_and_image_sequence(self):
        content = self.image.read_bytes()
        image = self.media.upload('alice', self.p['id'], io.BytesIO(content), len(content), 'drawing.png', True)
        clip = self.upload()
        entries = [{'asset_id': image['id'], 'start': 0, 'duration': .5},
                   {'asset_id': clip['id'], 'start': .25, 'duration': .5},
                   {'asset_id': image['id'], 'start': 0, 'duration': .5}]
        cut = self.media.save_cut('alice', self.p['id'], 0, entries)
        self.media.render('alice', self.p['id'], cut['id'])
        job = self.wait_for_job()
        self.assertEqual(job['status'], 'succeeded', job)
        output, _ = self.media.file('alice', self.p['id'], 'exports', job['id'])
        for seek, color in [(0.1, 'green'), (.7, 'red'), (1.2, 'green')]:
            frame = subprocess.check_output(['ffmpeg', '-v', 'error', '-ss', str(seek), '-i', str(output),
                                              '-frames:v', '1', '-vf', 'scale=1:1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
            self.assertGreater(frame[0] if color == 'red' else frame[1], 70)
            self.assertLess(frame[1] if color == 'red' else frame[0], 40)

    def test_decoder_failure_cleans_import_and_render_failure_preserves_cut(self):
        with patch('karmina.media.probe', side_effect=StudioError('invalid_media')):
            with self.assertRaises(StudioError):
                self.upload()
        self.assertEqual(self.media.state('alice', self.p['id'])['assets'], [])
        self.assertEqual(list(self.media.root.rglob('*.mp4')), [])
        asset = self.upload()
        cut = self.media.save_cut('alice', self.p['id'], 0, [{'asset_id': asset['id'], 'start': 0, 'duration': .5}])
        with patch('karmina.media.run_media', side_effect=StudioError('invalid_media')):
            self.media.render('alice', self.p['id'], cut['id'])
            job = self.wait_for_job()
        self.assertEqual(job['status'], 'failed')
        self.assertEqual(self.media.state('alice', self.p['id'])['cuts'][0], cut)
        with self.assertRaises(StudioError):
            self.media.file('alice', self.p['id'], 'exports', job['id'])


if __name__ == '__main__':
    unittest.main()
