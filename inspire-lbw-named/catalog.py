"""Writes pictures/catalog.html: every picture made so far, family by family. pictures.py calls write() after each picture.

    python catalog.py        writes it once from what is on disk

The page reloads itself every 10 seconds. plan.json lists the families in order with a title and, for one that cannot be made, the reason.
"""
import base64
import html
import json
import time
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE / "pictures"
STYLE = """body{margin:0;background:#141917;color:#e3e8e3;font:15px/1.6 'IBM Plex Sans KR','Noto Sans KR',system-ui,sans-serif}
main{max-width:1500px;margin:0 auto;padding:24px 20px 80px}h1{font-size:1.5rem;margin:0 0 4px}h2{font-size:1.15rem;margin:44px 0 4px;padding-top:14px;border-top:2px solid #2e3833}
.meta{color:#9aa69f;margin:0 0 10px}.tag{display:inline-block;padding:1px 9px;border-radius:10px;font-size:.8rem;margin-left:8px}
.done{background:#1f6f5c;color:#fff}.running{background:#b8860b;color:#fff}.waiting{background:#2e3833;color:#9aa69f}.failed{background:#8b2f2f;color:#fff}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px}.cell{background:#1b211e;border:1px solid #2e3833;border-radius:4px;padding:8px}
.cell.none{border:2px solid #b8860b}.prompt{background:#1b211e;border-left:3px solid #6fcdb3;padding:6px 10px;margin:0 0 10px;font-size:.88rem;overflow-wrap:anywhere}.cell img{width:100%;height:auto;display:block;border-radius:3px}.what{font-weight:600;margin:0 0 2px}code{font:12px/1.45 'IBM Plex Mono',ui-monospace,monospace;color:#6fcdb3;overflow-wrap:anywhere}
.small{color:#9aa69f;font-size:.82rem;margin:4px 0 0;overflow-wrap:anywhere}.ok{color:#6fcdb3}.bad{color:#ff8a8a}nav a{color:#6fcdb3;margin-right:12px;white-space:nowrap}
table{border-collapse:collapse;margin:8px 0 0}td,th{padding:3px 12px 3px 0;text-align:left;font-size:.9rem;vertical-align:top}"""


def small(family, name):
    """The picture as a data URI of a small copy, so the page shows its pictures in any viewer: a preview pane does not load files beside the page."""
    source, copy = ROOT / family / "pictures" / f"{name}.jpg", ROOT / family / "small" / f"{name}.jpg"
    if not copy.exists() or copy.stat().st_mtime < source.stat().st_mtime:
        copy.parent.mkdir(exist_ok=True)
        picture = Image.open(source)
        picture.thumbnail((320, 320))
        picture.save(copy, quality=72)
    return "data:image/jpeg;base64," + base64.b64encode(copy.read_bytes()).decode()


def sound(family, name):
    """A player for a picture that is a sound, with the sound inside the page."""
    file = ROOT / family / "pictures" / f"{name}.mp3"
    return f'<audio controls preload="none" style="width:100%" src="data:audio/mpeg;base64,{base64.b64encode(file.read_bytes()).decode()}"></audio>' if file.exists() else ""


def write():
    plan = json.loads((HERE / "plan.json").read_text())
    # the families whose pictures on disk are of an earlier LoRA or prompt and wait to be made again: pictures.py takes a family off when its run starts
    pending = (HERE / "pending.txt").read_text().split() if (HERE / "pending.txt").exists() else []
    sections, rows = [], []
    for family, entry in plan.items():
        file = ROOT / family / "record.json"
        record = json.loads(file.read_text()) if file.exists() and family not in pending else {}
        if family in pending:
            entry = {**entry, "note": "예전 LoRA나 프롬프트로 그린 것은 숨김. 새 설정으로 다시 그릴 차례를 기다리는 중"}
        pictures = {name: item for name, item in record.items() if isinstance(item, dict) and "pixels sha256" in item}
        # a family not made yet with its present LoRA and prompt may have its two pilot pictures
        pilot = json.loads((ROOT / family / "pilot.json").read_text()) if not pictures and (ROOT / family / "pilot.json").exists() else {}
        about, expected = record.get("about", entry.get("about", "")), record.get("expected")
        lines = sorted({name[:2] for name in pictures if name[:2] != "00"})
        failed = ROOT / family / "failed.txt"
        if failed.exists():
            entry = {**entry, "cannot": "실행이 실패함: " + failed.read_text().strip()[:500]}
        if entry.get("cannot"):
            state, label = "failed", "만들지 못함"
        elif pilot:
            state, label = "running", "파일럿 두 장만 있음"
        elif not pictures:
            state, label = "waiting", "대기"
        elif (expected and len(pictures) >= expected) or (expected is None and (ROOT / family / "sheet.jpg").exists()):
            state, label = "done", f"끝남: {len(pictures)}장"
        else:
            state, label = "running", f"만드는 중: {len(pictures)} / {expected or '?'}장"
        # a model of sound does not give the same samples twice: its lines are compared by the level of the difference (sound_compare.py)
        alike = lambda n: pictures[f"{n}-line"].get("same sound as its vector", pictures[f"{n}-vector"]["pixels sha256"] == pictures[f"{n}-line"]["pixels sha256"])
        same = [alike(n) for n in lines if f"{n}-line" in pictures and f"{n}-vector" in pictures]
        rows.append(f'<tr><td><a href="#{family}">{html.escape(entry["title"])}</a></td><td><span class="tag {state}">{label}</span></td>'
                    f'<td>{f"{sum(same)} / {len(same)}" if same else ""}</td><td>{html.escape(entry.get("cannot", entry.get("note", "")))}</td></tr>')
        cells = [f'<div class="cell{" none" if name == "pilot-none" else ""}"><p class="what">{title}</p><a href="{family}/pictures/{name}.jpg"><img src="{small(family, name)}"></a>{sound(family, name)}</div>'
                 for name, title in (("pilot-none", "파일럿: LoRA 미적용"), ("pilot-whole", "파일럿: LoRA 전체")) if name in pilot]
        record = pilot or record
        about = record.get("about", about)
        if "00-none" in pictures:
            cells.append(f'<div class="cell none"><p class="what">LoRA 미적용 (비교 기준)</p><code>노드를 bypass함: 모델에 LoRA가 없음</code>'
                         f'<a href="{family}/pictures/00-none.jpg"><img src="{small(family, "00-none")}"></a>{sound(family, "00-none")}<p class="small">아래 그림들은 모두 이 그림과 같은 seed, 같은 프롬프트입니다.</p></div>')
        for n in lines:
            line = pictures.get(f"{n}-line")
            if line is None:
                continue
            vector = pictures.get(f"{n}-vector")
            verdict = ("" if vector is None else f'<span class="{"ok" if line["same sound as its vector"] else "bad"}">자기 populated_vector의 소리와 차이 {line["sound difference from its vector"]:.4f} (같은 모델을 두 번 돌린 차이 {record["sound"]["the node bypassed against the LoRA off line"]:.4f}, 다른 줄끼리는 {record["sound"]["smallest difference between two lines with different vectors"]:.2f} 이상)</span>' if "same sound as its vector" in line
                       else '<span class="ok">자기 populated_vector와 같은 픽셀</span>' if vector["pixels sha256"] == line["pixels sha256"] else '<span class="bad">populated_vector와 다른 픽셀</span>')
            populated = line["populated_vector"]
            cells.append(f'<div class="cell"><p class="what">{html.escape(line.get("what", ""))}</p><code>{html.escape(line["block_vector"])}</code>'
                         f'<a href="{family}/pictures/{n}-line.jpg"><img src="{small(family, n + "-line")}"></a>{sound(family, n + "-line")}'
                         f'<p class="small">{verdict}</p><p class="small">populated_vector: <code>{html.escape(populated if len(populated) < 260 else populated[:260] + " …")}</code></p></div>')
        sheet = "" if family in pending or not (ROOT / family / "pictures.md").exists() else f'<p class="small"><a href="{family}/sheet.jpg">모아 본 한 장 (LoRA off와의 차이 포함)</a></p>' if (ROOT / family / "sheet.jpg").exists() else ""
        sections.append(f'<h2 id="{family}">{html.escape(entry["title"])}<span class="tag {state}">{label}</span></h2><p class="meta">{html.escape(about)}</p>'
                        + (f'<p class="prompt"><b>프롬프트</b> {html.escape(record["positive"])}<br><b>negative</b> {html.escape(record["negative"]) or "(빈 글)"}</p>' if "positive" in record else "")
                        + (f'<p class="meta bad">{html.escape(entry["cannot"])}</p>' if entry.get("cannot") else "") + sheet + f'<div class="grid">{"".join(cells)}</div>')
    page = (f'<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta http-equiv="refresh" content="20"><title>LBW named weights: 그림 카탈로그</title><style>{STYLE}</style></head><body><main>'
            f'<h1>LoRA Block Weight named weights: 그림 카탈로그</h1><p class="meta">{time.strftime("%Y-%m-%d %H:%M:%S")}에 씀. 그림이 한 장 저장될 때마다 다시 쓰이고, 이 페이지는 20초마다 새로 읽습니다. 그림은 줄인 것이 페이지 안에 들어 있습니다. '
            f'모든 그림은 block_vector만 바꾼 것입니다. 원본은 http://127.0.0.1:18211/catalog.html 로 열었을 때 그림을 누르면 열립니다.</p>'
            f'<table><tr><th>모델군</th><th>상태</th><th>줄 = 자기 populated_vector (같은 픽셀)</th><th>비고</th></tr>{"".join(rows)}</table>{"".join(sections)}</main></body></html>')
    (ROOT / "catalog.html").write_text(page)


if __name__ == "__main__":
    write()
