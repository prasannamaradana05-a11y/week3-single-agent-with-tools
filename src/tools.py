
"""Small, deterministic tools exposed to the agent."""
from __future__ import annotations

import ast
import math
import operator
from datetime import datetime
from typing import Any

MAX_ABS_NUMBER = 1e100

_ALLOWED_BINOPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

_ALLOWED_UNARYOPS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def _eval_node(node: ast.AST) -> float | int:
    if isinstance(node, ast.Expression):
        return _eval_node(node.body)

    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        result = node.value

    elif isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED_BINOPS:
        left = _eval_node(node.left)
        right = _eval_node(node.right)

        if isinstance(node.op, ast.Pow) and abs(right) > 10:
            raise ValueError("Exponent magnitude must be 10 or less.")

        result = _ALLOWED_BINOPS[type(node.op)](left, right)

    elif isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED_UNARYOPS:
        result = _ALLOWED_UNARYOPS[type(node.op)](
            _eval_node(node.operand)
        )

    else:
        raise ValueError("Only basic arithmetic is supported.")

    if isinstance(result, float) and not math.isfinite(result):
        raise ValueError("Result must be finite.")

    if abs(result) > MAX_ABS_NUMBER:
        raise ValueError("Number is too large.")

    return result


def calculator(expression: str) -> str:
    """Evaluate a basic arithmetic expression safely (no Python execution)."""
    if not isinstance(expression, str) or not expression.strip():
        return "Error: expression cannot be empty."

    if len(expression) > 200:
        return "Error: expression is too long."

    try:
        tree = ast.parse(expression, mode="eval")

        if sum(1 for _ in ast.walk(tree)) > 100:
            return "Error: expression is too complex."

        result = _eval_node(tree)
        return str(result)

    except (SyntaxError, ValueError, ZeroDivisionError, OverflowError) as exc:
        return f"Error: {exc}"


def get_current_datetime() -> str:
    """Return the current local date and time in ISO format."""
    return datetime.now().astimezone().isoformat(timespec="seconds")


def count_words(text: str) -> str:
    """Count whitespace-separated words in the supplied text."""
    if not isinstance(text, str):
        return "Error: text must be a string."

    return str(len(text.split()))


TOOL_FUNCTIONS: dict[str, Any] = {
    "calculator": calculator,
    "get_current_datetime": get_current_datetime,
    "count_words": count_words,
}


TOOL_DESCRIPTIONS = [
    {
        "name": "calculator",
        "description": "Calculate a basic arithmetic expression. Supports +, -, *, /, //, %, ** and parentheses.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "expression": {
                    "type": "STRING",
                    "description": "Arithmetic expression, for example (12 + 8) * 3",
                }
            },
            "required": ["expression"],
        },
    },
    {
        "name": "get_current_datetime",
        "description": "Get the current local date and time.",
        "parameters": {
            "type": "OBJECT",
            "properties": {},
            "required": [],
        },
    },
    {
        "name": "count_words",
        "description": "Count the number of whitespace-separated words in a text.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "text": {
                    "type": "STRING",
                    "description": "Text whose words should be counted",
                }
            },
            "required": ["text"],
        },
    },
]
