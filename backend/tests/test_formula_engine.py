"""
Pruebas del motor de formulas.

Verifica los casos basicos de calculo seguro.
"""

from decimal import Decimal

import pytest

from app.utils.formula_engine import FormulaEvaluationError, FormulaValidationError, evaluate_formula


def test_evaluate_formula_with_variables() -> None:
    """
    Calcula una formula usando variables numericas.
    """
    result = evaluate_formula(
        "(colaboradores_retirados / colaboradores_contratados) * 100",
        {
            "colaboradores_retirados": 5,
            "colaboradores_contratados": 50,
        },
    )

    assert result == Decimal("10.0")


def test_evaluate_formula_with_missing_variable() -> None:
    """
    Falla si falta una variable requerida.
    """
    with pytest.raises(FormulaEvaluationError):
        evaluate_formula("a + b", {"a": 1})


def test_evaluate_formula_with_division_by_zero() -> None:
    """
    Falla si intenta dividir entre cero.
    """
    with pytest.raises(FormulaEvaluationError):
        evaluate_formula("a / b", {"a": 1, "b": 0})


def test_evaluate_formula_blocks_function_calls() -> None:
    """
    Bloquea llamadas a funciones dentro de la formula.
    """
    with pytest.raises(FormulaValidationError):
        evaluate_formula("__import__('os').system('echo test')", {})
