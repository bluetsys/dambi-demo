# dambi 한국어 형태소 분석기

**Windows x64 · 분할 사전 배포본** · 한국어 문장을 어절별로 나누고 각 형태소의 기본형과 품사를 표시합니다. 사전은 로컬에서 읽으므로 인터넷 연결 없이 분석할 수 있습니다.

## 명령어 모음

압축을 푼 뒤 실행 파일이 있는 폴더에서 PowerShell을 열고 아래 명령 중 하나를 실행하세요.

| 용도 | 실행 명령 | 결과 |
|---|---|---|
| 기본 분석 | `.\dambi.exe "나는 학교에 갔어요."` | 어절별 형태소, 품사, 출처를 표로 표시 |
| 간략 분석 | `.\dambi.exe --plain "우분투에서"` | 입력과 형태소/품사를 탭으로 구분 |
| 띄어쓰기 보정 | `.\dambi.exe --space "아버지가방에들어가신다"` | 아버지가 방에 들어가신다 |
| 보정 후 분석 | `.\dambi.exe --space --plain "아버지가방에들어가신다"` | 보정된 어절별 형태소와 품사 출력 |
| 여러 문장 분석 | `.\dambi.exe "비가 온다." "우산을 챙겼다."` | 따옴표로 구분한 문장마다 표를 출력 |
| 연속 입력 | `.\dambi.exe` | 한 줄씩 입력받아 분석 |
| 문장 분리 | `.\dambi.exe --split "비가 온다. 우산을 챙겼다."` | 문장마다 한 줄씩 출력 |
| 문서별 문장 분리 | `.\dambi.exe --split-stream "첫 문서입니다." "다음 문서입니다."` | 문서가 끝날 때마다 빈 줄 추가 |

문장을 생략하면 한 줄씩 입력할 수 있습니다. 종료하려면 Ctrl+Z를 누른 뒤 Enter를 누르세요.

[파일 입력과 결과 저장](#파일-입력과-결과-저장) · [사용자 사전](#사용자-사전) · [주요 품사 태그](#주요-품사-태그)

## PowerShell에서 한글 입력하기

Windows PowerShell 5.1에서 파이프 입력이 `????`로 나오면 새 창을 열 때마다 아래 첫 줄로 UTF-8을 설정하세요. 한 문장을 직접 인수로 전달하면 파이프 설정 없이도 실행할 수 있습니다.

```powershell
$OutputEncoding = [Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
"아버지가방에들어가신다" | .\dambi.exe --space --plain
"오늘 날씨가 좋네요. 내일도 맑을까요?" | .\dambi.exe --split
```

## 1만 문장 처리 시간 측정

아래 명령은 예문 네 개를 2,500번 반복한 UTF-8 파일을 만듭니다. 기존 `test_corpus.txt`가 있으면 그대로 사용하며 `output.txt`는 덮어씁니다. 측정에는 파일 읽기, PowerShell 파이프 전송, 프로그램 초기화, 분석 및 결과 저장 시간이 포함됩니다.

```powershell
$OutputEncoding = [Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
if (-not (Test-Path -LiteralPath .\test_corpus.txt)) {
    $samples = @(
        "우분투 서버 환경에서 한국어 형태소 분석기의 처리 속도와 지연 시간을 정밀하게 측정합니다."
        "신조어와 오탈자가 섞인 비정형 텍스트에서도 일관된 품사 태깅 결과를 유지하는지 확인합니다."
        "대규모 뉴스 데이터 수집 파이프라인에서는 초당 처리량(Throughput)과 메모리 점유율이 핵심 지표입니다."
        "제네시스와 그랜저 같은 고유명사 및 복합명사 분리 정확도는 검색 품질에 직접적인 영향을 줍니다."
    )
    ($samples * 2500) | Set-Content -LiteralPath .\test_corpus.txt -Encoding UTF8 -ErrorAction Stop
}
$time = Measure-Command {
    Get-Content -LiteralPath .\test_corpus.txt -Encoding UTF8 -ErrorAction Stop |
        .\dambi.exe --plain |
        Set-Content -LiteralPath .\output.txt -Encoding UTF8 -ErrorAction Stop
    if ($LASTEXITCODE -ne 0 -or !(Get-Item -LiteralPath .\output.txt).Length) { throw "분석 실패" }
}
$time.TotalSeconds
Get-Content -LiteralPath .\output.txt -Encoding UTF8 -TotalCount 5
```

## 첫 문장 분석하기

64비트 Windows의 Intel 또는 AMD 프로세서용입니다. 압축 파일을 받았다면 먼저 모두 풀고, `dambi.exe`가 있는 폴더를 탐색기에서 여세요. 주소 표시줄에 `powershell`을 입력하고 Enter를 누르세요.

```powershell
.\dambi.exe "나는 학교에 갔어요."
```

## 함께 보관할 파일

`dambi.exe` 옆에 같은 버전의 `lexicon-1.bin`, `lexicon-2.bin`, `lexicon-3.bin`, `lexicon-4.bin`을 모두 두세요. 프로그램이 네 파일을 직접 읽으므로 합치는 작업은 필요 없습니다. 이전 버전의 `lexicon.bin`이 섞이지 않도록 새 폴더에 설치하세요. 사용자 사전 `user.txt`는 선택 사항입니다. 업데이트할 때 직접 추가한 단어를 보존하려면 이 파일을 먼저 백업하세요.

## 분석 결과 읽기

기본 표에서 **어절**은 입력한 문자열, **형태**는 분석한 단위입니다. **출처**는 해당 분석에 쓰인 사전이나 규칙입니다. 확률 칸의 `-`는 확률을 계산하지 않았다는 뜻입니다.

간단한 출력이 필요하면 `--plain`을 사용하세요. 원문과 분석 결과는 탭으로 구분됩니다.

```powershell
.\dambi.exe --plain "나는 학교에 갔어요."
```

```text
나는	나/NP + 는/JX
학교에	학교/NNG + 에/JKB
갔어요	가/VV + 았/EP + 어요/EF
.	./SF
```

예를 들어 `갔어요`는 동사 어간 `가`, 과거를 나타내는 `았`, 문장을 끝맺는 `어요`로 나뉩니다.

## 파일 입력과 결과 저장

UTF-8 파일의 내용을 분석하려면 표준 입력을 사용하세요. 아래 명령은 기존 `output.txt`를 덮어씁니다.

```powershell
$OutputEncoding = [Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
Get-Content -LiteralPath .\input.txt -Encoding UTF8 | .\dambi.exe --plain | Set-Content -LiteralPath .\output.txt -Encoding UTF8
```

문단을 문장으로 나눈 뒤 각 문장의 형태소를 화면에 표시하려면 두 명령을 연결하세요. 위의 UTF-8 설정을 같은 PowerShell 창에서 먼저 실행하세요.

```powershell
Get-Content -LiteralPath .\input.txt -Encoding UTF8 | .\dambi.exe --split | .\dambi.exe --plain
```

## 사용자 사전

실행 파일 옆의 `user.txt`에 띄어쓰기 없는 한글 명사를 한 줄에 하나씩 입력하고 UTF-8로 저장하세요. 다음 실행부터 적용됩니다.

```text
# 일반 명사와 고유 명사
자연어처리 NNG
우분투 NNP
```

단어와 태그는 공백이나 탭으로 구분합니다. 태그를 생략하면 `NNG`로 처리합니다. 주석은 별도 줄의 첫 칸에 `#`을 붙이세요.

```powershell
.\dambi.exe --plain "우분투에서"
```

`우분투/NNP + 에서/JKB`가 표시되면 고유 명사와 조사가 분리된 것입니다.

## 주요 품사 태그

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

## 실행에 문제가 있을 때

- 창이 바로 닫히면 PowerShell에서 첫 번째 예제를 실행해 오류 메시지를 확인하세요.
- 한글이 깨지면 파일 처리 예제의 첫 줄로 PowerShell 인코딩을 UTF-8로 설정하세요.
- 사전 오류가 발생하면 네 개의 분할 사전이 모두 같은 배포본인지 확인하세요.
- 사용자 사전 오류가 발생하면 UTF-8 인코딩과 각 줄의 태그(`NNG` 또는 `NNP`)를 확인하세요.

## 자료 출처

기본 어휘는 국립국어원의 표준국어대사전, 우리말샘, 한국어기초사전에서 추출했습니다. 추가 어휘에는 국사편찬위원회 한국근현대인물자료, 한국학중앙연구원 한국역대인명정보, 국민연금공단 가입 사업장 내역, 소상공인시장진흥공단 상가 정보, 국가데이터처 우편번호 자료, 법정동코드, 한국소비자원 생필품 가격 정보, 한국영상자료원 KMDb 영화정보 키워드를 사용했습니다.

배포본의 이용 조건은 [LICENSE.md](LICENSE.md)를 참고하세요.
