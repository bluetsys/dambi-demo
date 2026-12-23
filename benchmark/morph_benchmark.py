"""Compare dambi and MeCab morphology, separate from sentence splitting."""
import argparse
import csv
import subprocess
from pathlib import Path
from statistics import median
from time import perf_counter_ns

from mecab import MeCab

HERE = Path(__file__).resolve().parent


def cpp_rows(lines, repeat):
    proc = subprocess.run(
        [HERE.parent / "dambi.exe", "--benchmark", str(repeat)],
        input="\n".join(lines)+"\n", encoding="utf-8", capture_output=True,
    )
    if proc.returncode:
        raise RuntimeError(proc.stderr.strip() or f"dambi.exe exit {proc.returncode}")
    times = proc.stderr.splitlines()
    if len(times) != repeat + 1 or not all(t.isdigit() for t in times):
        raise RuntimeError("dambi.exe의 속도 측정 응답이 없습니다. 배포본의 실행 파일과 사전을 확인하세요.")
    rows, tokens = [], []
    for row in proc.stdout.splitlines():
        if not row:
            rows.append(tokens)
            tokens = []
        else:
            tokens.append(tuple(row.rsplit("/", 1)))
    if tokens or len(rows) != len(lines):
        raise ValueError("dambi 문장 수가 입력과 다릅니다.")
    return rows, list(map(int, times))


def mecab_rows(lines, repeat):
    start = perf_counter_ns()
    mecab = MeCab()
    times = [perf_counter_ns() - start]
    rows = [list(mecab.pos(line)) for line in lines]
    for _ in range(repeat):
        start = perf_counter_ns()
        for line in lines:
            mecab.pos(line)
        times.append(perf_counter_ns() - start)
    return rows, times


def speed_report(path, lines, results):
    n = len(lines)
    chars = sum(map(len, lines))
    print(f"\n속도 측정 | {n:,}문장 · {chars:,}자 | 예열 1회 후 {len(results['dambi'])-1}회 중앙값")
    with path.open("w", encoding="utf-8-sig", newline="") as out:
        writer = csv.writer(out, delimiter="\t")
        writer.writerow(["분석기", "회차", "문장 수", "글자 수", "초기화(ms)", "분석(ms)", "문장당(ms)", "문장/초", "글자/초"])
        for name, (init, *runs) in results.items():
            middle = median(runs)
            for label, ns in [*enumerate(runs, 1), ("중앙값", middle)]:
                seconds = ns / 1e9
                writer.writerow([name, label, n, chars, init/1e6, ns/1e6, ns/1e6/n,
                                 round(n/seconds, 2), round(chars/seconds, 2)])
            seconds = middle / 1e9
            print(f"{name}  초기화 {init/1e6:.2f} ms | 분석 {seconds*1000:.2f} ms | "
                  f"문장당 {seconds*1000/n:.4f} ms | {n/seconds:,.0f} 문장/초 | {chars/seconds:,.0f} 자/초")
    print(path)


def matches(a, b):
    # Longest common subsequence preserves order across splits and merges.
    prev = [0] * (len(b) + 1)
    for x in a:
        cur = [0]
        for j, y in enumerate(b):
            cur.append(prev[j] + 1 if x == y else max(prev[j + 1], cur[-1]))
        prev = cur
    return prev[-1]


def render(tokens):
    return " ".join(f"{word}/{tag}" for word, tag in tokens)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input", nargs="?", type=Path, default=HERE / "sentence_split" / "testset" / "sample.txt")
    parser.add_argument("-o", "--output", type=Path, default=HERE / "results" / "comparison.tsv")
    parser.add_argument("--repeat", type=int, default=5, help="예열 후 분석 반복 횟수 (기본 5)")
    args = parser.parse_args()
    if args.repeat < 1:
        parser.error("--repeat 값은 1 이상이어야 합니다.")
    speed_path = args.output.with_suffix(".speed.tsv")
    if args.input.resolve() in (args.output.resolve(), speed_path.resolve()):
        parser.error("입력과 출력 파일을 구분하세요.")
    lines = [s.strip() for s in args.input.read_text(encoding="utf-8-sig").splitlines() if s.strip()]
    if not lines:
        parser.error("비어 있는 입력입니다.")
    analyses, cpp_times = cpp_rows(lines, args.repeat)
    references, mecab_times = mecab_rows(lines, args.repeat)
    exact = common = size = unknown = 0
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8-sig", newline="") as out:
        writer = csv.writer(out, delimiter="\t")
        writer.writerow(["문장", "전체 일치", "공통 형태소 수", "dambi 수", "MeCab 수", "dambi", "MeCab"])
        for line, cpp, ref in zip(lines, analyses, references, strict=True):
            count = matches(cpp, ref)
            exact += cpp == ref
            common += count
            size += len(cpp) + len(ref)
            unknown += sum(tag == "UNK" for _, tag in cpp)
            writer.writerow([line, int(cpp == ref), count, len(cpp), len(ref), render(cpp), render(ref)])
    print(f"문장 전체 일치 {exact}/{len(lines)} ({exact/len(lines):.2%})")
    print(f"형태소·품사 F1 {2*common/size:.2%}" if size else "비교할 형태소 없음")
    print(f"dambi 미등록 형태소 {unknown}개")
    print(args.output)
    speed_report(speed_path, lines, {"dambi": cpp_times, "MeCab": mecab_times})


if __name__ == "__main__":
    main()
