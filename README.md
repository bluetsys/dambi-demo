# dambi 한국어 형태소 분석기

dambi는 한국어 문장을 형태소로 나누고 각 형태소의 품사를 표시하는 Windows x64용 명령줄 프로그램입니다. 기본 사전과 사용자 사전을 로컬에서 읽습니다. Python, Node.js, Java를 설치하거나 인터넷에 연결할 필요가 없습니다.

## 명령어 한눈에 보기

아래 표는 이 폴더의 Windows 배포본 `dambi.exe`를 기준으로 합니다. 예제는 PowerShell에서 실행합니다. 대괄호 안의 입력은 생략할 수 있습니다. 한 번 실행할 때 한 가지 모드를 선택하세요.

| 용도 | 명령 형식 | 결과 |
|---|---|---|
| [기본 분석](#기본-분석) | `.\dambi.exe [문장 ...]` | 어절별 형태소·품사·출처 표 |
| [간략 분석](#간단히-보기) | `.\dambi.exe --plain [문장 ...]` | 표면형과 분석 결과를 탭으로 구분 |
| [문장 분리](#문장-단위로-나누기) | `.\dambi.exe --split [문서 ...]` | 문장마다 한 줄 |
| [문서별 문장 분리](#문서별-경계-유지하기) | `.\dambi.exe --split-stream [문서 ...]` | 문서 끝에 빈 줄 추가 |
| [지연 시간 측정](#문장별-지연-시간) | `.\dambi.exe --latency` | 초기화·전체·입력 줄별 시간 |
| [반복 측정](#반복-분석-시간) | `.\dambi.exe --benchmark 횟수` | 형태소 목록과 회차별 측정 시간 |
| [단일 사전 생성](#바이너리-사전-만들기) | `.\dambi.exe --compile` | 실행 파일 옆에 `lexicon.bin` 생성 |
| [분할 사전 생성](#바이너리-사전-만들기) | `.\dambi.exe --compile-parts` | 실행 파일 옆의 `deploy` 하위 폴더에 사전 4개 생성 |

[파일 입출력](#utf-8-텍스트-파일-처리하기) · [사용자 사전](#사용자-사전) · [품사 태그](#품사-태그) · [성능 결과](#성능-테스트) · [문제 해결](#실행에-문제가-있을-때)

> **버전 차이**　개발본의 `--space`(띄어쓰기 교정)와 `--join`(형태소 재결합)은 이 배포본에 없습니다. 이 배포본은 `--help`를 포함해 인식하지 못한 옵션을 일반 입력 문장으로 처리할 수 있습니다. 바른을 포함한 분석기 비교 옵션은 아래 Python 측정 도구에서 사용합니다.

## 처음 실행하기

1. ZIP 파일을 받았다면 먼저 **모두 압축 풀기**를 선택합니다.
2. `dambi.exe`와 `lexicon-1.bin`부터 `lexicon-4.bin`까지 사전 파일 네 개가 있는 폴더를 파일 탐색기에서 엽니다.
3. 주소 표시줄에 `powershell`을 입력하고 Enter를 누릅니다.
4. 아래 명령을 실행합니다.

```powershell
.\dambi.exe "우분투에서 형태소 분석기를 설치합니다."
```

사전은 네 파일로 나뉘어 있습니다. 실행할 때 자동으로 읽으므로 직접 합칠 필요가 없습니다. 업데이트할 때는 새 폴더에 압축을 풀고 기존 `user.txt`만 옮기세요.

### 기본 분석

```powershell
.\dambi.exe "나는 학교에 갔어요."
```

```text
번호  어절     형태  태그  품사                    확률(%)  출처
1     나는     나    NP    대명사                  -        한국어기초사전
               는    JX    보조사                  -        분석 규칙
      학교에   학교  NNG   일반 명사               -        한국어기초사전
               에    JKB   부사격 조사             -        분석 규칙
      갔어요.  가    VV    동사                    -        한국어기초사전
               았    EP    선어말 어미             -        분석 규칙
               어요  EF    종결 어미               -        분석 규칙
               .     SF    마침표, 물음표, 느낌표  -        문자 규칙
```

- **번호**는 입력 인수 또는 입력 줄의 순서입니다. 한 줄에 여러 문장을 넣으면 같은 번호로 묶입니다.
- **어절**은 공백으로 구분한 원문입니다. 같은 어절의 두 번째 형태소부터는 어절 칸이 비어 있습니다.
- **형태**는 분석된 형태소입니다. 예를 들어 `갔어요`는 어간 `가`, 과거를 나타내는 `았`, 종결 어미 `어요`로 복원합니다.
- **태그·품사**는 품사 기호와 한국어 설명입니다. **출처**에는 표제어 사전, 사용자 사전, 분석 규칙, 문자 규칙 또는 미등록 여부가 표시됩니다.
- **확률(%)**의 `-`는 확률을 계산하지 않았다는 뜻입니다. 사전 우선순위와 규칙으로 선택한 분석 한 가지를 출력합니다.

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

공백이 있는 문장은 따옴표로 묶습니다. 여러 인수를 넘기면 왼쪽부터 처리합니다.

```powershell
.\dambi.exe "나는 학교에 갔어요." "학생이 웃는다."
.\dambi.exe --plain "나는 하늘을 나는 새를 보았다."
```

두 번째 예문에서 첫 번째 `나는`은 `나/NP + 는/JX`, 두 번째는 `날/VV + 는/ETM`으로 분석합니다. 문맥 규칙은 일부 표현에만 적용되므로 동형어와 신조어에서는 결과를 확인하세요.

기본 모드, `--plain`, `--split`, `--split-stream`은 문장 인수를 생략하면 표준 입력을 줄 단위로 읽습니다. 인수를 지정하면 그 인수들만 처리하고 종료합니다. `--plain`은 원문과 분석을 탭 하나로 구분하며 마침표 등도 별도 행으로 출력합니다. 입력 사이에 빈 줄을 추가하지 않습니다.

### 문장 단위로 나누기

```powershell
.\dambi.exe --split "안녕하세요 오늘 날씨가 좋네요 어디 가세요?"
```

```text
안녕하세요
오늘 날씨가 좋네요
어디 가세요?
```

`--split`은 문장 경계를 찾아 한 문장씩 출력합니다. 원문에 형태소 태그를 붙이지 않습니다. 마침표·따옴표·종결 표현 등을 규칙으로 판단하므로 구어체나 문장 부호가 없는 글은 잘못 나뉠 수 있습니다.

### 문서별 경계 유지하기

`--split-stream`은 인수 하나 또는 표준 입력 한 줄을 문서 하나로 보고, 문서마다 마지막에 빈 줄 하나를 출력한 뒤 바로 전송합니다. 여러 문서를 연속 처리하는 프로그램에서는 이 빈 줄을 응답 끝으로 읽으면 됩니다.

```powershell
.\dambi.exe --split-stream "안녕하세요 오늘 날씨가 좋네요 어디 가세요?" "나는 학교에 갔어요."
```

```text
안녕하세요
오늘 날씨가 좋네요
어디 가세요?

나는 학교에 갔어요.

```

### UTF-8 텍스트 파일 처리하기

같은 폴더에 `input.txt`를 두고 아래 명령을 실행합니다. 기존 `output.txt`는 덮어쓰므로 필요하면 출력 이름을 바꾸세요.

```powershell
$OutputEncoding = [Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
Get-Content -LiteralPath .\input.txt -Encoding UTF8 | .\dambi.exe --plain | Set-Content -LiteralPath .\output.txt -Encoding UTF8
```

실행 파일은 인수로 받은 파일명을 일반 문자열로 분석합니다. 파일의 **내용**을 처리할 때는 위처럼 표준 입력으로 보내세요. PowerShell에서 한글이 깨지면 위의 UTF-8 인코딩 설정을 먼저 실행합니다.

문장 분리 후 문장별 분석표가 필요하면 두 모드를 파이프로 연결할 수 있습니다.

```powershell
Get-Content -LiteralPath .\input.txt -Encoding UTF8 | .\dambi.exe --split | .\dambi.exe
```

### 품사 태그

| 구분 | 태그와 뜻 |
|---|---|
| 체언 | `NNG` 일반 명사 · `NNP` 고유 명사 · `NNB` 의존 명사 · `NP` 대명사 · `NR` 수사 |
| 용언·지정사 | `VV` 동사 · `VA` 형용사 · `VX` 보조 용언 · `VCP` 긍정 지정사 |
| 수식언·독립언 | `MM` 관형사 · `MAG` 일반 부사 · `IC` 감탄사 |
| 조사 | `JKS` 주격 · `JKO` 목적격 · `JKB` 부사격 · `JKG` 관형격 · `JX` 보조사 · `JC` 접속 조사 |
| 어미 | `EP` 선어말 · `EF` 종결 · `EC` 연결 · `ETM` 관형형 전성 · `ETN` 명사형 전성 |
| 접미사 | `XSN` 명사 파생 · `XSV` 동사 파생 |
| 문자·기호 | `SL` 영문 · `SN` 숫자 · `SF` 마침표·물음표·느낌표 · `SY` 기타 기호 |
| 미등록 | `UNK` 사전과 규칙으로 분석하지 못한 형태 |

## 사용자 사전

`user.txt`를 UTF-8로 열어 한 줄에 한 단어씩 추가하고 dambi를 다시 실행합니다. 띄어쓰기 없는 완성형 한글 명사를 지원합니다. 품사를 생략하면 NNG로 처리합니다. 주석은 줄 첫 칸에 `#`을 붙입니다.

```text
자연어처리
우분투 NNP
```

사전에 등록한 고유명사는 같은 표기의 일반 명사보다 우선할 수 있습니다. 문맥에 따라 여러 뜻으로 쓰이는 단어는 등록 후 예문으로 확인하세요. 새 배포본으로 교체할 때는 수정한 `user.txt`를 따로 보관하세요.

단어와 태그는 공백 또는 탭으로 구분합니다. 앞에 들여쓰기를 넣지 마세요. `NNG`와 `NNP` 이외의 태그, 영문·숫자·공백이 들어간 단어 또는 줄 끝 설명이 있으면 사전 로딩이 실패할 수 있습니다. 주석은 별도 줄에 작성합니다. 프로그램을 실행 중이라면 종료했다 다시 시작하세요. 사용자 사전 변경만으로는 바이너리를 다시 만들 필요가 없습니다.

예를 들어 `user.txt`에 아래 한 줄을 등록합니다.

```text
바른테스트 NNP
```

```powershell
.\dambi.exe --plain "바른테스트는"
```

```text
바른테스트는    바른테스트/NNP + 는/JX
```

## 실행 파일로 성능 측정하기

아래 두 명령은 dambi만 측정합니다. **입력은 표준 입력으로만** 받습니다. 줄마다 문장 하나를 넣으세요. 두 모드 모두 모든 줄을 메모리에 모으고 입력 종료 후 측정을 시작합니다. 대화형으로 입력했다면 Ctrl+Z와 Enter로 끝냅니다. 큰 파일은 적당한 크기로 나누세요.

측정 단위는 나노초(ns)입니다. 밀리초(ms)는 1,000,000으로, 초는 1,000,000,000으로 나눕니다. 프로세스 실행 전체에 걸린 시간과 내부 분석 시간은 다릅니다.

### 문장별 지연 시간

```powershell
$OutputEncoding = [Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$sentences = @("나는 학교에 갔어요.", "학생이 웃는다.")
$ns = @($sentences | .\dambi.exe --latency)
if ($LASTEXITCODE -ne 0) { throw "측정 실패" }
"초기화 {0:N3} ms" -f ([double]$ns[0] / 1e6)
"전체 분석 {0:N3} ms" -f ([double]$ns[1] / 1e6)
for ($i = 0; $i -lt $sentences.Count; $i++) {
    "{0:N3} ms  {1}" -f ([double]$ns[$i + 2] / 1e6), $sentences[$i]
}
```

표준 출력에는 제목 없이 정수만 나옵니다. 입력이 N줄이면 출력은 N+2줄입니다.

| 출력 위치 | 의미 |
|---|---|
| 첫 줄 | 사전 로딩과 예열 문장 한 건의 분석 시간 |
| 둘째 줄 | 입력 전체를 한 번 순서대로 처리한 시간 |
| 셋째 줄부터 | 입력 순서대로 각 줄의 분석 시간 |

### 반복 분석 시간

`--benchmark` 뒤에 1 이상의 정수를 지정합니다. 다음 예제는 두 문장을 한 묶음으로 5회 반복합니다.

```powershell
$OutputEncoding = [Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
@("나는 학교에 갔어요.", "학생이 웃는다.") |
    .\dambi.exe --benchmark 5 2> .\timing.txt |
    Set-Content -LiteralPath .\tokens.txt -Encoding UTF8
if ($LASTEXITCODE -ne 0) { throw "반복 측정 실패" }
Get-Content -LiteralPath .\timing.txt
```

| 스트림 | 예제 파일 | 내용 |
|---|---|---|
| 표준 출력 | `tokens.txt` | 예열 시 입력 전체의 형태소를 한 번만 출력합니다. 한 줄에 `형태/태그` 하나를 쓰고 입력 줄 사이를 빈 줄로 구분합니다. |
| 표준 오류 | `timing.txt` | 성공 시 첫 줄은 사전 로딩 시간, 이후 각 줄은 입력 전체의 회차별 시간입니다. 5회라면 총 6개 수치입니다. 실패 시 오류 설명이 기록됩니다. |

파일은 덮어씁니다. 숫자만 가공할 때는 종료 코드를 먼저 확인하세요. Windows PowerShell 버전에 따라 `2>`가 오류 스트림에 설명을 더할 수 있습니다. 순수한 숫자 파일이 필요하면 UTF-8(BOM 없음) 입력 파일을 준비하고 명령 프롬프트(cmd.exe)에서 아래처럼 실행하세요.

```bat
dambi.exe --benchmark 5 < input.txt > tokens.txt 2> timing.txt
```

## 바이너리 사전 만들기

**일반 사용자는 이 단계를 건너뛰세요.** 배포용 `.bin` 파일만으로는 생성할 수 없습니다. 원본 `lexicon.tsv`가 필요하고 `proper.tsv`가 있으면 함께 읽습니다. 기존 바이너리와 같은 이름의 파일을 교체할 수 있으므로 사전 제작용 별도 폴더에 `dambi.exe`와 원본 TSV를 복사한 뒤 작업하세요.

### 원본 TSV 형식

UTF-8(BOM 없음)으로 저장하고 머리글 없이 탭으로 열을 구분합니다. 열은 표제어, 품사 태그, 정수 우선순위, 선택적인 활용형들 순서입니다. 동사·형용사 기본형은 `다`로 끝나야 합니다. 다음은 파일 형식을 보여 주는 소규모 예입니다.

```text
학생	NNG	0
학교	NNG	0
읽다	VV	0	읽어
예쁘다	VA	0	예뻐
오늘	MAG	0
가다	VV	0	가
```

### 생성 명령과 경로

| 명령 | 실행 파일 위치를 기준으로 한 출력 | 사용 방법 |
|---|---|---|
| `.\dambi.exe --compile` | `.\lexicon.bin` | 단일 사전으로 사용합니다. |
| `.\dambi.exe --compile-parts` | `.\deploy\lexicon-1.bin` ~ `.\deploy\lexicon-4.bin` | 네 파일을 같은 배포본의 실행 파일과 함께 둡니다. |

두 명령 모두 문장 인수 없이 실행합니다. 생성 후 검증한 파일명과 항목 수가 `entries verified`로 표시됩니다. `--compile-parts`는 실행 파일과 `user.txt`를 복사하지 않습니다. 예를 들어 `C:\work\deploy\dambi.exe`로 분할 사전을 만들면 출력 위치는 `C:\work\deploy\deploy\`입니다.

### 사전 선택과 원본 확인

- 사전 경로는 현재 작업 폴더가 아니라 **실행 파일이 있는 폴더**를 기준으로 정합니다.
- `lexicon.bin`이 있으면 먼저 확인합니다. 단일 사전이 없고 `lexicon.tsv`가 있으면 원본을 읽습니다. 둘 다 없으면 네 개의 분할 파일을 사용합니다. 서로 다른 버전의 파일을 섞지 마세요.
- 원본 TSV가 있는 폴더에서만 환경 변수 `MORPH_FORCE_TSV`를 사용하세요. 값이 설정돼 있으면 바이너리를 건너뜁니다. 다음 예제는 실행 후 이전 설정을 복원합니다.

```powershell
$previous = $env:MORPH_FORCE_TSV
try {
    $env:MORPH_FORCE_TSV = "1"
    .\dambi.exe --plain "학생이 학교에 갔어요."
} finally {
    $env:MORPH_FORCE_TSV = $previous
}
```

### 종료 코드와 오류 메시지

PowerShell에서는 실행 직후 `$LASTEXITCODE`를 확인합니다. 정상 종료는 `0`, 프로그램이 처리한 실행 오류는 `1`입니다. 분석 결과에 `UNK`가 있는 것 자체는 실행 오류가 아닙니다.

| 오류 또는 증상 | 확인할 내용 |
|---|---|
| `Expected positive repeat count` | `--benchmark`의 반복 횟수를 1 이상의 정수로 지정합니다. |
| `Check lexicon.tsv or run node prepare.cjs` | 사전 제작 시 원본 TSV 위치와 내용을 확인합니다. 배포본 사용 시 불필요한 `MORPH_FORCE_TSV` 설정이 있는지 확인합니다. |
| `Missing, invalid or mismatched` | 같은 배포본의 분할 사전 4개를 모두 복원합니다. |
| `Expected Hangul noun and optional NNG or NNP in user.txt` | 사용자 사전에서 잘못된 단어와 태그를 수정합니다. |
| `Check user.txt encoding` | 사용자 사전을 UTF-8로 다시 저장합니다. |
| 옵션 이름이 그대로 분석됨 | 지원하는 옵션인지, 첫 번째 인수인지, 인수 개수가 올바른지 확인합니다. |

## 성능 테스트

아래 비교는 개발본에서 측정했습니다. 배포 실행 파일과 분석 규칙 및 지원 기능이 다를 수 있습니다.

[성능 결과표와 대화형 차트](index.html)는 브라우저로 열 수 있습니다. [속도 측정 원본 표](performance.tsv)는 Excel 등에서 열 수 있습니다. [분석 품질 비교 원본](comparison.tsv)도 함께 제공합니다.

2026년 12월 25일 13시 08분 51초 한국시간에 Windows 11 Pro, Intel Core i9-13900K, RAM 128 GB 환경에서 1,223문장, 13,495어절을 처리했습니다.

| 분석기 | 초기화(ms) | 분석(ms) | 문장/초 | 어절/초 | P95(ms) | P99(ms) |
|---|---:|---:|---:|---:|---:|---:|
| dambi | 0.43 | 40.65 | 30,090 | 332,021 | 0.1093 | 0.2371 |
| MeCab | 0.74 | 170.65 | 7,167 | 79,081 | 0.3173 | 0.5036 |
| Komoran | 912.59 | 373.93 | 3,271 | 36,090 | 0.7194 | 1.2606 |
| Kiwi | 1,274.14 | 432.43 | 2,828 | 31,207 | 0.8214 | 1.2310 |
| Okt | 1,286.73 | 795.08 | 1,538 | 16,973 | 1.5878 | 3.6380 |
| Bareun | 202.86 | 193,147.55 | 6 | 70 | 333.9273 | 505.4116 |

초기화에 첫 예열을 포함했습니다. dambi는 C++ 내부 분석 구간을 측정했고, 나머지는 Python 호출과 결과 변환 시간이 포함됩니다. P95와 P99는 문장별 처리 시간의 95·99백분위수입니다. 실제 처리량은 입력 길이와 실행 환경에 따라 달라집니다. 품질 표는 개발에 사용한 별도 참조 예문 40개에 대한 결과입니다.

## 분석기 직접 비교하기

아래 명령은 [benchmark 폴더](https://github.com/bluetsys/dambi-demo/tree/master/benchmark)가 있는 저장소에서 실행합니다. 실행용 ZIP에 이 폴더가 없다면 저장소의 같은 버전에서 폴더 전체를 받아 `dambi.exe` 옆에 두세요. 바른 연동에는 `bareun_local.py`가 포함된 버전이 필요합니다.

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
| `details.tsv` | 입력 문장과 참조 정답, 분석기별 출력 |
| `performance.tsv` | 초기화 시간, 처리량, P95와 P99 |

직접 준비한 UTF-8 파일로 측정하려면 한 줄에 한 문장씩 저장하고 `benchmark.py` 뒤에 파일 경로를 붙이세요. 속도 측정과 출력 비교에 이 문장들을 사용하며 품질 채점 기준은 `gold.tsv`로 유지합니다. 문장 분리만 평가하려면 `--split` 옵션을 사용하세요. 이 결과는 `benchmark/results/boundaries/`에 저장됩니다.

### 바른을 포함한 비교

바른 3.5.0 서버를 로컬에서 실행한 상태로 아래 명령을 사용하세요. 키를 묻는 프롬프트에 입력하면 화면에 표시되지 않습니다. 기본 다섯 분석기만 측정할 때는 바른을 설치할 필요가 없습니다.

```powershell
uv pip install --python benchmark\.venv\Scripts\python.exe bareunpy==2.2.0
.\benchmark\.venv\Scripts\python.exe -X utf8 benchmark\benchmark.py --bareun
.\benchmark\.venv\Scripts\python.exe -X utf8 benchmark\benchmark.py --bareun --split
```

바른은 127.0.0.1의 5656 포트로만 요청합니다. 초기화 수치는 클라이언트 생성과 첫 분석을 포함하며 서버 기동은 제외합니다. 문장별 지연 시간에는 로컬 통신이 포함됩니다. 공개 벤치마크는 형태소 분석, 중의성 해소, 명사 추출 및 문장 분리 4종에 바른을 포함합니다.

## 실행에 문제가 있을 때

- 창이 바로 닫히면 PowerShell에서 위 명령으로 실행하세요.
- 사전 오류가 발생하면 같은 배포본에서 받은 `lexicon-1.bin`, `lexicon-2.bin`, `lexicon-3.bin`, `lexicon-4.bin`이 모두 `dambi.exe` 옆에 있는지 확인하세요.
- 사용자 사전 오류가 나오면 파일 인코딩과 품사 표기(NNG 또는 NNP)를 확인하세요.

## 자료 출처

기본 어휘는 국립국어원의 표준국어대사전, 우리말샘, 한국어기초사전에서 추출했습니다. 추가 어휘에는 국사편찬위원회 한국근현대인물자료, 한국학중앙연구원 한국역대인명정보, 국민연금공단 가입 사업장 내역, 소상공인시장진흥공단 상가 정보, 국가데이터처 우편번호 자료, 법정동코드, 한국소비자원 생필품 가격 정보, 한국영상자료원 KMDb 영화정보 키워드를 사용했습니다.

[Kiwi의 문장 분리 벤치마크](https://github.com/bab2min/kiwipiepy/tree/bfd22dc84ea73482238c3fb121c1dc711ad43e70/benchmark/sentence_split)를 바탕으로 분석기 비교 코드를 작성했습니다. 원본 평가 코드와 [데이터 설명](benchmark/sentence_split/README.md), [라이선스](benchmark/sentence_split/LICENSE.txt)는 `benchmark/sentence_split/`에 포함했습니다. 형태소·품사 채점은 [quality.py](benchmark/quality.py), 속도 측정은 [latency.py](benchmark/latency.py)에서 처리합니다.
