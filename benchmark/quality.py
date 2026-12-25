"""Small editable reference set and side-by-side inspection of unlabelled text."""
import argparse
import csv
import html
import json
import platform
from datetime import datetime
from time import perf_counter
import subprocess
import sys
from pathlib import Path

from morph_benchmark import cpp_rows, matches
from latency import HERE, NAMES, load_analyzer, measure

GROUPS = {
    "명사": "NNG NNP NNB NNBC Noun",
    "대명사": "NP", "수사": "NR", "동사": "VV Verb", "형용사": "VA Adjective",
    "보조용언": "VX", "지정사": "VCP VCN", "관형사": "MM Determiner",
    "부사": "MAG MAJ Adverb", "감탄사": "IC Exclamation",
    "조사": "JKS JKC JKG JKO JKB JKV JKQ JX JC Josa",
    "어미": "EP EF EC ETM ETN Eomi PreEomi",
    "접사": "XPN XSN XSV XSA XSM Suffix VerbPrefix",
    "숫자": "SN Number", "영문": "SL Alpha", "부호": "SF SP SS SSO SSC SE SO SW SY Punctuation",
}
TAGS = {tag: group for group, tags in GROUPS.items() for tag in tags.split()}
METRICS = ["형태 F1", "형태+공통 품사 F1", "명사 F1", "고유명사 F1", "문장 일치율"]


def normalize(tokens):
    result = []
    for word, tag in tokens:
        labels = [TAGS.get(t.split("-")[0], t) for t in tag.split("+")]
        if labels != ["부호"]:
            result.append((word.replace("ᆫ", "ㄴ").replace("ᆸ", "ㅂ").replace("ᆯ", "ㄹ"), "+".join(labels)))
    return result


def metrics(gold, pred):
    a, b = normalize(gold), normalize(pred)
    def f(x, y):
        return 2 * matches(x, y), len(x) + len(y)
    def words(seq, label=None):
        return [w for w, t in seq if label is None or t == label]
    return [f(words(a), words(b)), f(a, b), f(words(a, "명사"), words(b, "명사")),
            f(words(gold, "NNP"), words(pred, "NNP")), (int(a == b), 1)]


def analyze(name, lines):
    if name == "Bareun":
        import bareun_local
        return bareun_local.batch_pos(bareun_local.client(), lines)
    if name == "dambi":
        return cpp_rows(lines, 1)[0]
    proc = subprocess.run([sys.executable, "-X", "utf8", __file__, "--worker", name],
                          input=json.dumps(lines), encoding="utf8", stdout=subprocess.PIPE, check=True)
    return json.loads(proc.stdout)


def render(tokens):
    return " ".join(f"{w}/{t}" for w, t in tokens)


def machine_info():
    script = """
    $ErrorActionPreference='Stop'
    [Console]::OutputEncoding=[Text.UTF8Encoding]::new($false)
    $cpu=@(Get-CimInstance Win32_Processor)
    $ram=@(Get-CimInstance Win32_PhysicalMemory)
    $os=Get-CimInstance Win32_OperatingSystem
    [pscustomobject]@{
      cpu=$cpu[0].Name.Trim()
      cores=($cpu | Measure-Object NumberOfCores -Sum).Sum
      threads=($cpu | Measure-Object NumberOfLogicalProcessors -Sum).Sum
      modules=@($ram | ForEach-Object {$_.Capacity / 1GB})
      os=$os.Caption
    } | ConvertTo-Json -Compress
    """
    info = json.loads(subprocess.check_output(
        ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", script], encoding="utf8"))
    modules = info["modules"]
    memory = f"{sum(modules):g} GB" if modules else "확인 불가"
    if len(modules)>1 and len(set(modules))==1:
        memory += f" ({modules[0]:g} GB × {len(modules)})"
    return (f'<div><b>CPU</b>{html.escape(info["cpu"])} · {info["cores"]}코어 {info["threads"]}스레드</div>'
            f'<div><b>RAM</b>{memory}</div>'
            f'<div><b>실행 환경</b>{html.escape(info["os"])} · Python {platform.python_version()}</div>')


def performance(lines):
    n = len(lines)
    words = sum(len(line.split()) for line in lines)
    data = "\n".join(lines)+"\n"
    runs = [measure(name, data, n, words) for name in NAMES]
    table = []
    for name, init, total, rate, eojeols, p95, p99 in sorted(runs, key=lambda r: -r[3]):
        table.append(f'<tr><th scope="row">{name}</th><td>{init*1000:,.2f}</td><td>{total*1000:,.2f}</td>'
                     f'<td>{rate:,.0f}</td><td>{eojeols:,.0f}</td><td>{p95:.4f}</td><td>{p99:.4f}</td></tr>')
    return f"{n:,}문장 · {words:,}어절", "".join(table), runs


def report(rows, predictions, folder, *, started, timer, export_details=True):
    machine = machine_info()
    sample, timings, runs = performance([s for _,s,ref in rows if not ref] or [s for _,s,_ in rows])
    duration = perf_counter() - timer
    offset = started.strftime("%z")
    zone = "한국시간" if offset == "+0900" else f"UTC{offset}"
    stamp = (f'<time datetime="{started.isoformat(timespec="seconds")}">'
             f'{started:%Y년 %m월 %d일 %H:%M:%S} ({zone})</time>')
    folder.mkdir(parents=True, exist_ok=True)
    def write(file, data):
        with (folder / file).open("w", encoding="utf-8-sig", newline="") as f:
            csv.writer(f, delimiter="\t").writerows(data)
    summary = [["유형", "문장 수", "분석기", *METRICS]]
    detail = [["유형", "문장", "참조", *NAMES]]
    cards = []
    groups = list(dict.fromkeys(r[0] for r in rows if r[2]))
    for group in ["전체", *groups]:
        ids = [i for i, (g, _, gold) in enumerate(rows) if gold and (group == "전체" or g == group)]
        for name in NAMES:
            scores = [metrics(rows[i][2], predictions[name][i]) for i in ids]
            values = []
            for j, column in enumerate(zip(*scores)):
                num, den = map(sum, zip(*column))
                values.append(f"{num/den:.2%}" if den and not (name == "Okt" and j == 3) else "—")
            summary.append([group, len(ids), name, *values])
    for i, (group, line, gold) in enumerate(rows):
        raw = [render(predictions[name][i]) for name in NAMES]
        detail.append([group, line, render(gold), *raw])
        parts = []
        for name, text in zip(NAMES, raw):
            pred = predictions[name][i]
            mark = ""
            if gold:
                num, den = metrics(gold, pred)[1]
                mark = f"{num/den:.0%}" if den else "—"
            parts.append(f'<div><b>{name} {mark}</b><span>{html.escape(text)}</span></div>')
        ref = f'<div class="ref"><b>참조</b><span>{html.escape(render(gold))}</span></div>' if gold else ""
        cards.append(f'<article data-group="{html.escape(group)}"><small>{html.escape(group)}</small>'
                     f'<h3>{i+1}. {html.escape(line)}</h3>{ref}{"".join(parts)}</article>')
    write("summary.tsv", summary)
    write("performance.tsv", [
        ["분석기", "초기화(ms)", "전체 분석(ms)", "문장/초", "어절/초", "P95(ms)", "P99(ms)"],
        *[[name, f"{init*1000:.2f}", f"{total*1000:.2f}", f"{rate:.0f}", f"{eojeols:.0f}",
           f"{p95:.4f}", f"{p99:.4f}"] for name, init, total, rate, eojeols, p95, p99 in runs],
    ])
    if export_details:
        write("details.tsv", detail)
    for row in summary[:len(NAMES)+1]:
        print(" | ".join(map(str, row)))
    table = "".join('<tr data-group="'+html.escape(str(r[0]))+'">' +
                    "".join(f"<td>{html.escape(str(v))}</td>" for v in r)+"</tr>" for r in summary)
    options = "".join(f"<option>{html.escape(g)}</option>" for g in ["전체", *groups, "미채점"])
    template = (HERE / "quality.html").read_text(encoding="utf8")
    if "Bareun" in NAMES:
        template = template.replace("다섯 분석기","여섯 분석기").replace("Kiwi, Okt, Komoran으로","Kiwi, Okt, Komoran, 바른으로")
    page = template.replace("@COUNT@", str(sum(bool(r[2]) for r in rows)))
    page = page.replace("@START@", stamp).replace("@ELAPSED@", f"{duration:.2f}초")
    page = page.replace("@MACHINE@", machine).replace("@SAMPLE@", sample).replace("@TIMINGS@", timings)
    page = page.replace("@OPTIONS@", options).replace("@TABLE@", table).replace("@CARDS@", "".join(cards))
    (folder / "index.html").write_text(page, encoding="utf8")
    print(folder / "index.html")


def generate(gold_path, inputs, folder, *, export_details=True, deduplicate=True):
    with gold_path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f, delimiter="\t")
        next(reader)
        rows = [(g, s, [tuple(t.rsplit("/", 1)) for t in ref.split()]) for g, s, ref in reader]
    known = {s for _, s, _ in rows}
    if not rows or len(known) != len(rows) or any(not ref or not s or g in ("전체","미채점") or
            any(len(t)!=2 for t in ref) for g,s,ref in rows):
        raise ValueError("참조 파일의 중복 문장, 유형, 형태/품사 형식을 확인하세요.")
    for path in inputs:
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            line = line.strip()
            if line and line not in known:
                rows.append(("미채점", line, []))
                if deduplicate:
                    known.add(line)
    lines = [s for _, s, _ in rows]
    started, timer = datetime.now().astimezone(), perf_counter()
    predictions = {name: analyze(name, lines) for name in NAMES}
    report(rows, predictions, folder, started=started, timer=timer, export_details=export_details)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--worker", choices=NAMES[1:], help=argparse.SUPPRESS)
    p.add_argument("--gold", type=Path, default=HERE / "gold.tsv")
    p.add_argument("--input", type=Path, default=HERE / "sentence_split" / "testset" / "sample.txt")
    p.add_argument("-o", type=Path, default=HERE / "results" / "quality")
    args = p.parse_args()
    if args.worker:
        fn, _ = load_analyzer(args.worker)
        print(json.dumps([fn(line) for line in json.load(sys.stdin)], ensure_ascii=False))
        return
    generate(args.gold, [args.input], args.o)


if __name__ == "__main__":
    main()
