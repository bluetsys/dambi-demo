# dambi 한국어 형태소 분석기

dambi는 한국어 문장을 형태소로 나누고 각 형태소의 품사를 표시하는 Windows x64용 명령줄 프로그램입니다. 기본 사전과 사용자 사전을 로컬에서 읽습니다. Python, Node.js, Java를 설치하거나 인터넷에 연결할 필요가 없습니다.

## 처음 실행하기

1. ZIP 파일을 받았다면 먼저 **모두 압축 풀기**를 선택합니다.
2. `dambi.exe`와 `lexicon-1.bin`부터 `lexicon-4.bin`까지 사전 파일 네 개가 있는 폴더를 파일 탐색기에서 엽니다.
3. 주소 표시줄에 `powershell`을 입력하고 Enter를 누릅니다.
4. 아래 명령을 실행합니다.

```powershell
.\dambi.exe "우분투에서 형태소 분석기를 설치합니다."
```

사전은 네 파일로 나뉘어 있습니다. 실행할 때 자동으로 읽으므로 직접 합칠 필요가 없습니다. 업데이트할 때는 새 폴더에 압축을 풀고 기존 `user.txt`만 옮기세요.

기본 표에는 어절, 형태소, 품사 태그, 한글 품사명과 분석 근거가 표시됩니다. 확률을 계산하지 않는 항목은 `-`로 표시됩니다.

### 간단히 보기

```powershell
.\dambi.exe --plain "우분투에서 형태소 분석기를 설치합니다."
```

```text
우분투에서    우분투/NNP + 에서/JKB
형태소        형태소/NNG
분석기를      분석기/NNG + 를/JKO
설치합니다    설치/NNG + 하/XSV + ㅂ니다/EF
.             ./SF
```

태그 NNP는 고유 명사, NNG는 일반 명사, JKB와 JKO는 각각 부사격 조사와 목적격 조사입니다. XSV는 동사 파생 접미사, EF는 종결 어미, SF는 문장 종결 부호입니다. 사전과 규칙으로 분석하지 못한 형태는 UNK로 표시됩니다.

### 여러 문장 입력하기

인수 없이 `.\dambi.exe`를 실행하면 한 줄씩 입력할 수 있습니다. Enter를 누를 때마다 결과가 표시됩니다. 종료하려면 빈 줄에서 Ctrl+Z를 누르고 Enter를 누릅니다.

### 문장 단위로 나누기

```powershell
.\dambi.exe --split "안녕하세요 오늘 날씨가 좋네요 어디 가세요?"
```

### UTF-8 텍스트 파일 처리하기

같은 폴더에 `input.txt`를 두고 아래 명령을 실행합니다. 기존 `output.txt`는 덮어쓰므로 필요하면 출력 이름을 바꾸세요.

```powershell
$OutputEncoding = [Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
Get-Content -LiteralPath .\input.txt -Encoding UTF8 | .\dambi.exe --plain | Set-Content -LiteralPath .\output.txt -Encoding UTF8
```

## 사용자 사전

`user.txt`를 UTF-8로 열어 한 줄에 한 단어씩 추가하고 dambi를 다시 실행합니다. 띄어쓰기 없는 완성형 한글 명사를 지원합니다. 품사를 생략하면 NNG로 처리합니다. 주석은 줄 첫 칸에 `#`을 붙입니다.

```text
자연어처리
우분투 NNP
```

사전에 등록한 고유명사는 같은 표기의 일반 명사보다 우선할 수 있습니다. 문맥에 따라 여러 뜻으로 쓰이는 단어는 등록 후 예문으로 확인하세요. 새 배포본으로 교체할 때는 수정한 `user.txt`를 따로 보관하세요.

## 성능 테스트

[성능 결과표와 대화형 차트](index.html)는 브라우저로 열 수 있습니다. [속도 측정 원본 표](performance.tsv)는 Excel 등에서 열 수 있습니다. 아래 수치는 사전을 분할하기 전 측정한 결과입니다.

2026년 12월 23일 11시 29분 36초 한국시간에 Windows 11 Pro, Intel Core i9-13900K, RAM 128 GB 환경에서 1,223문장, 13,495어절을 처리했습니다.

| 분석기 | 초기화(ms) | 분석(ms) | 문장/초 | 어절/초 | P95(ms) | P99(ms) |
|---|---:|---:|---:|---:|---:|---:|
| dambi | 0.43 | 42.22 | 28,969 | 319,657 | 0.1152 | 0.2547 |
| MeCab | 0.62 | 162.95 | 7,506 | 82,819 | 0.3012 | 0.4793 |
| Komoran | 1,036.13 | 456.36 | 2,680 | 29,571 | 0.9550 | 1.6517 |
| Kiwi | 1,355.63 | 460.88 | 2,654 | 29,281 | 0.8902 | 1.4224 |
| Okt | 1,416.54 | 803.69 | 1,522 | 16,791 | 1.7630 | 3.8039 |

초기화에 첫 예열을 포함했습니다. dambi는 C++ 내부 분석 구간을 측정했고, 나머지는 Python 호출과 결과 변환 시간이 포함됩니다. P95와 P99는 문장별 처리 시간의 95·99백분위수입니다. 실제 처리량은 입력 길이와 실행 환경에 따라 달라집니다. 품질 표는 개발에 사용한 별도 참조 예문 40개에 대한 결과입니다.

## 다섯 분석기 직접 비교하기

[benchmark.py](benchmark/benchmark.py)는 dambi, MeCab, Kiwi, Okt, Komoran에 같은 문장을 입력해 형태소와 품사, 처리 속도를 비교합니다. 벤치마크를 실행할 때만 Python 환경이 필요합니다. Windows x64에서 uv와 Python 3.12로 확인했습니다.

`dambi.exe`가 있는 폴더에서 PowerShell을 열고 처음 한 번만 환경을 준비하세요. Java 런타임도 함께 설치됩니다.

```powershell
uv venv --python 3.12 benchmark\.venv
uv pip install --python benchmark\.venv\Scripts\python.exe -r benchmark\requirements.txt
```

아래 명령으로 측정한 뒤 보고서를 열 수 있습니다.

```powershell
.\benchmark\.venv\Scripts\python.exe -X utf8 benchmark\benchmark.py
Start-Process .\benchmark\results\morphology\index.html
```

기본 실행은 [참조 예문 40개](benchmark/gold.tsv)로 품질을 채점하고 Kiwi 공개 예문 1,223개로 속도를 측정합니다. 참조 예문은 dambi 개발에도 사용했으므로 새로운 문장에서는 결과가 달라질 수 있습니다. 실행할 때마다 `benchmark/results/morphology/`에 다음 파일을 갱신합니다.

| 파일 | 내용 |
|---|---|
| `index.html` | 환경, 측정 시각, 차트와 문장별 비교 |
| `summary.tsv` | 유형별 형태·품사 F1, 명사·고유명사 F1, 문장 일치율 |
| `details.tsv` | 입력 문장과 참조 정답, 다섯 분석기의 출력 |
| `performance.tsv` | 초기화 시간, 처리량, P95와 P99 |

직접 준비한 UTF-8 파일로 측정하려면 한 줄에 한 문장씩 저장하고 `benchmark.py` 뒤에 파일 경로를 붙이세요. 속도 측정과 출력 비교에 이 문장들을 사용하며 품질 채점 기준은 `gold.tsv`로 유지합니다. 문장 분리만 평가하려면 `--split` 옵션을 사용하세요. 이 결과는 `benchmark/results/boundaries/`에 저장됩니다.

## 실행에 문제가 있을 때

- 창이 바로 닫히면 PowerShell에서 위 명령으로 실행하세요.
- 사전 오류가 발생하면 같은 배포본에서 받은 `lexicon-1.bin`, `lexicon-2.bin`, `lexicon-3.bin`, `lexicon-4.bin`이 모두 `dambi.exe` 옆에 있는지 확인하세요.
- 사용자 사전 오류가 나오면 파일 인코딩과 품사 표기(NNG 또는 NNP)를 확인하세요.

## 자료 출처

기본 어휘는 국립국어원의 표준국어대사전, 우리말샘, 한국어기초사전에서 추출했습니다. 추가 어휘에는 국사편찬위원회 한국근현대인물자료, 한국학중앙연구원 한국역대인명정보, 국민연금공단 가입 사업장 내역, 소상공인시장진흥공단 상가 정보, 국가데이터처 우편번호 자료, 법정동코드, 한국소비자원 생필품 가격 정보, 한국영상자료원 KMDb 영화정보 키워드를 사용했습니다.

[Kiwi의 문장 분리 벤치마크](https://github.com/bab2min/kiwipiepy/tree/bfd22dc84ea73482238c3fb121c1dc711ad43e70/benchmark/sentence_split)를 바탕으로 다섯 분석기의 비교 코드를 작성했습니다. 원본 평가 코드와 [데이터 설명](benchmark/sentence_split/README.md), [라이선스](benchmark/sentence_split/LICENSE.txt)는 `benchmark/sentence_split/`에 포함했습니다. 형태소·품사 채점은 [quality.py](benchmark/quality.py), 속도 측정은 [latency.py](benchmark/latency.py)에서 처리합니다.
