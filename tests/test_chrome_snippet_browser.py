# ruff: noqa: E501
"""Browser integration with synthetic Strava responses and in-memory file handles."""

import json

import pytest

pytest.importorskip("playwright.sync_api")
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]

fixture = """id,nome,local,esporte,pagina,url
123,A,São Paulo,Run,1,https://www.strava.com/segments/123
124,B,São Paulo,Run,1,https://www.strava.com/segments/124
"""
polyfill = r"""
class MemFile {
  constructor(name, content='') { this.kind='file'; this.name=name; this.content=content; }
  async getFile() {
    const data = this.content;
    return {text: async () => typeof data === 'string' ? data : new TextDecoder().decode(data),
      arrayBuffer: async () => typeof data === 'string' ? new TextEncoder().encode(data).buffer : data.buffer};
  }
  async createWritable() { return {write: async value => {this.content=value;}, close: async () => {}}; }
}
class MemDir {
  constructor(name) {this.kind='directory'; this.name=name; this.sub=new Map(); this.files=new Map();}
  async getDirectoryHandle(name, opts={}) {
    if (!this.sub.has(name)) {
      if (!opts.create) throw new DOMException('missing','NotFoundError');
      this.sub.set(name,new MemDir(name));
    }
    return this.sub.get(name);
  }
  async getFileHandle(name,opts={}) {
    if (!this.files.has(name)) {
      if (!opts.create) throw new DOMException('missing','NotFoundError');
      this.files.set(name,new MemFile(name));
    }
    return this.files.get(name);
  }
  async *entries() {for(const e of this.files.entries()) yield e; for(const e of this.sub.entries()) yield e;}
}
window.__dir = new MemDir('data');
window.showOpenFilePicker = async () => [{getFile: async () => {
  const content=new TextEncoder().encode(window.__fixture);
  const payload=new Uint8Array(3+content.length); payload.set([239,187,191]); payload.set(content,3);
  return {name:'segmentos_sao_paulo.csv',arrayBuffer:async()=>payload.buffer};
}}];
window.showDirectoryPicker = async () => window.__dir;
window.__readFile = async path => {
  const parts=path.split('/'); const file=parts.pop(); let folder=window.__dir;
  for (const part of parts) folder=await folder.getDirectoryHandle(part);
  return (await (await folder.getFileHandle(file)).getFile()).text();
};
"""
seen = []


def respond(route):
    url = route.request.url
    if "/segments/123" in url and "/leaderboard?" not in url:
        sid = 123
    elif "/segments/124" in url and "/leaderboard?" not in url:
        sid = 124
    else:
        sid = None
    if sid:
        segment = {
            "id": sid,
            "metadata": {
                "name": f"Teste {sid}",
                "displayLocation": "São Paulo",
                "activityType": "Run",
            },
            "location": [[-23.5, -46.6], [-23.51, -46.61]],
            "totalAthletes": 26,
            "totalEfforts": 52,
            "measurements": {"distance": 1000.5},
        }
        page_props = {
            "segmentId": str(sid), "metadata": segment["metadata"],
            "measurements": segment["measurements"],
            "streams": {"location": segment["location"]},
            "totalAthletes": segment["totalAthletes"],
            "totalEfforts": segment["totalEfforts"],
        }
        body = (
            '<script id="__NEXT_DATA__" type="application/json">'
            + json.dumps({"props": {"pageProps": page_props}})
            + "</script>"
        )
        seen.append(url)
        route.fulfill(status=200, content_type="text/html", body=body)
    elif "/leaderboard?" in url:
        sid = 123 if "/segments/123/" in url else 124
        page = int(url.split("page=")[1])
        total = 1 if sid == 123 else (25 if page == 2 else 26)
        entry_total = 1 if sid == 123 else 26
        body = json.dumps(
            {
                "totalCount": total,
                "leaderboard": [
                    {"athleteId": sid * 1000 + i, "extra": "preserved"}
                    for i in range((page - 1) * 25, min(page * 25, entry_total))
                    if not (sid == 124 and page == 1 and i == 24)
                ],
            }
        )
        seen.append(url)
        route.fulfill(status=200, content_type="application/json", body=body)
    else:
        route.fulfill(
            status=200, content_type="text/html", body="<html><body>fixture</body></html>"
        )


def test_chrome_csv_capture_end_to_end():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page()
        page.route("**/*", respond)
        page.goto("https://www.strava.com/dashboard")
        page.evaluate("window.__fixture = " + json.dumps(fixture))
        page.evaluate("(() => {" + polyfill + "})()")
        page.add_script_tag(path=str(ROOT / "src/scraper/coletar_detalhes_chrome.js"))
        page.get_by_role("button", name="1. Selecionar CSV").click()
        page.wait_for_function("window.stravaCsvCapture.status().csv !== undefined")
        page.get_by_role("button", name="2. Selecionar pasta data").click()
        page.wait_for_function("window.stravaCsvCapture.status().folder === 'data'")
        report_js = """() => {
          const raw = window.__dir.sub.get('processed')?.sub.get('strava_chrome');
          const batch = raw && [...raw.sub.values()][0];
          const content = batch?.files.get('collection_report.json')?.content;
          return content ? JSON.parse(content) : null;
        }"""
        page.get_by_role("button", name="3. Testar 1").click()
        page.wait_for_function(
            "() => { const r=(" + report_js + ")(); return !!r?.completed?.['123']; }",
            timeout=30000,
        )
        assert len(seen) == 2, seen
        page.get_by_role("button", name="4. Continuar todos").click()
        page.wait_for_function(
            "() => { const r=("
            + report_js
            + ")(); return r?.status === 'pages_fetched_with_inconsistencies'; }",
            timeout=30000,
        )
        assert len(seen) == 5, seen
        page.get_by_role("button", name="4. Continuar todos").click()
        page.wait_for_timeout(700)
        assert len(seen) == 5, "A retomada repetiu requisições de segmentos concluídos"
        result = page.evaluate("""async () => {
          const batch=[...window.__dir.sub.get('processed').sub.get('strava_chrome').sub.values()][0];
          const item=JSON.parse(await (await batch.files.get('segment_124.json').getFile()).text());
          const report=JSON.parse(await (await batch.files.get('collection_report.json').getFile()).text());
          return {rows:item.leaderboard.rows_obtained, pages:item.leaderboard.pages_obtained,
            extra:item.leaderboard.entries[24].extra, status:report.status,
            completed:Object.keys(report.completed).length,
            short:item.leaderboard.short_pages,
            row_count_matches_declared:item.leaderboard.row_count_matches_declared,
            total_changes:item.leaderboard.total_count_changes};
        }""")
        assert result == {
            "rows": 25,
            "pages": 2,
            "extra": "preserved",
            "status": "pages_fetched_with_inconsistencies",
            "completed": 2,
            "short": [{"page": 1, "expected": 25, "returned": 24}],
            "row_count_matches_declared": False,
            "total_changes": [{"page": 1, "totalCount": 26}, {"page": 2, "totalCount": 25}],
        }, result
        print(
            json.dumps(
                {
                    "browser": "chrome",
                    "network_to_strava": False,
                    "synthetic_requests": len(seen),
                    "result": result,
                }
            )
        )
        denied = []
        page2 = browser.new_page()

        def rate_limited(route):
            if "/leaderboard?" in route.request.url:
                denied.append(route.request.url)
                route.fulfill(status=429, content_type="application/json", body='{"error":"rate"}')
            else:
                respond(route)

        page2.route("**/*", rate_limited)
        page2.goto("https://www.strava.com/dashboard")
        page2.evaluate("window.__fixture = " + json.dumps(fixture))
        page2.evaluate("(() => {" + polyfill + "})()")
        page2.add_script_tag(path=str(ROOT / "src/scraper/coletar_detalhes_chrome.js"))
        page2.get_by_role("button", name="1. Selecionar CSV").click()
        page2.wait_for_function("window.stravaCsvCapture.status().csv !== undefined")
        page2.get_by_role("button", name="2. Selecionar pasta data").click()
        page2.wait_for_function("window.stravaCsvCapture.status().folder === 'data'")
        page2.get_by_role("button", name="3. Testar 1").click()
        page2.wait_for_function(
            "() => { const r=(" + report_js + ")(); return !!r?.errors?.['123']; }", timeout=30000
        )
        blocked = page2.evaluate("(" + report_js + ")()")
        assert blocked["status"] == "partial"
        assert blocked["completed"] == {}
        assert len(denied) == 1
        saved_error = page2.evaluate("""async () => {
          const batch=[...window.__dir.sub.get('raw').sub.get('strava_chrome').sub.values()][0];
          const attempt=[...batch.sub.get('123').sub.values()][0];
          return attempt.files.has('leaderboard_000001.json');
        }""")
        assert saved_error
        page2.close()

        sparse_seen = []
        page3 = browser.new_page()

        def sparse_then_empty(route):
            url = route.request.url
            if "/segments/123/leaderboard?" in url:
                number = int(url.split("page=")[1])
                sparse_seen.append(number)
                batch = [{"athleteId": i} for i in range(24)] if number == 1 else []
                route.fulfill(
                    status=200, content_type="application/json",
                    body=json.dumps({"totalCount": 51, "leaderboard": batch}),
                )
            else:
                respond(route)

        page3.route("**/*", sparse_then_empty)
        page3.goto("https://www.strava.com/dashboard")
        page3.evaluate("window.__fixture = " + json.dumps(fixture))
        page3.evaluate("(() => {" + polyfill + "})()")
        page3.add_script_tag(path=str(ROOT / "src/scraper/coletar_detalhes_chrome.js"))
        page3.get_by_role("button", name="1. Selecionar CSV").click()
        page3.wait_for_function("window.stravaCsvCapture.status().csv !== undefined")
        page3.get_by_role("button", name="2. Selecionar pasta data").click()
        page3.wait_for_function("window.stravaCsvCapture.status().folder === 'data'")
        page3.get_by_role("button", name="3. Testar 1").click()
        page3.wait_for_function(
            "() => { const r=(" + report_js + ")(); return !!r?.limited?.['123']; }",
            timeout=30000,
        )
        limited = page3.evaluate("(" + report_js + ")()")
        assert limited["completed"] == {}
        assert limited["remaining"] == 1
        assert sparse_seen == [1, 2]
        sparse_item = page3.evaluate("""() => {
          const batch=[...window.__dir.sub.get('processed').sub.get('strava_chrome').sub.values()][0];
          const item=JSON.parse(batch.files.get('segment_123.json').content);
          return {status:item.status,complete:item.leaderboard.pagination_complete,
            rows:item.leaderboard.rows_obtained,expected:item.leaderboard.pages_expected,
            obtained:item.leaderboard.pages_obtained,short:item.leaderboard.short_pages,
            reason:item.leaderboard.source_limit_reason};
        }""")
        assert sparse_item == {
            "status": "source_window_exhausted", "complete": False,
            "rows": 24, "expected": 3, "obtained": 2,
            "reason": "empty_page_before_declared_end",
            "short": [
                {"page": 1, "expected": 25, "returned": 24},
                {"page": 2, "expected": 25, "returned": 0},
            ],
        }
        page3.get_by_role("button", name="4. Continuar todos").click()
        page3.wait_for_function(
            "() => { const r=(" + report_js + ")(); return r?.status === 'partial_due_to_source_window'; }",
            timeout=30000,
        )
        final = page3.evaluate("(" + report_js + ")()")
        assert len(final["completed"]) == 1
        assert len(final["limited"]) == 1
        assert final["remaining"] == 0
        assert sparse_seen == [1, 2], "A retomada repetiu páginas já marcadas como limitadas"
        page3.close()

        page4 = browser.new_page()

        def later_page_refused(route):
            url = route.request.url
            if "/segments/123/leaderboard?" in url:
                number = int(url.split("page=")[1])
                if number == 1:
                    route.fulfill(
                        status=200, content_type="application/json",
                        body=json.dumps({"totalCount": 51, "leaderboard": [
                            {"athleteId": i} for i in range(25)
                        ]}),
                    )
                else:
                    route.fulfill(status=400, content_type="application/json", body='{"error":"page"}')
            else:
                respond(route)

        page4.route("**/*", later_page_refused)
        page4.goto("https://www.strava.com/dashboard")
        page4.evaluate("window.__fixture = " + json.dumps(fixture))
        page4.evaluate("(() => {" + polyfill + "})()")
        page4.add_script_tag(path=str(ROOT / "src/scraper/coletar_detalhes_chrome.js"))
        page4.get_by_role("button", name="1. Selecionar CSV").click()
        page4.wait_for_function("window.stravaCsvCapture.status().csv !== undefined")
        page4.get_by_role("button", name="2. Selecionar pasta data").click()
        page4.wait_for_function("window.stravaCsvCapture.status().folder === 'data'")
        page4.get_by_role("button", name="3. Testar 1").click()
        page4.wait_for_function(
            "() => { const r=(" + report_js + ")(); return !!r?.limited?.['123']; }",
            timeout=30000,
        )
        refused = page4.evaluate("(" + report_js + ")()")
        assert refused["limited"]["123"]["reason"] == "http_400_on_later_page_2"
        assert refused["completed"] == {}
        page4.close()
        browser.close()


def test_restart_resumes_first_missing_page_after_429():
    requests = []
    allow_page_two = False

    def respond_with_one_rate_limit(route):
        nonlocal allow_page_two
        url = route.request.url
        if "/segments/123/leaderboard?" not in url:
            respond(route)
            if "/segments/123" in url:
                requests.append("segment")
            return
        number = int(url.split("page=")[1])
        requests.append(number)
        if number == 2 and not allow_page_two:
            route.fulfill(status=429, content_type="application/json", body='{"error":"rate"}')
            return
        entries = [{"athleteId": i} for i in range((number - 1) * 25, min(number * 25, 51))]
        route.fulfill(status=200, content_type="application/json",
                      body=json.dumps({"totalCount": 51, "leaderboard": entries}))

    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page()
        page.route("**/*", respond_with_one_rate_limit)
        page.goto("https://www.strava.com/dashboard")
        page.evaluate("window.__fixture = " + json.dumps(fixture))
        page.evaluate("(() => {" + polyfill + "})()")

        def install_and_select():
            page.add_script_tag(path=str(ROOT / "src/scraper/coletar_detalhes_chrome.js"))
            page.get_by_role("button", name="1. Selecionar CSV").click()
            page.wait_for_function("window.stravaCsvCapture.status().csv !== undefined")
            page.get_by_role("button", name="2. Selecionar pasta data").click()
            page.wait_for_function("window.stravaCsvCapture.status().folder === 'data'")

        report_js = """() => {
          const folder=[...window.__dir.sub.get('processed')?.sub.get('strava_chrome')?.sub.values() || []][0];
          return folder?.files.get('collection_report.json')?.content
            ? JSON.parse(folder.files.get('collection_report.json').content) : null;
        }"""
        install_and_select()
        page.get_by_role("button", name="3. Testar 1").click()
        page.wait_for_function("() => !!(" + report_js + ")()?.errors?.['123']", timeout=30000)
        first = page.evaluate("(" + report_js + ")()")
        assert first["in_progress"]["123"]["last_successful_page"] == 1
        assert first["in_progress"]["123"]["next_page"] == 2
        assert requests == ["segment", 1, 2]

        # Reinicia a snippet mantendo a mesma pasta data/ escolhida pelo usuário.
        page.evaluate("window.stravaCsvCapture.panel.remove(); delete window.stravaCsvCapture")
        allow_page_two = True
        install_and_select()
        page.get_by_role("button", name="3. Testar 1").click()
        page.wait_for_function("() => !!(" + report_js + ")()?.completed?.['123']", timeout=30000)
        assert requests == ["segment", 1, 2, 2, 3]
        result = page.evaluate("""() => {
          const batch=[...window.__dir.sub.get('processed').sub.get('strava_chrome').sub.values()][0];
          const value=JSON.parse(batch.files.get('segment_123.json').content);
          const checkpoint=JSON.parse(batch.files.get('checkpoint_123.json').content);
          return {pages:value.leaderboard.pages_obtained, rows:value.leaderboard.rows_obtained,
            attempts:value.raw_attempts.length, next:checkpoint.next_page};
        }""")
        assert result == {"pages": 3, "rows": 51, "attempts": 2, "next": 4}
        browser.close()
