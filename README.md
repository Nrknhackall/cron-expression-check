# Cron Expression Check

Offline validator for strict numeric five-field cron expressions. It checks numeric bounds, comma lists, ranges, and positive steps, and returns expanded field values for valid expressions. It does not calculate run times, install a scheduler, or execute jobs. Python 3.11+; standard library only.

## Usage

```powershell
python cron_expression_check.py '*/15 0-23/2 1,15 * 1-5' '0 0 * * 0'
python -m unittest discover -s tests -v
```

Fields are minute (0–59), hour (0–23), day of month (1–31), month (1–12), and day of week (0–7, with 7 normalized to Sunday/0). Month/day names, macros, `?`, and scheduler-specific extensions are not supported. Results do not echo the supplied expressions.

Numeric values and steps use ASCII digits (`0`–`9`).

Exit codes: `0` all valid, `1` at least one invalid expression.

## License

MIT. See [LICENSE](LICENSE).
