"""End-to-end checks against a local HTTP server or the published Pages URL."""

import argparse
import struct
import tempfile
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", nargs="?", default="http://127.0.0.1:4187/")
    parser.add_argument(
        "--browser", choices=["chromium", "chrome", "webkit"], default="chromium"
    )
    args = parser.parse_args()
    errors = []

    with sync_playwright() as driver:
        if args.browser == "chrome":
            browser = driver.chromium.launch(channel="chrome", headless=True)
        else:
            browser = getattr(driver, args.browser).launch(headless=True)
        context = browser.new_context(
            locale="zh-CN", timezone_id="Asia/Shanghai", viewport={"width": 1440, "height": 900}
        )
        page = context.new_page()
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on(
            "response", lambda r: errors.append((r.status, r.url)) if r.status >= 400 else None
        )
        page.set_default_timeout(15000)
        page.goto(args.url, wait_until="networkidle", timeout=60000)
        expect(page.locator(".author")).to_contain_text("愿你如旧(黄躍华)")
        assert page.evaluate("document.fonts.check('48px Vibes', 'Merry Christmas')")
        assert page.evaluate("[...document.images].every(img=>img.naturalWidth>0)")
        for size in [(1440, 900), (1024, 768), (820, 1180), (375, 667), (320, 568), (844, 390)]:
            w, h = size
            page.set_viewport_size({"width": w, "height": h})
            assert page.evaluate("document.body.scrollWidth<=innerWidth"), size
            for selector in [
                ".author",
                "#wish",
                "#write",
                "#gift",
                ".countdown",
                "#prev",
                "#next",
            ]:
                box = page.locator(selector).bounding_box()
                assert box and min(box["x"], box["y"]) >= 0, (size, selector, box)
                assert box["x"] + box["width"] <= w + 1 and box["y"] + box["height"] <= h + 1, (
                    size,
                    selector,
                    box,
                )
        page.set_viewport_size({"width": 1366, "height": 768})
        print("PASS: layout, assets and credit")
        # Test the holiday itself, the last second of Christmas Eve, and the new cycle.
        for date, expected in [
            ("2026-12-24T23:59:59", "00:00:00:01"),
            ("2026-12-25T19:05:00", "today"),
            ("2026-12-26T00:00:00", "364:00:00:00"),
        ]:
            actual = page.evaluate(
                """date=>{
                countdown(new Date(date));
                return document.querySelector('#clock').hidden ? 'today' :
                  [...document.querySelectorAll('#clock b')].map(e=>e.textContent).join(':');
            }""",
                date,
            )
            assert expected == actual, (expected, actual)
        # Autoplay may be blocked. The first non-music click should always leave it playing.
        page.click(".author")
        page.wait_for_function(
            "() => { const a = document.querySelector('#musicBox'); return !a.paused && a.currentTime > 0 }"
        )
        expect(page.locator("#music")).to_have_attribute("aria-pressed", "true")
        page.click("#music")
        expect(page.locator("#music")).to_have_attribute("aria-pressed", "false")
        page.click("#snow")
        assert page.locator("#musicBox").evaluate("audio=>audio.paused && audio.loop")
        page.click("#music")
        expect(page.locator("#music")).to_have_attribute("aria-pressed", "true")
        page.click("#music")
        expect(page.locator("#snow")).to_have_attribute("aria-pressed", "false")
        page.click("#next")
        expect(page.locator("#themeName")).to_have_text("冰雪晴蓝")
        page.click("#prev")
        page.click("#prev")
        expect(page.locator("#themeName")).to_have_text("玫瑰暮雪")
        print("PASS: countdown, sound, snow and color controls")
        page.click("#treeTouch")
        page.fill("textarea", "    ")
        page.click("form .primary")
        expect(page.locator("#dialog")).to_be_visible()
        wish = "愿每一场雪，都能和你一起看。"
        page.fill("textarea", wish)
        page.click("form .primary")
        expect(page.locator("#dialog")).not_to_be_visible()
        page.reload(wait_until="networkidle", timeout=60000)
        expect(page.locator("#themeName")).to_have_text("玫瑰暮雪")
        expect(page.locator("#snow")).to_have_attribute("aria-pressed", "false")
        page.click("#wish")
        page.click("#historyBtn")
        expect(page.locator(".saved")).to_contain_text(wish)
        page.click(".saved button")
        page.click(".saved .confirm")
        expect(page.locator("#historyBtn")).not_to_be_visible()
        page.keyboard.press("Escape")
        print("PASS: wish persistence, validation and removal")
        page.click("#gift")
        page.click("#openGift")
        old = page.inner_text(".quote")
        page.click("#moreGift")
        assert page.inner_text(".quote") != old
        page.click("#sendGift")
        before = page.input_value("[name=greeting]")
        page.click(".shuffle")
        assert before != page.input_value("[name=greeting]")
        message = "冬日快乐！\n愿你岁岁平安。🌟"
        page.fill("[name=dear]", "小朋友")
        page.fill("[name=greeting]", message)
        page.fill("[name=signed]", "圣诞树下的朋友")
        page.click("form .primary")
        expect(page.locator(".postcard img")).to_be_visible(timeout=30000)
        with tempfile.TemporaryDirectory() as directory:
            with page.expect_download(timeout=20000) as download:
                page.click("#save")
            output = Path(directory) / "test.png"
            download.value.save_as(output)
            with output.open("rb") as image:
                assert image.read(8) == b"\x89PNG\r\n\x1a\n"
                image.seek(16)
                assert struct.unpack(">II", image.read(8)) == (1080, 1620)
        # Only intercept this page's write in the isolated test browser. Never read a device clipboard.
        page.evaluate("""Object.defineProperty(navigator, 'clipboard', {value:{
            writeText: async text => { window.sent = text; }
        }})""")
        page.click("#copy")
        link = page.evaluate("window.sent")
        assert link.startswith(page.url.split("#")[0] + "#card=")
        page.click(".revise")
        assert page.input_value("textarea") == message
        page.click(".close")
        print("PASS: gift, card editor, PNG dimensions and link")
        visitor = browser.new_page(
            viewport={"width": 390, "height": 844},
            is_mobile=True,
            has_touch=True,
            reduced_motion="reduce",
            locale="zh-CN",
        )
        visitor.on("pageerror", lambda e: errors.append(str(e)))
        visitor.goto(link, wait_until="networkidle", timeout=60000)
        expect(visitor.locator(".postcard img")).to_be_visible(timeout=30000)
        assert message in visitor.locator(".postcard img").get_attribute("alt")
        expect(visitor.locator("#themeName")).to_have_text("玫瑰暮雪")
        expect(visitor.locator("#snow")).to_have_attribute("aria-pressed", "false")
        visitor.tap(".close")
        expect(visitor.locator("#dialog")).not_to_be_visible()
        visitor.tap("#write")
        visitor.tap(".close")
        visitor.tap("#next")
        expect(visitor.locator("#themeName")).to_have_text("鎏金星夜")
        visitor.goto(args.url + "#card=invalid")
        expect(visitor.locator("#notice")).to_contain_text("不完整")
        assert not errors, errors
        print("PASS: mobile recipient, reduced motion and invalid link handling")
        browser.close()


if __name__ == "__main__":
    main()
