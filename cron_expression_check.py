"""Strict offline parser for five-field numeric cron expressions."""
from __future__ import annotations
import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass

FIELDS = [('minute', 0, 59), ('hour', 0, 23), ('day_of_month', 1, 31), ('month', 1, 12), ('day_of_week', 0, 7)]
INTEGER = re.compile(r"^[0-9]+$")

@dataclass
class FieldIssue:
    field: str
    code: str

@dataclass
class ExpressionResult:
    index: int
    valid: bool
    expanded: dict[str, list[int]]
    issues: list[FieldIssue]

@dataclass
class Report:
    expressions: list[ExpressionResult]

def parse_field(text: str, minimum: int, maximum: int) -> set[int]:
    if not text:
        raise ValueError('empty_field')
    values: set[int] = set()
    for component in text.split(','):
        if not component:
            raise ValueError('empty_list_item')
        if component.count('/') > 1:
            raise ValueError('invalid_step')
        if '/' in component:
            base, step_text = component.split('/', 1)
            if not INTEGER.fullmatch(step_text) or int(step_text) <= 0:
                raise ValueError('invalid_step')
            step = int(step_text)
        else:
            base, step = component, 1
        if base == '*':
            start, end = minimum, maximum
        elif '-' in base:
            if base.count('-') != 1:
                raise ValueError('invalid_range')
            start_text, end_text = base.split('-', 1)
            if not INTEGER.fullmatch(start_text) or not INTEGER.fullmatch(end_text):
                raise ValueError('invalid_range')
            start, end = int(start_text), int(end_text)
            if start > end:
                raise ValueError('descending_range')
        elif INTEGER.fullmatch(base):
            start = int(base)
            end = maximum if '/' in component else start
        else:
            raise ValueError('invalid_token')
        if start < minimum or end > maximum:
            raise ValueError('out_of_range')
        values.update(range(start, end + 1, step))
    if minimum == 0 and maximum == 7 and 7 in values:
        values.remove(7)
        values.add(0)
    return values

def validate(expression: str, index: int = 1) -> ExpressionResult:
    parts = expression.split()
    if len(parts) != 5:
        return ExpressionResult(index, False, {}, [FieldIssue('expression', 'expected_five_fields')])
    expanded: dict[str, list[int]] = {}
    issues: list[FieldIssue] = []
    for part, (name, minimum, maximum) in zip(parts, FIELDS):
        try:
            expanded[name] = sorted(parse_field(part, minimum, maximum))
        except ValueError as exc:
            issues.append(FieldIssue(name, str(exc)))
    return ExpressionResult(index, not issues, expanded if not issues else {}, issues)

def audit(expressions: list[str]) -> Report:
    return Report([validate(expr, i) for i, expr in enumerate(expressions, 1)])

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description='Validate numeric five-field cron expressions without installing a scheduler.')
    parser.add_argument('expression', nargs='+', help='quote expressions containing * for your shell')
    args = parser.parse_args(argv)
    report = audit(args.expression)
    print(json.dumps(asdict(report), ensure_ascii=False, indent=2))
    return 1 if any(not item.valid for item in report.expressions) else 0

if __name__ == '__main__':
    raise SystemExit(main())
