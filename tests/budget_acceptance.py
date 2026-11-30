"""Real browser planning controls. No provider or payment requests exist."""
from pathlib import Path
import tempfile
import threading

from playwright.sync_api import sync_playwright, expect
from karmina.server import make_server


def main():
    with tempfile.TemporaryDirectory() as temporary:
        server = make_server(Path(temporary) / 'studio.sqlite3', 0)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch()
                context = browser.new_context(viewport={'width': 1440, 'height': 1000})
                page = context.new_page()
                errors = []
                page.on('pageerror', lambda error: errors.append(str(error)))
                url = f'http://127.0.0.1:{server.server_port}/studio'
                page.goto(url)
                page.locator('#language').select_option('en')
                page.locator('[name=title]').fill('Budget acceptance')
                page.locator('[name=brief]').fill('No paid calls. Planning controls only.')
                page.locator('#project-form button[type=submit]').click()
                expect(page.locator('#budget-limit')).to_be_enabled()
                page.locator('#budget-limit').fill('12.34')
                page.locator('#budget-form button').click()
                expect(page.locator('#budget-status')).to_contain_text('0')
                page.locator('#budget-confirm').check()
                pending = []
                page.route('**/api/projects/*/budget', lambda route: pending.append(route) if route.request.method == 'POST' else route.continue_())
                page.locator('#budget-form button').click()
                expect(page.locator('#budget-limit')).to_be_disabled()
                assert pending
                pending[0].continue_()
                page.unroute('**/api/projects/*/budget')
                expect(page.locator('#budget-status')).to_contain_text('Planning ceiling saved')
                expect(page.locator('#budget-history p')).to_have_count(1)
                expect(page.locator('#budget-available')).to_contain_text('12.34')
                expect(page.locator('#budget-confirm')).not_to_be_checked()

                second = context.new_page()
                second.goto(url)
                second.get_by_role('button', name='Budget acceptance', exact=True).click()
                expect(second.locator('#budget-limit')).to_have_value('12.34')
                second.locator('#budget-limit').fill('20.00')
                second.locator('#budget-confirm').check()
                second.locator('#budget-form button').click()
                expect(second.locator('#budget-status')).to_contain_text('2')
                page.locator('#budget-limit').fill('15.00')
                page.locator('#budget-confirm').check()
                page.locator('#budget-form button').click()
                expect(page.locator('#error')).to_be_visible()
                expect(page.locator('#budget-limit')).to_have_value('15.00')
                page.once('dialog', lambda dialog: dialog.dismiss())
                page.locator('#budget-reload').click()
                expect(page.locator('#budget-limit')).to_have_value('15.00')
                page.once('dialog', lambda dialog: dialog.accept())
                page.locator('#budget-reload').click()
                expect(page.locator('#budget-limit')).to_have_value('20.00')
                expect(page.locator('#error')).to_be_hidden()
                expect(page.locator('#budget-history p')).to_have_count(2)
                page.reload()
                page.get_by_role('button', name='Budget acceptance', exact=True).click()
                expect(page.locator('#budget-limit')).to_have_value('20.00')
                page.locator('#budget-limit').fill('20.000001')
                page.locator('#budget-confirm').check()
                page.locator('#budget-form button').click()
                expect(page.locator('#budget-status')).to_contain_text('3')
                page.locator('#budget-reload').click()
                expect(page.locator('#budget-limit')).to_have_value('20.000001')
                for lang in ['en', 'lv', 'ru']:
                    page.locator('#language').select_option(lang)
                    for width in [320, 390, 768, 1440]:
                        page.set_viewport_size({'width': width, 'height': 1000})
                        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (lang, width)
                config = context.request.get(url.replace('/studio', '/api/config')).json()
                assert not config['media_generation'] and not config['ohagent_available']
                assert not errors, errors
                browser.close()
                print('PASS budget browser: explicit confirmation, delayed save lock, persisted cents, two-tab conflict without lost edits, reload discard guard, audit history, EN/LV/RU, 320/390/768/1440px, no provider calls')
        finally:
            server.shutdown()
            server.server_close()
            thread.join()


if __name__ == '__main__':
    main()
