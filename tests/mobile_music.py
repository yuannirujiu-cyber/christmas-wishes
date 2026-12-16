"""Mobile audio: exercise open playback, policy rejection and a pending first attempt."""

import sys
from playwright.sync_api import sync_playwright, expect

url = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:4187/"
with sync_playwright() as pw:
    for policy in ["no-user-gesture-required", "document-user-activation-required", "pending"]:
        if policy == "pending":
            browser = pw.webkit.launch(headless=True)
            cases = [("prompt", 390, 844), ("page", 320, 568)]
        else:
            browser = pw.chromium.launch(
                channel="chrome", headless=True, args=["--autoplay-policy=" + policy]
            )
            cases = (
                [("auto", 390, 844)]
                if policy.startswith("no-")
                else [("page", 390, 844), ("button", 375, 667), ("prompt", 320, 568)]
            )
        for first, w, h in cases:
            page = browser.new_page(
                is_mobile=True,
                has_touch=True,
                viewport={"width": w, "height": h},
                locale="zh-CN",
            )
            if policy == "pending":
                # Reproduce a webview whose first play() promise never settles.
                page.add_init_script("""
                    const playMedia = HTMLMediaElement.prototype.play;
                    HTMLMediaElement.prototype.play = function() {
                        if(!window.tapped) return new Promise(()=>{});
                        return playMedia.call(this);
                    };
                    document.addEventListener('touchend',()=>{window.tapped=true;},true);
                    new MutationObserver(() => {
                        const sound = document.querySelector('audio[autoplay]');
                        if(sound) sound.autoplay=false;
                    }).observe(document,{subtree:true,childList:true});
                """)
            page.goto(url, wait_until="networkidle", timeout=60000)
            audio = page.locator("#musicBox")
            btn = page.locator("#music")
            prompt = page.locator("#musicPrompt")
            if first != "auto":
                expect(prompt).to_be_visible(timeout=6500)
                assert audio.evaluate("a=>a.paused")
                assert page.locator(".author").is_visible()
                assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
                if first == "prompt":
                    prompt.tap()
                elif first == "button":
                    btn.tap()
                else:
                    page.touchscreen.tap(12, round(h * 0.44))
            expect(btn).to_have_attribute("aria-pressed", "true", timeout=12000)
            page.wait_for_function(
                'document.querySelector("audio").currentTime>0.1', timeout=10000
            )
            expect(prompt).not_to_be_visible()
            expect(page.locator("#verse")).to_be_visible()
            btn.tap()
            page.tap("#next")
            page.evaluate(
                "document.dispatchEvent(new Event('visibilitychange')); document.dispatchEvent(new Event('WeixinJSBridgeReady'))"
            )
            page.wait_for_timeout(350)
            assert audio.evaluate("a=>a.paused && !a.muted && a.loop")
            print("PASS:", policy, first, w, h)
            page.close()
        browser.close()
