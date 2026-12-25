"""Compare five morphological analyzers. Use --split for sentence boundaries."""
import argparse
import csv
import html
import io
import re
import subprocess
from contextlib import contextmanager, redirect_stdout
from pathlib import Path
from statistics import mean
from time import perf_counter

from kiwipiepy import Kiwi, __version__
from mecab import MeCab
from konlpy.tag import Komoran, Okt
from jdk4py import JAVA_HOME
import jpype
from sentence_split import sentence_split as upstream

HERE = Path(__file__).resolve().parent
DATA = HERE / "sentence_split" / "testset"
SOURCE = "https://github.com/bab2min/kiwipiepy/tree/bfd22dc84ea73482238c3fb121c1dc711ad43e70/benchmark/sentence_split"


@contextmanager
def dambi():
    with subprocess.Popen([HERE.parent / "dambi.exe", "--split-stream"],
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE, encoding="utf8") as proc:
        def split(text):
            proc.stdin.write(text + "\n")
            proc.stdin.flush()
            result = []
            for line in proc.stdout:
                if line == "\n":
                    if "".join(text.split()) != "".join("".join(result).split()):
                        raise ValueError("dambi 문장 분리 중 원문이 변경되었습니다.")
                    return result
                result.append(line.rstrip("\n"))
            raise RuntimeError("dambi.exe --split-stream 응답이 없습니다. 배포본의 실행 파일과 사전을 확인하세요.")
        split("워밍업 문장입니다. 다음 문장입니다.")
        yield split


def pos_split(text, tokens):
    """Same boundary rule for both POS taggers. Slice the original input."""
    boundaries = set()
    for end, tag in tokens:
        if not 0 < end < len(text):
            continue
        if tag == "SF" or ("EF" in tag.split("+") and text[end].isspace()):
            if text[end-1] == "." and text[end-2:end-1].isdigit() and text[end].isdigit():
                continue
            while end < len(text) and text[end] in ".!?。！？…’”」』)]":
                end += 1
            boundaries.add(end)
    parts = []
    start = 0
    for end in sorted(boundaries | {len(text)}):
        if text[start:end].strip():
            parts.append(text[start:end].strip())
        start = end
    return parts


def komoran_tokens(engine, text):
    # Java reports offsets in UTF-16 units after whitespace normalization.
    chars, offsets = [], [0]
    for m in re.finditer(r"\S+", text):
        if chars:
            chars.append(" ")
            offsets.append(m.start())
        chars.append(m[0])
        for i in range(m.start(), m.end()):
            if ord(text[i]) > 0xffff:
                offsets.append(i)
            offsets.append(i+1)
    for token in engine.jki.analyze("".join(chars)).getTokenList():
        yield offsets[token.getEndIndex()], str(token.getPos())


def evaluate(paths, name, fn, details):
    rows = []
    totals = [[], [], []]
    count = 0
    elapsed = 0
    predictions = []
    def timed(text):
        nonlocal elapsed
        start = perf_counter()
        result = fn(text)
        elapsed += perf_counter() - start
        predictions.append(result)
        return result
    for path in paths:
        predictions.clear()
        before = elapsed
        with redirect_stdout(io.StringIO()):
            n, em, f1, normalized = upstream.run_evaluate(str(path), timed)
        for i, ((_, gold), pred) in enumerate(zip(upstream.load_dataset(path), predictions, strict=True)):
            details.setdefault((path.stem, i), {"정답": gold})[name] = pred
        count += n
        for acc, scores in zip(totals, (em, f1, normalized)):
            acc.extend(scores)
        rows.append((path.stem, name, len(em), n, mean(em), mean(f1), mean(normalized), (elapsed-before)*1000))
    return [("전체", name, len(totals[0]), count, *map(mean, totals), elapsed*1000), *rows]


def save(results, folder, details):
    headers = ["데이터", "분리기", "정답", "예측", "EM", "F1", "Normalized F1", "시간(ms)"]
    table = []
    with (folder / "summary.tsv").open("w", encoding="utf-8-sig", newline="") as out:
        writer = csv.writer(out, delimiter="\t")
        writer.writerow(headers)
        print(" | ".join(headers))
        for number, group in enumerate(zip(*results, strict=True)):
            best = max(row[6] for row in group)
            for row in sorted(group, key=lambda x: -x[6]):
                writer.writerow(row)
                data, name, gold, pred, em, f1, norm, ms = row
                cells = [data, name, gold, pred, f"{em:.2%}", f"{f1:.2%}", f"{norm:.2%}", f"{ms:.2f}"]
                if data == "전체":
                    print(" | ".join(map(str, cells)))
                link = "" if not number else f'<a href="#set{number}">비교</a>'
                table.append('<tr class="'+('best' if norm == best else '')+'">'+
                             ''.join(f'<td>{html.escape(str(x))}</td>' for x in cells)+f'<td>{link}</td></tr>')
    examples = []
    for number, row in enumerate(results[0][1:], 1):
        examples.append(f'<h2 id="set{number}">{html.escape(row[0])} · <a href="#top">결과표</a></h2>')
        for (data, i), outputs in details.items():
            if data != row[0]:
                continue
            gold = outputs["정답"]
            examples.append(f'<details><summary>문서 {i+1} · 정답 {len(gold)}문장 · {html.escape(gold[0][:50])}</summary>')
            for label, parts in outputs.items():
                exact = upstream.evaluate_split(gold, parts)[2]
                examples.append(f'<b>{label} · {len(parts)}문장</b><ol>')
                for part, ok in zip(parts, exact):
                    examples.append(f'<li class="{"ok" if ok else "diff"}">{html.escape(part)}</li>')
                examples.append('</ol>')
            examples.append('</details>')
    page = f"""<!doctype html><html lang="ko">
    <head><meta charset="utf-8"><title>dambi 문장 분리 평가</title>
    <style>body{{font:16px/1.6 'Malgun Gothic',sans-serif;max-width:1050px;margin:32px auto;color:#182e45}}
    table{{border-collapse:collapse;width:100%}}td,th{{text-align:right;padding:7px 11px}}
    td:first-child,td:nth-child(2){{text-align:left}}th{{background:#193b53;color:white}}
    tr:nth-child(5n+1){{border-top:2px solid #cad7df}}.best td:nth-child(7){{background:#cef3e6;font-weight:bold}}
    summary{{cursor:pointer;padding:8px}}details{{border-bottom:1px solid #ced9df}}.diff{{background:#fff0dd;color:#873708}}
    li{{overflow-wrap:anywhere}}a{{color:#00675d}}</style></head>
    <body><h1 id="top">5종 한국어 문장 분리 평가</h1>
    <p>Kiwi {__version__} · <a href="{SOURCE}">원본 평가 코드와 데이터</a> · <a href="summary.tsv">전체 수치</a></p>
    <p>EM은 정답 문장과 양 끝이 모두 일치한 비율입니다. F1은 겹치는 범위에 부분 점수를 줍니다.
    Normalized F1은 과도한 분리에 감점을 적용하며 각 그룹의 최고점을 강조했습니다.</p>
    <p>dambi와 Kiwi는 자체 분리기, Okt는 OpenKoreanText의 splitSentences를 사용합니다.
    MeCab과 Komoran은 동일한 후처리 규칙을 사용합니다. 문장부호 SF 또는 공백 앞 종결 어미 EF 뒤에서 나눕니다.</p>
    <p>초기화는 제외합니다. dambi 시간에는 프로세스 통신이, 나머지는 Python 호출과 결과 변환이 포함됩니다.
    dambi는 이 자료의 오류를 분석해 문장 경계 규칙을 조정했습니다. 이 점수는 개발용이며 새로운 문서에서의 순위나 형태소 분석 정확도를 보장하지 않습니다.</p>
    <table><thead><tr>{''.join('<th>'+h+'</th>' for h in headers)}<th>상세</th></tr></thead>
    <tbody>{''.join(table)}</tbody></table><h2>문서별 분리 결과</h2>
    <p>문서를 펼치면 다섯 결과를 볼 수 있습니다. 정답과 시작 또는 끝 위치가 다른 문장은 주황색으로 표시합니다.</p>
    {''.join(examples)}</body></html>"""
    (folder / "index.html").write_text(page, encoding="utf8")
    print(folder / "index.html")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("datasets", nargs="*", type=Path, help="한 줄에 한 문장, 문서 사이는 빈 줄")
    parser.add_argument("--split", action="store_true", help="별도 문장 분리 평가")
    parser.add_argument("-o", type=Path, help="결과 폴더")
    parser.add_argument("--bareun", action="store_true", help="Include Bareun on 127.0.0.1:5656")
    args = parser.parse_args()
    import os
    if args.bareun:
        import getpass
        if not os.getenv("BAREUN_API_KEY"):
            os.environ["BAREUN_API_KEY"] = getpass.getpass("Bareun API key: ")
        os.environ["DAMBI_BAREUN"] = "1"
    if args.o is None:
        args.o = HERE / "results" / ("boundaries" if args.split else "morphology")
    paths = args.datasets or sorted(DATA.glob("*.txt"))
    if not paths or len({p.stem for p in paths}) != len(paths):
        parser.error("평가 파일이 없거나 파일 이름이 중복됩니다.")
    if not args.split:
        from quality import generate
        generate(HERE / "gold.tsv", paths, args.o, deduplicate=False)
        return
    for path in paths:
        if not path.is_file() or not path.read_text(encoding="utf8").strip() or any(
                not text.strip() for text, _ in upstream.load_dataset(path)):
            parser.error(f"빈 문서 또는 잘못된 입력 파일입니다. {path}")
    args.o.mkdir(parents=True, exist_ok=True)
    details = {}
    results = []
    def run(name, fn):
        fn("워밍업 문장입니다. 다음 문장입니다.")
        results.append(evaluate(paths, name, fn, details))
    with dambi() as split:
        run("dambi", split)
    mecab = MeCab()
    run("MeCab", lambda s: pos_split(s, ((m.span.end, m.feature.pos) for m in mecab.parse(s))))
    kiwi = Kiwi()
    run("Kiwi", lambda text: [s.text for s in kiwi.split_into_sents(text, normalize_coda=True)])
    jvm = str(JAVA_HOME / "bin/server/jvm.dll")
    Okt(jvmpath=jvm)
    okt = jpype.JClass("org.openkoreantext.processor.OpenKoreanTextProcessorJava")
    run("Okt", lambda s: [str(part.text()) for part in okt.splitSentences(s)] or [s])
    komoran = Komoran(jvmpath=jvm)
    run("Komoran", lambda s: pos_split(s, komoran_tokens(komoran, s)))
    if os.getenv("DAMBI_BAREUN") == "1":
        import bareun_local
        engine = bareun_local.client()
        run("Bareun", lambda text: [s.text.content for s in bareun_local.tag(engine, text, True).sentences()])
    save(results, args.o, details)


if __name__ == "__main__":
    main()
