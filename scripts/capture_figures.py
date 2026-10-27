"""Capturas reais do piloto em seus 18 filtros. Requer Playwright e Chrome."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
FIGURES = ROOT / "reports/figures"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--sources", action="store_true", help="Atualiza também capturas dos portais"
    )
    args = parser.parse_args()
    FIGURES.mkdir(parents=True, exist_ok=True)
    captures = []
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page(viewport={"width": 1600, "height": 1000}, device_scale_factor=1)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.goto((ROOT / "output/strava_ssp_piloto.html").as_uri(), wait_until="networkidle")
        page.wait_for_function("typeof maps !== 'undefined' && maps.length === 2")
        page.wait_for_timeout(2000)
        for metric in ["combined", "effort", "athlete"]:
            for local in ["public", "all"]:
                for radius in [500, 1000, 2000]:
                    page.select_option("#metric", metric)
                    page.select_option("#local", local)
                    page.click(f'[data-radius="{radius}"]')
                    page.wait_for_timeout(250)
                    assert page.input_value("#metric") == metric
                    assert page.input_value("#local") == local
                    name = f"piloto_{metric}_{local}_{radius}.png"
                    page.screenshot(path=str(FIGURES / name))
                    captures.append(
                        {
                            "file": name,
                            "metric": metric,
                            "local": local,
                            "radius_m": radius,
                            "view": "Centro",
                        }
                    )
        page.select_option("#metric", "combined")
        page.select_option("#local", "public")
        page.click('[data-radius="2000"]')
        page.click("#reset")
        page.wait_for_timeout(1500)
        page.screenshot(path=str(FIGURES / "piloto_area_completa.png"))
        captures.append(
            {
                "file": "piloto_area_completa.png",
                "view": "Área completa",
                "metric": "combined",
                "local": "public",
                "radius_m": 2000,
            }
        )
        if errors:
            raise RuntimeError(errors)
        if args.sources:
            page.set_viewport_size({"width": 1440, "height": 1000})
            sources = {
                "strava_fonte.png": "https://developers.strava.com/docs/reference/#api-Segments-getSegmentById",
                "ssp_fonte.png": "https://www.ssp.sp.gov.br/estatistica/consultas",
            }
            for name, url in sources.items():
                page.goto(url, wait_until="domcontentloaded")
                page.wait_for_timeout(2000)
                reject = page.get_by_text("Nicht essenzielle Cookies ablehnen", exact=True)
                if reject.count():
                    reject.click()
                    reject.wait_for(state="hidden", timeout=10000)
                    page.wait_for_timeout(500)
                page.screenshot(path=str(FIGURES / name))
                captures.append({"file": name, "url": url})
        browser.close()
    for row in captures:
        row["sha256"] = hashlib.sha256((FIGURES / row["file"]).read_bytes()).hexdigest()
    (FIGURES / "manifest.json").write_text(
        json.dumps(
            {
                "captured_at_utc": datetime.now(timezone.utc).isoformat(),
                "pilot_sha256": hashlib.sha256(
                    (ROOT / "output/strava_ssp_piloto.html").read_bytes()
                ).hexdigest(),
                "captures": captures,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"{len(captures)} capturas verificadas")


if __name__ == "__main__":
    main()
