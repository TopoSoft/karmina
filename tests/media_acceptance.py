"""Real browser acceptance of local footage import, edit, export and playback."""
import subprocess
import tempfile
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright, expect
from karmina.server import make_server


def main():
    with tempfile.TemporaryDirectory() as temporary:
        clip = Path(temporary) / 'own-footage.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'testsrc2=s=160x90:r=24:d=2',
                        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', str(clip)], check=True)
        server = make_server(Path(temporary) / 'studio.sqlite3', 0)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch()
                page = browser.new_page(viewport={'width': 1440, 'height': 1000})
                errors = []
                page.on('pageerror', lambda e: errors.append(str(e)))
                page.goto(f'http://127.0.0.1:{server.server_port}/studio')
                page.locator('#language').select_option('en')
                page.locator('[name=title]').fill('Real assembled film')
                page.locator('[name=brief]').fill('Original test footage with no model calls.')
                page.locator('#project-form button[type=submit]').click()
                expect(page.locator('#media-upload')).to_be_visible(timeout=1500)
                page.locator('#media-file').set_input_files(str(clip))
                page.locator('#media-rights').check()
                page.locator('#media-upload button').click()
                expect(page.locator('.media-asset')).to_have_count(1)
                page.locator('.media-asset button').click()
                page.locator('.cut-duration').fill('0.5')
                pending = []
                page.route('**/api/projects/*/cuts', lambda route: pending.append(route))
                page.locator('#cut-save').click()
                page.wait_for_function("document.querySelector('.cut-duration').disabled")
                expect(page.locator('.cut-duration')).to_be_disabled()
                assert pending
                pending[0].continue_()
                page.unroute('**/api/projects/*/cuts')
                expect(page.locator('#cut-revision')).to_contain_text('1')
                expect(page.locator('.cut-duration')).to_be_enabled()
                page.once('dialog', lambda d: d.accept())
                page.locator('#cut-render').click()
                expect(page.locator('.media-export a')).to_be_visible(timeout=30000)
                video = page.locator('.media-export video')
                video.evaluate('(v) => v.play()')
                page.wait_for_function("document.querySelector('.media-export video').readyState >= 2")
                assert video.evaluate('(v) => v.videoWidth') == 1280
                page.reload()
                page.get_by_role('button', name='Real assembled film', exact=True).click()
                expect(page.locator('.media-asset')).to_have_count(1)
                expect(page.locator('.cut-entry')).to_have_count(1)
                # Synthetic queued status isolates polling from render timing. Existing output remains real.
                def queued_status(route):
                    response = route.fetch()
                    state = response.json()
                    state['exports'].append({'id': 'poll-probe', 'cut_revision': 2, 'status': 'queued'})
                    route.fulfill(response=response, json=state)
                page.route('**/api/projects/*/media', queued_status)
                page.locator('#media-refresh').click()
                expect(page.locator('.media-export')).to_have_count(2)
                page.evaluate("window.savedVideo = document.querySelector('.media-export video'); window.savedInput = document.querySelector('.cut-duration'); savedInput.focus()")
                page.wait_for_timeout(2200)
                assert page.evaluate("savedVideo === document.querySelector('.media-export video') && savedInput === document.querySelector('.cut-duration') && document.activeElement === savedInput")
                page.unroute('**/api/projects/*/media')
                for lang in ['en', 'lv', 'ru']:
                    page.locator('#language').select_option(lang)
                    for width in [320, 390, 768, 1440]:
                        page.set_viewport_size({'width': width, 'height': 1000})
                        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (lang, width)
                assert not errors, errors
                browser.close()
                print('PASS real browser: upload, rights, trim, save cut, render MP4, decode/playback, reload persistence, EN/LV/RU, 320/390/768/1440px')
        finally:
            server.shutdown()
            server.server_close()
            thread.join()


if __name__ == '__main__':
    main()
