# Python Docstring 작성 가이드

## Docstring이란?

Docstring(문서화 문자열)은 Python 모듈, 함수, 클래스, 메서드를 설명하는 문자열 리터럴입니다. 코드의 첫 번째 구문으로 작성되며, `"""` 또는 `'''`로 감싸집니다.

### 특징
- `__doc__` 속성을 통해 런타임에 접근 가능
- `help()` 함수로 조회 가능
- IDE 자동완성 및 타입 힌트에 활용
- 자동 문서화 도구(Sphinx 등)에서 사용

---

## 주요 Docstring 스타일

### 1. Google Style (권장)

읽기 쉽고 간결한 스타일로 가장 널리 사용됩니다.

```python
def function_name(param1, param2):
    """함수의 간단한 설명을 한 줄로 작성합니다.

    더 자세한 설명이 필요한 경우 여기에 작성합니다.
    여러 줄로 작성할 수 있습니다.

    Args:
        param1 (int): 첫 번째 매개변수 설명
        param2 (str): 두 번째 매개변수 설명

    Returns:
        bool: 반환값에 대한 설명

    Raises:
        ValueError: 발생 가능한 예외에 대한 설명
        TypeError: 타입 오류 발생 조건

    Examples:
        >>> function_name(10, "test")
        True

    Note:
        추가 참고사항이 있으면 여기에 작성합니다.
    """
    pass
```

### 2. NumPy/SciPy Style

과학 컴퓨팅 분야에서 선호되며, 매개변수 설명이 길 때 유용합니다.

```python
def function_name(param1, param2):
    """함수의 간단한 설명을 한 줄로 작성합니다.

    더 자세한 설명이 필요한 경우 여기에 작성합니다.

    Parameters
    ----------
    param1 : int
        첫 번째 매개변수 설명
        여러 줄로 작성 가능
    param2 : str
        두 번째 매개변수 설명

    Returns
    -------
    bool
        반환값에 대한 설명

    Raises
    ------
    ValueError
        발생 가능한 예외 설명
    TypeError
        타입 오류 설명

    Examples
    --------
    >>> function_name(10, "test")
    True

    Notes
    -----
    추가 참고사항
    """
    pass
```

### 3. Sphinx (reStructuredText) Style

Sphinx 문서화 도구에서 사용하는 스타일입니다.

```python
def function_name(param1, param2):
    """함수의 간단한 설명을 한 줄로 작성합니다.

    더 자세한 설명이 필요한 경우 여기에 작성합니다.

    :param param1: 첫 번째 매개변수 설명
    :type param1: int
    :param param2: 두 번째 매개변수 설명
    :type param2: str
    :returns: 반환값에 대한 설명
    :rtype: bool
    :raises ValueError: 발생 가능한 예외 설명
    :raises TypeError: 타입 오류 설명

    .. note::
        추가 참고사항

    Example:
        >>> function_name(10, "test")
        True
    """
    pass
```

---

## 상황별 Docstring 작성

### 함수 Docstring

```python
def calculate_area(width: float, height: float) -> float:
    """직사각형의 넓이를 계산합니다.

    Args:
        width (float): 직사각형의 너비 (양수)
        height (float): 직사각형의 높이 (양수)

    Returns:
        float: 계산된 넓이 (width * height)

    Raises:
        ValueError: width 또는 height가 0 이하인 경우

    Examples:
        >>> calculate_area(5.0, 3.0)
        15.0
        >>> calculate_area(10, 2.5)
        25.0
    """
    if width <= 0 or height <= 0:
        raise ValueError("너비와 높이는 양수여야 합니다")
    return width * height
```

### 클래스 Docstring

```python
class Rectangle:
    """직사각형을 나타내는 클래스입니다.

    이 클래스는 직사각형의 너비와 높이를 저장하고,
    넓이와 둘레를 계산하는 기능을 제공합니다.

    Attributes:
        width (float): 직사각형의 너비
        height (float): 직사각형의 높이

    Examples:
        >>> rect = Rectangle(5.0, 3.0)
        >>> rect.area()
        15.0
        >>> rect.perimeter()
        16.0
    """

    def __init__(self, width: float, height: float):
        """Rectangle 인스턴스를 초기화합니다.

        Args:
            width (float): 직사각형의 너비 (양수)
            height (float): 직사각형의 높이 (양수)

        Raises:
            ValueError: width 또는 height가 0 이하인 경우
        """
        if width <= 0 or height <= 0:
            raise ValueError("너비와 높이는 양수여야 합니다")
        self.width = width
        self.height = height

    def area(self) -> float:
        """직사각형의 넓이를 계산합니다.

        Returns:
            float: 직사각형의 넓이
        """
        return self.width * self.height

    def perimeter(self) -> float:
        """직사각형의 둘레를 계산합니다.

        Returns:
            float: 직사각형의 둘레
        """
        return 2 * (self.width + self.height)
```

### 모듈 Docstring

```python
"""기하학 계산 유틸리티 모듈입니다.

이 모듈은 다양한 기하학적 도형의 넓이, 둘레, 부피 등을
계산하는 함수와 클래스를 제공합니다.

주요 기능:
    - 직사각형, 원, 삼각형 넓이 계산
    - 입체 도형 부피 계산
    - 좌표 기반 거리 계산

Examples:
    >>> from geometry import Rectangle, Circle
    >>> rect = Rectangle(5, 3)
    >>> rect.area()
    15.0

Author:
    Your Name (your.email@example.com)

Version:
    1.0.0

License:
    MIT
"""

# 모듈 코드...
```

---

## Docstring 작성 모범 사례

### ✅ DO (권장사항)

1. **첫 줄은 간결한 요약으로 작성**
   ```python
   """사용자 데이터를 데이터베이스에서 조회합니다."""
   ```

2. **타입 힌트와 함께 사용**
   ```python
   def greet(name: str) -> str:
       """사용자에게 인사 메시지를 반환합니다.

       Args:
           name (str): 사용자 이름

       Returns:
           str: 인사 메시지
       """
       return f"Hello, {name}!"
   ```

3. **예제 코드 포함**
   ```python
   """
   Examples:
       >>> add(2, 3)
       5
       >>> add(-1, 1)
       0
   """
   ```

4. **명령형 동사로 시작** ("Returns", "Calculates", "Creates")

5. **복잡한 알고리즘은 상세히 설명**

### ❌ DON'T (피해야 할 사항)

1. **자명한 내용 반복하지 않기**
   ```python
   # 나쁜 예
   def add(a, b):
       """a와 b를 더합니다."""  # 너무 자명함
       return a + b

   # 좋은 예
   def add(a, b):
       """두 숫자의 합을 반환합니다.

       Args:
           a (int | float): 첫 번째 숫자
           b (int | float): 두 번째 숫자

       Returns:
           int | float: 두 숫자의 합
       """
       return a + b
   ```

2. **오래된 docstring 방치하지 않기** - 코드 변경 시 함께 업데이트

3. **너무 길거나 너무 짧지 않게** - 적절한 수준 유지

4. **주석과 혼동하지 않기** - docstring은 "무엇을", 주석은 "왜"

---

## 자동화 도구

### Docstring 검증
```bash
# pydocstyle: docstring 스타일 검사
pip install pydocstyle
pydocstyle your_module.py

# darglint: docstring과 함수 시그니처 일치 검사
pip install darglint
darglint your_module.py
```

### 자동 생성
```bash
# autoDocstring (VS Code 확장 프로그램)
# 함수/클래스 선언 후 """ 입력 시 자동 생성
```

### 문서화
```bash
# Sphinx: docstring으로 HTML 문서 생성
pip install sphinx
sphinx-quickstart
sphinx-build -b html source build
```

---

## 빠른 참조

| 요소 | Google | NumPy | Sphinx |
|------|--------|-------|--------|
| 매개변수 | `Args:` | `Parameters` | `:param:` |
| 반환값 | `Returns:` | `Returns` | `:returns:` |
| 예외 | `Raises:` | `Raises` | `:raises:` |
| 예제 | `Examples:` | `Examples` | `Example:` |
| 주의사항 | `Note:` | `Notes` | `.. note::` |

---

**권장**: 프로젝트 전체에서 **하나의 스타일을 일관되게** 사용하세요. Google Style이 가장 읽기 쉽고 널리 사용됩니다.
