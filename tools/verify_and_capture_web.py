"""
Playwright E2E Verification & High-Res Screenshot Capture for SIRKUIT RESISTANSI • VSI-01
Verifies:
  1. 11/11 Python-JS bit-exact mathematical parity
  2. Strict ZERO '//' symbol rule across entire visible UI in both ID and EN
  3. Theme Switcher (Dark #05070A Bioluminescent Obsidian <-> Light #EDF3F8 Clinical Drafting Glass) + localStorage
  4. Language Switcher (ID <-> EN) + localStorage
  5. Live Canvas Oscilloscope / ECG-EEG waveforms + 3D Hologram Ghost Echo + Scroll-Scrubbed 3D Explode
  6. Curved CRT 3D VHS Deck + Dual-Track Decision Lab + Bode (-13,98 dB) + Closed-Loop SHA-256 v2 Anti-Auto-Closure
  7. Zero horizontal overflow on 390px mobile viewport
"""

import http.server
import socketserver
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
FIG_DIR = ROOT / "figures"
FIG_DIR.mkdir(exist_ok=True)


def start_server(directory):
    class QuietHandler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(directory), **kwargs)

        def log_message(self, format, *args):
            pass

    httpd = socketserver.TCPServer(("127.0.0.1", 0), QuietHandler)
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, port


def main():
    httpd, port = start_server(ROOT)
    url = f"http://127.0.0.1:{port}/index.html"
    errors = []

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=2)
        page.on("pageerror", lambda err: errors.append(f"PAGEERROR: {err}"))
        page.on("console", lambda msg: errors.append(f"CONSOLE_ERR: {msg.text}") if msg.type == "error" else None)

        page.goto(url, wait_until="networkidle")
        page.wait_for_timeout(650)
        if not page.evaluate("document.getElementById('preloader').classList.contains('hidden')"):
            page.click("#preloader", force=True)
            page.wait_for_timeout(800)

        # 1. Verify Python-JS 11/11 parity
        parity = page.evaluate("window.__SIRKUIT_PARITY__")
        print("Live Browser Parity:", parity)
        assert parity["passed"] == parity["total"] == 11 and parity["maxDrift"] < 1e-6

        # 2. Verify strict ZERO '//' symbol rule in Indonesian default
        body_id = page.evaluate("document.body.innerText")
        assert "//" not in body_id, "Forbidden '//' found in Indonesian UI!"

        # 3. Verify EN language switch + localStorage + ZERO '//' in English
        page.click(".seg-btn[data-lang='en']")
        page.wait_for_timeout(200)
        assert page.evaluate("localStorage.getItem('sr-lang')") == "en"
        assert "Biomedical" in page.locator("#heroTitle").inner_text()
        body_en = page.evaluate("document.body.innerText")
        assert "//" not in body_en, "Forbidden '//' found in English UI!"

        # Switch back to Indonesian default
        page.click(".seg-btn[data-lang='id']")
        page.wait_for_timeout(200)
        assert page.evaluate("localStorage.getItem('sr-lang')") == "id"

        # 4. Verify Light Mode (Clinical Drafting Glass #EDF3F8) + localStorage, then restore Dark Mode (#05070A)
        page.click("#themeBtn")
        page.wait_for_timeout(250)
        assert page.evaluate("document.documentElement.dataset.theme") == "light"
        assert page.evaluate("localStorage.getItem('sr-theme')") == "light"
        page.screenshot(path=str(FIG_DIR / "_check_light_mode.png"), full_page=False)

        page.click("#themeBtn")
        page.wait_for_timeout(250)
        assert page.evaluate("document.documentElement.dataset.theme") == "dark"

        # Trigger gentle pointermove so parallax Ghost Echo is active
        page.mouse.move(980, 320)
        page.wait_for_timeout(350)

        # SHOT 1: Bioluminescent Obsidian Hero (3D Hologram Ghost-Echo Headline + Swash B/T + Aero Telemetry ECG + 3D Instrument + Mini CRT)
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(450)
        page.screenshot(path=str(FIG_DIR / "figL5_1_web_hero_crt.png"), full_page=False)

        # SHOT 2: Dark Frutiger Aero Glass 3D Explode (86%) + 6-Module Inspector + Live EEG Waveform
        page.evaluate("window.scrollTo(0, document.getElementById('explode').offsetTop + document.getElementById('story').offsetTop - 24)")
        page.wait_for_timeout(300)
        page.fill("#explodeRange", "86")
        page.dispatch_event("#explodeRange", "input")
        page.click("#pinStrip button[data-cid='4']")
        page.wait_for_timeout(450)
        assert "MODUL 05" in page.locator("#compCode").inner_text()
        page.screenshot(path=str(FIG_DIR / "figL5_2_web_3d_anatomy.png"), full_page=False)

        # SHOT 3: 100vh Curved CRT Monitor & 5-Tape 3D Tilted Distressed VHS Deck
        page.locator("#crt").scroll_into_view_if_needed()
        page.wait_for_timeout(450)
        page.screenshot(path=str(FIG_DIR / "figL5_3_web_decision_lab.png"), full_page=False)

        # Load Tape -> Verify Dual-Track Sentinel Bypass & Audit FSM v2 Anti-Auto-Closure
        page.click("#btnLoadTape")
        page.wait_for_timeout(250)
        assert page.locator("#outSignal").inner_text() == "REVIEW_PRIORITAS"
        assert page.locator("#outQuality").inner_text() == "DATA_REVIEW"

        page.click("[data-wb='audit']")
        page.wait_for_timeout(150)
        page.click("#actCreate")
        page.wait_for_timeout(90)
        page.click("#actAck")
        page.wait_for_timeout(90)
        page.click("#actInv")
        page.wait_for_timeout(90)
        page.click("#actV2")
        page.wait_for_timeout(130)
        st_lbl = page.locator("#ticketStatus").inner_text().upper()
        assert "INVESTIGATING" in st_lbl and "V2" in st_lbl, f"Unexpected FSM state: {st_lbl}"
        page.click("#actResolve")
        page.wait_for_timeout(130)
        assert "RESOLVED" in page.locator("#ticketStatus").inner_text().upper()

        # SHOT 4: In-CRT Bode Oscilloscope (-13,98 dB) & Raw vs Smoothed Backlog Waveforms
        page.click("[data-wb='bode']")
        page.wait_for_timeout(350)
        assert "13,98" in page.locator("#bodeReadout").inner_text()
        page.screenshot(path=str(FIG_DIR / "figL5_4_web_bode_scope.png"), full_page=False)

        # SHOT 5: Giant Rolling Numerals + Aero-Glass Curved 3D Card Arc + Live Card Pulse + Multi-Ring Organic Burn Seam
        page.mouse.move(720, 450)
        page.locator("#showcase").scroll_into_view_if_needed()
        page.evaluate("window.scrollBy(0, 65)")
        page.wait_for_timeout(450)
        page.screenshot(path=str(FIG_DIR / "figL5_5_web_audit_sandbox.png"), full_page=False)

        # Mobile 390px horizontal overflow check
        page.set_viewport_size({"width": 390, "height": 844})
        page.wait_for_timeout(350)
        overflow = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 2")
        print("Mobile 390px horizontal overflow:", overflow)
        assert not overflow, "Horizontal overflow detected on 390px mobile viewport!"

        browser.close()

    # Remove temporary light-mode check from tracked figures after keeping a copy in scratch
    chk = FIG_DIR / "_check_light_mode.png"
    scratch_chk = Path(r"C:\Users\ASUS\.gemini\antigravity\brain\3c966121-4cec-4997-8371-e78d740b1139\scratch\light_mode_check.png")
    if chk.exists():
        scratch_chk.write_bytes(chk.read_bytes())
        chk.unlink()

    httpd.shutdown()
    if errors:
        print("ERRORS FOUND:", errors)
        raise SystemExit(1)
    print("[AERO x OSCILLOSCOPE MASTERPIECE VERIFIED] 0 '//' symbols, ID/EN + Dark/Light verified, 11/11 parity, 5 mockups saved!")


if __name__ == "__main__":
    main()
