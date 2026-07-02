"""
Motor de formulas.

Evalua formulas simples usando valores numericos de variables.
"""

import ast
from decimal import Decimal, DivisionByZero, InvalidOperation
from typing import Any


class FormulaError(ValueError):
    """
    Error base para problemas al evaluar una formula.
    """


class FormulaValidationError(FormulaError):
    """
    Indica que la formula usa algo no permitido.
    """


class FormulaEvaluationError(FormulaError):
    """
    Indica que la formula no pudo calcularse.
    """


ALLOWED_BINARY_OPERATORS = {
    ast.Add: lambda left, right: left + right,
    ast.Sub: lambda left, right: left - right,
    ast.Mult: lambda left, right: left * right,
    ast.Div: lambda left, right: left / right,
}

ALLOWED_UNARY_OPERATORS = {
    ast.UAdd: lambda value: value,
    ast.USub: lambda value: -value,
}


def extract_formula_variables(formula: str) -> set[str]:
    """
    Obtiene los nombres de variables usados en una formula.
    """
    tree = _parse_formula(formula)
    return {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}


def validate_formula(formula: str) -> None:
    """
    Revisa que la formula solo use operaciones permitidas.
    """
    tree = _parse_formula(formula)
    _validate_node(tree)


def evaluate_formula(formula: str, values: dict[str, Any]) -> Decimal:
    """
    Calcula una formula usando los valores enviados.
    """
    tree = _parse_formula(formula)
    _validate_node(tree)
    decimal_values = _prepare_values(values)

    try:
        return _evaluate_node(tree.body, decimal_values)
    except DivisionByZero as exc:
        raise FormulaEvaluationError("No se puede dividir entre cero.") from exc
    except InvalidOperation as exc:
        raise FormulaEvaluationError("La formula no pudo calcularse.") from exc


def _parse_formula(formula: str) -> ast.Expression:
    """
    Convierte el texto de la formula en un arbol seguro.
    """
    if not formula or not formula.strip():
        raise FormulaValidationError("La formula no puede estar vacia.")

    try:
        return ast.parse(formula, mode="eval")
    except SyntaxError as exc:
        raise FormulaValidationError("La formula tiene una sintaxis invalida.") from exc


def _validate_node(node: ast.AST) -> None:
    """
    Valida cada parte de la formula.
    """
    if isinstance(node, ast.Expression):
        _validate_node(node.body)
        return

    if isinstance(node, ast.BinOp):
        if type(node.op) not in ALLOWED_BINARY_OPERATORS:
            raise FormulaValidationError("La formula usa un operador no permitido.")
        _validate_node(node.left)
        _validate_node(node.right)
        return

    if isinstance(node, ast.UnaryOp):
        if type(node.op) not in ALLOWED_UNARY_OPERATORS:
            raise FormulaValidationError("La formula usa un operador no permitido.")
        _validate_node(node.operand)
        return

    if isinstance(node, ast.Name):
        return

    if isinstance(node, ast.Constant) and _is_allowed_number(node.value):
        return

    raise FormulaValidationError("La formula contiene elementos no permitidos.")


def _prepare_values(values: dict[str, Any]) -> dict[str, Decimal]:
    """
    Convierte los valores recibidos a Decimal.
    """
    prepared_values: dict[str, Decimal] = {}

    for name, value in values.items():
        if value is None:
            continue

        try:
            prepared_values[name] = Decimal(str(value))
        except InvalidOperation as exc:
            raise FormulaEvaluationError(f"El valor de '{name}' no es numerico.") from exc

    return prepared_values


def _evaluate_node(node: ast.AST, values: dict[str, Decimal]) -> Decimal:
    """
    Calcula cada parte de la formula.
    """
    if isinstance(node, ast.BinOp):
        left = _evaluate_node(node.left, values)
        right = _evaluate_node(node.right, values)
        return ALLOWED_BINARY_OPERATORS[type(node.op)](left, right)

    if isinstance(node, ast.UnaryOp):
        value = _evaluate_node(node.operand, values)
        return ALLOWED_UNARY_OPERATORS[type(node.op)](value)

    if isinstance(node, ast.Name):
        if node.id not in values:
            raise FormulaEvaluationError(f"Falta el valor de la variable '{node.id}'.")
        return values[node.id]

    if isinstance(node, ast.Constant) and _is_allowed_number(node.value):
        return Decimal(str(node.value))

    raise FormulaValidationError("La formula contiene elementos no permitidos.")


def _is_allowed_number(value: Any) -> bool:
    """
    Revisa si un valor fijo puede usarse como numero.
    """
    return isinstance(value, (int, float)) and not isinstance(value, bool)
