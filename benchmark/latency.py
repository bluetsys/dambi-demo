"""Measure one sentence per call, with a fresh process for each analyzer."""
import argparse
import os
import csv
import re
import subprocess
import sys
from pathlib import Path
from time import perf_counter_ns as now

import numpy as np

HERE = Path(__file__).resolve().parent
NAMES = ("dambi", "MeCab", "Kiwi", "Okt", "Komoran")
if os.getenv("DAMBI_BAREUN") == "1":
    NAMES += ("Bareun",)
BASE = [
    "우분투 서버 환경에서 한국어 형태소 분석기의 처리 속도와 지연 시간을 정밀하게 측정합니다.",
    "신조어와 오탈자가 섞인 비정형 텍스트에서도 일관된 품사 태깅 결과를 유지하는지 확인합니다.",
    "대규모 뉴스 데이터 수집 파이프라인에서는 초당 처리량(Throughput)과 메모리 점유율이 핵심 지표입니다.",
    "제네시스와 그랜저 같은 고유명사 및 복합명사 분리 정확도는 검색 품질에 직접적인 영향을 줍니다.",
]


def load_analyzer(name):
    if name == "Bareun":
        import bareun_local
        start = now()
        engine = bareun_local.client()
        return lambda text: bareun_local.pos(engine,text), start
    if name == "MeCab":
        from mecab import MeCab
        factory = MeCab
    elif name == "Kiwi":
        from kiwipiepy import Kiwi
        factory = lambda: Kiwi(num_workers=1)
    else:
        from konlpy.tag import Komoran, Okt
        from jdk4py import JAVA_HOME
        jvm = str(JAVA_HOME / "bin/server/jvm.dll")
        factory = lambda: (Okt if name == "Okt" else Komoran)(jvmpath=jvm)
    start = now()
    engine = factory()
    analyze = (lambda s: [(t.form, t.tag) for t in engine.tokenize(s)]) if name == "Kiwi" else engine.pos
    if name == "Komoran":
        def analyze(line):
            try:
                return engine.pos(line)
            except UnicodeDecodeError:
                # KoNLPy may return separate surrogate halves for an emoji.
                tokens = []
                for chunk in re.split(r"([\U00010000-\U0010ffff])", line):
                    if chunk:
                        tokens.extend([(chunk, "SW")] if ord(chunk[0])>65535 else engine.pos(chunk))
                return tokens
    return analyze, start


def worker(name):
    lines = sys.stdin.read().splitlines()
    analyze, start = load_analyzer(name)
    analyze("워밍업 문장입니다.")
    init = now() - start
    samples = []
    start = now()
    for line in lines:
        t = now()
        analyze(line)
        samples.append(now() - t)
    total = now() - start
    print(init, total, *samples, sep="\n")


def measure(name, data, n, words):
    cmd = ([HERE.parent / "dambi.exe", "--latency"] if name == "dambi" else
           [sys.executable, "-X", "utf8", __file__, "--worker", name])
    proc = subprocess.run(cmd, input=data, capture_output=True, encoding="utf8", errors="replace")
    if proc.returncode:
        raise RuntimeError(proc.stderr.strip() or proc.stdout[-500:])
    values = proc.stdout.splitlines()
    if len(values) != n + 2:
        raise ValueError(f"측정값 개수 오류 {len(values)} / {n+2}  {proc.stdout[:120]}")
    init, total, *samples = map(int, values)
    p95, p99 = np.percentile(samples, [95, 99]) / 1e6
    sec = total / 1e9
    return (name, init / 1e9, sec, n / sec, words / sec, p95, p99)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input", nargs="?", type=Path)
    parser.add_argument("--repeat", type=int, help="입력 전체 반복 횟수 (샘플 2500, 파일 1)")
    parser.add_argument("-o", "--output", type=Path, default=HERE / "results" / "latency.tsv")
    parser.add_argument("--worker", choices=NAMES[1:], help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.worker:
        return worker(args.worker)
    if args.input and args.input.resolve() == args.output.resolve():
        parser.error("입력과 출력 파일을 구분하세요.")
    lines = BASE if not args.input else [s.strip() for s in
            args.input.read_text(encoding="utf-8-sig").splitlines() if s.strip()]
    repeat = args.repeat if args.repeat is not None else (1 if args.input else 2500)
    if not lines or repeat < 1:
        parser.error("한 문장 이상, 반복 횟수 1 이상이 필요합니다.")
    lines = lines * repeat
    data = "\n".join(lines) + "\n"
    n, words = len(lines), sum(len(s.split()) for s in lines)
    print(f"{n:,}문장 / {words:,}어절 / 서로 다른 문장 {len(set(lines)):,}개")
    fields = ["분석기", "초기화(s)", "총소요(s)", "문장/초", "어절/초", "P95(ms)", "P99(ms)"]
    print(" | ".join(fields), flush=True)
    rows = []
    for name in NAMES:
        try:
            row = measure(name, data, n, words)
        except (RuntimeError, ValueError, OSError) as exc:
            print(f"{name} 측정 실패  {exc}", file=sys.stderr)
            continue
        rows.append(row)
        print("{:<7} | {:9.5f} | {:9.5f} | {:10,.0f} | {:10,.0f} | {:7.4f} | {:7.4f}".format(*row), flush=True)
    if rows:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f, delimiter="\t")
            writer.writerow(fields + ["문장 수", "어절 수", "입력", "반복"])
            for row in rows:
                writer.writerow([*row, n, words, args.input or "기본 4문장", repeat])
        print(args.output)
    if len(rows) != len(NAMES):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
