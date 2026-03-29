from typing import Dict, List, Tuple
from .models import Observation

TASKS: Dict[str, Dict[str, Any]] = {
    "easy": {
        "name": "Syntax Error Detection",
        "description": "Fix a simple syntax error (missing colon)",
        "buggy_code": """
def greet(name):
    print(f"Hello {{name}")
""",
        "error_message": "SyntaxError: f-string: expecting '}'",
        "expected_code": """
def greet(name):
    print(f"Hello {{name}}")
""",
        "expected_output": None,
        "test_cases": [],
        "bug_type": "syntax"
    },
    "medium": {
        "name": "Logical Off-by-One",
        "description": "Fix off-by-one error in loop",
        "buggy_code": """
def sum_even(n):
    total = 0
    for i in range(n):  # Bug: range(n) goes 0 to n-1, misses n if even
        if i % 2 == 0:
            total += i
    return total
""",
        "error_message": "Expected sum_even(4) == 6 (0+2+4), got 2 (0+2)",
        "expected_code": """
def sum_even(n):
    total = 0
    for i in range(n+1):
        if i % 2 == 0:
            total += i
    return total
""",
        "expected_output": "6",
        "test_cases": [("sum_even(4)", "6")],
        "bug_type": "logical"
    },
    "hard": {
        "name": "Multi-line Logic Fix",
        "description": "Fix factorial implementation with wrong base case and recursion",
        "buggy_code": """
def factorial(n):
    if n == 0:
        return 1
    return n * factorial(n)  # Infinite recursion
""",
        "error_message": "RecursionError: maximum recursion depth exceeded",
        "expected_code": """
def factorial(n):
    if n <= 1:
        return 1
    return n * factorial(n - 1)
""",
        "expected_output": "120",
        "test_cases": [("factorial(5)", "120")],
        "bug_type": "logical_recursion"
    }
}

def get_task(task_id: str) -> Dict[str, Any]:
    if task_id not in TASKS:
        raise ValueError(f"Unknown task_id: {task_id}")
    return TASKS[task_id]

def format_test_case(case: Tuple[str, str]) -> str:
    return f"exec({case[0]!r}); assert {case[0].split('(')[0]}(*{case[0].split('(')[1].rstrip(')')}) == {case[1]!r}"
