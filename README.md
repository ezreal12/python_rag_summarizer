# Python Project Summarizer

파이썬 프로젝트의 코드 구조를 분석하여 모든 파이썬 파일, 함수, 메서드 및 클래스에 대한 종합적인 요약을 생성하는 도구입니다.

## 📋 기능

- 프로젝트 내 모든 `.py` 파일 자동 탐색
- 각 파일에서 다음 정보 추출:
  - 파일명과 상대 경로
  - 모듈 수준 docstring과 주석
  - 모든 함수와 메서드 이름
  - 모든 매개변수와 타입 어노테이션
  - 반환 타입 어노테이션
  - 함수/메서드에 첨부된 docstring과 주석
  - 클래스 정보 및 상속 관계
- 사용자 지정 가능한 디렉토리 제외 목록 (venv, __pycache__ 등)
- 자세하고 체계적인 텍스트 형식의 요약 보고서 생성

## 🔧 설치 및 요구사항

### 요구사항

- Python 3.6 이상
- 표준 라이브러리만 사용 (외부 의존성 없음)

### 설치

이 도구는 단일 파이썬 파일로 구성되어 있어 별도의 설치가 필요없습니다.

```bash
# 저장소 클론
git clone https://github.com/your-username/python-project-summarizer.git
cd python-project-summarizer

# 또는 직접 다운로드
wget https://raw.githubusercontent.com/your-username/python-project-summarizer/main/project_summarizer.py
chmod +x project_summarizer.py
```

## 🚀 사용법

### 기본 사용법

```bash
python project_summarizer.py --project /경로/프로젝트명
```

이 명령을 실행하면 현재 디렉토리에 `project_summary.txt` 파일이 생성됩니다.

### 명령줄 옵션

```bash
python project_summarizer.py --help
```

위 명령어를 실행하면 다음과 같은 도움말이 출력됩니다:

```
usage: project_summarizer.py [-h] [--project PROJECT] [--config CONFIG] [--output OUTPUT]

파이썬 프로젝트 요약 도구

optional arguments:
  -h, --help            show this help message and exit
  --project PROJECT, -p PROJECT
                        요약할 프로젝트의 루트 디렉토리 (기본값: 현재 디렉토리)
  --config CONFIG, -c CONFIG
                        설정 파일 경로
  --output OUTPUT, -o OUTPUT
                        출력 요약 파일 경로 (설정 파일의 값을 덮어씁니다)
```

### 예제

```bash
# 기본 사용법 (현재 디렉토리의 파이썬 파일을 분석)
python project_summarizer.py

# 특정 프로젝트 디렉토리 분석
python project_summarizer.py --project /home/user/my-python-project

# 커스텀 설정 파일 사용
python project_summarizer.py --config my_custom_config.json

# 출력 파일 지정
python project_summarizer.py --output my_project_summary.txt

# 모든 옵션 함께 사용
python project_summarizer.py --project /path/to/project --config custom_config.json --output summary.txt
```

## ⚙️ 설정 파일 (JSON)

### 기본 설정 파일 형식

프로그램은 첫 실행 시 다음과 같은 기본 설정 파일을 생성합니다:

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

### 설정 파일 옵션 설명

| 옵션 | 설명 |
|------|------|
| `exclude_dirs` | 분석에서 제외할 디렉토리 목록 |
| `output_file` | 생성할 요약 파일의 경로 |

### 설정 파일 커스터마이징

설정 파일을 커스터마이징하려면:

1. 프로그램을 한 번 실행하여 기본 `project_summarizer_config.json` 파일을 생성합니다.
2. 생성된 JSON 파일을 편집기로 열어 필요에 맞게 수정합니다.
3. 수정한 설정 파일을 사용하여 프로그램을 다시 실행합니다.

예를 들어, 특정 디렉토리를 추가로 제외하고 싶다면:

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
        "node_modules",
        "tests",
        "migrations",
        "temp"
    ],
    "output_file": "my_custom_summary.txt"
}
```

### 주의사항

- JSON 형식은 엄격합니다. 콤마, 따옴표 등의 구문이 올바른지 확인하세요.
- 파일 경로는 상대 경로 또는 절대 경로 모두 가능합니다.
- `exclude_dirs`에 있는 디렉토리 이름은 대소문자를 구분합니다.

## 📝 출력 형식

생성된 요약 파일(`project_summary.txt`)은 다음과 같은 Markdown 형식으로 구성됩니다:

```markdown
# PROJECT SUMMARY

## 파일/경로.py

### Module Description
모듈 수준 docstring이 여기에 표시됩니다.

### Module Comments
# 모듈 수준 주석이 여기에 표시됩니다.

### Functions

#### def 함수명(매개변수1, 매개변수2: int = 10) -> str

**Docstring:**
```
함수의 docstring이 여기에 표시됩니다.
```

**Comments:**
- # 함수 내부 주석이 여기에 표시됩니다.

### Classes

#### class MyClass(BaseClass)

**Docstring:**
```
클래스의 docstring이 여기에 표시됩니다.
```

**Comments:**
- # 클래스에 대한 주석이 여기에 표시됩니다.

**Methods:**

##### def __init__(self, name: str)

**Docstring:**
```
메서드의 docstring이 여기에 표시됩니다.
```

**Comments:**
- # 메서드 내부 주석이 여기에 표시됩니다.

---

(다른 파일들 정보 계속...)

End of Project Summary
```

## 🔍 예제 출력

복잡한 파이썬 프로젝트에서의 샘플 출력 예제입니다:

```markdown
# PROJECT SUMMARY

## api/users.py

### Module Description
User API endpoints and related functions.

### Functions

#### async def get_user(user_id: int) -> Dict[str, Any]

**Docstring:**
```
Retrieve user information from the database.

Args:
    user_id: The unique identifier of the user to retrieve.
    
Returns:
    Dictionary containing user details.
```

**Comments:**
- # TODO: Add caching mechanism

#### def validate_email(email: str) -> bool

**Docstring:**
```
Validate if the provided string is a correctly formatted email.
```

### Classes

#### class UserManager(BaseManager)

**Docstring:**
```
Handles user creation, validation and authentication.
```

**Methods:**

##### async def create_user(self, username: str, email: str, password: str) -> User

**Docstring:**
```
Create a new user in the system.

Args:
    username: The user's chosen username
    email: User's email address
    password: User's password (will be hashed)
    
Returns:
    The newly created User object
```

**Comments:**
- # Hash password before storing
- # Check duplicate email

---

## core/database.py

...
```

## ❓ 자주 묻는 질문 (FAQ)

### Q: 대용량 프로젝트를 분석해도 괜찮을까요?
A: 프로그램은 파일 단위로 처리하므로 메모리 사용량이 많지 않습니다. 그러나 매우 큰 프로젝트(파일 수천 개)의 경우 처리 시간이 길어질 수 있습니다.

### Q: 분석 결과가 정확하지 않은 것 같습니다.
A: 복잡한 코드 구조나 비표준 docstring 형식은 완벽하게 파싱되지 않을 수 있습니다. 이슈가 발생한 특정 파일을 보고해 주시면 도움이 됩니다.

### Q: 커스텀 설정 파일을 사용했는데 적용되지 않습니다.
A: 설정 파일 경로가 올바른지, JSON 형식이 유효한지 확인하세요. `--config` 옵션으로 명시적으로 경로를 지정했는지 확인하세요.

## 🛠️ 문제 해결

### 일반적인 오류 해결

1. **"SyntaxError" 오류 발생**: 분석 중인 Python 파일에 구문 오류가 있습니다. 해당 파일을 수정하거나 exclude_dirs에 해당 디렉토리를 추가하세요.

2. **특정 디렉토리가 제외되지 않음**: 설정 파일의 경로가 정확한지, JSON 형식이 유효한지 확인하세요.

3. **메모리 오류**: 매우 큰 파일을 분석할 때 발생할 수 있습니다. Python의 가상 환경 설정을 조정하거나 해당 파일을 제외하세요.

### 디버깅 팁

더 자세한 오류 정보를 보려면 Python의 디버그 모드를 사용할 수 있습니다:

```bash
python -m pdb project_summarizer.py
```

## 📄 라이선스

이 프로젝트는 [MIT 라이선스](LICENSE)에 따라 배포됩니다.

## 🤝 기여하기

버그 리포트, 기능 요청, 풀 리퀘스트는 언제나 환영합니다!

1. 이 저장소를 포크하세요
2. 새 브랜치를 생성하세요 (`git checkout -b feature/amazing-feature`)
3. 변경사항을 커밋하세요 (`git commit -m 'Add some amazing feature'`)
4. 브랜치를 푸시하세요 (`git push origin feature/amazing-feature`)
5. 풀 리퀘스트를 열어주세요

---

프로젝트에 관한 질문이나 도움이 필요하시면 이슈를 열거나 프로젝트 관리자에게 연락해 주세요.