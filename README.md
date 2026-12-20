# Python Project Summarizer

Last updated: 2026-12-20

파이썬 프로젝트 디렉터리를 순회해 모든 `.py` 파일의 클래스·함수·메서드 시그니처와 docstring, 주석을 추출하고 하나의 요약 텍스트 파일로 저장하는 단일 파일 스크립트입니다.

## 주요 기능

- 프로젝트 디렉터리에서 `.py` 파일을 재귀 탐색 (`exclude_dirs`에 지정한 디렉터리 제외)
- 파일별로 다음 정보를 `ast`로 추출:
  - 상대 경로, 모듈 docstring, 파일 상단 모듈 주석
  - 최상위 함수/비동기 함수 이름, 매개변수(`*args`, `**kwargs` 포함)와 타입 어노테이션·기본값, 반환 타입
  - 함수 본문과 직전 3줄 내 주석, docstring
  - 클래스 이름, 기반 클래스, docstring, 주석, 클래스 메서드 정보
- 결과를 파일 경로 정렬 순서로 `output_file`(기본 `project_summary.txt`)에 기록

## 요구사항

- Python 3 (표준 라이브러리 `os`, `ast`, `json`, `argparse`, `typing`만 사용, 외부 의존성 없음)
- 어노테이션·기본값을 문자열로 만들 때 `ast.unparse`를 사용하며, 지원하지 않는 버전에서는 `<annotation>`, `<default>` 같은 대체 문자열로 출력됩니다 (`project_summarizer.py`의 `extract_function_info` 참고).

## 사용법

저장소를 클론해 바로 실행합니다.

```bash
gh repo clone ezreal12/python_rag_summarizer
cd python_rag_summarizer
python project_summarizer.py --project /경로/프로젝트명
```

옵션 없이 실행하면 현재 디렉터리(`.`)를 분석하고, 리포에 포함된 `project_summarizer_config.json` 설정을 읽어 `project_summary.txt`를 생성합니다.

```bash
python project_summarizer.py
python project_summarizer.py --project /home/user/my-project
python project_summarizer.py --config custom_config.json --output summary.txt
```

명령줄 옵션 (`python project_summarizer.py --help`):

| 옵션 | 설명 |
|---|---|
| `--project`, `-p` | 요약할 프로젝트 루트 디렉터리 (기본값: `.`) |
| `--config`, `-c` | 설정 파일 경로 (기본값: `project_summarizer_config.json`) |
| `--output`, `-o` | 출력 요약 파일 경로 (설정 파일의 `output_file` 값을 덮어씀) |

## 설정 파일

`project_summarizer_config.json` 형식:

```json
{
    "exclude_dirs": [
        "venv",
        "__pycache__",
        ".git",
        ".idea",
        ".vscode",
        "build",
        "dist",
        "node_modules"
    ],
    "output_file": "project_summary.txt"
}
```

- `exclude_dirs`: 탐색에서 제외할 디렉터리 이름 목록 (정확히 일치하는 이름 기준)
- `output_file`: 생성할 요약 파일 경로
- `--config`로 지정한 파일이 없으면 기본 설정으로 해당 파일을 새로 생성합니다.
- 설정 파일이 유효한 JSON이 아니면 오류 메시지를 출력하고 기본 설정을 사용합니다.

## 출력 형식

`project_summary.txt`는 파일별 Markdown 유사 텍스트로 생성됩니다.

```markdown
# PROJECT SUMMARY

## path/to/file.py

### Module Description
...

### Module Comments
# ...

### Functions

#### def func_name(a: int, b = 10) -> str

**Docstring:**
```
...
```

**Comments:**
- # ...

### Classes

#### class MyClass(Base)

**Docstring:**
```
...
```

**Methods:**

##### def method(self, x: str)

**Docstring:**
```
...
```

**Comments:**
- # ...

---

End of Project Summary
```

## 저장소 구조

```
python_rag_summarizer/
├── README.md
├── project_summarizer.py            # 분석·요약 생성 스크립트 (진입점)
└── project_summarizer_config.json   # 기본 설정 (제외 디렉터리, 출력 파일)
```

주요 함수 (`project_summarizer.py`):

- `load_or_create_config` — 설정 JSON 로드 또는 기본 설정 생성
- `extract_function_info` — 함수/메서드 정보 추출
- `extract_class_info` — 클래스 정보 추출
- `extract_file_info` — 파일 단위 정보 추출
- `process_project` — 프로젝트 내 `.py` 파일 탐색 및 처리
- `generate_summary` — 요약 파일 작성
- `main` — CLI 진입점

## 주의사항

- 각 파일은 `utf-8`로 읽으며, 파싱 중 예외가 발생한 파일은 오류 메시지를 출력하고 해당 파일 항목을 빈 결과로 처리합니다.
- 주석 추출은 AST가 아닌 라인 텍스트 기반(`#` 포함 여부)이라 문자열 안의 `#`도 주석으로 잡힐 수 있습니다.
- 파일 경로는 분석 대상 루트 기준 상대 경로로 정렬되어 출력됩니다.
