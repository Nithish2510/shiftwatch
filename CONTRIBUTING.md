# Contributing

Thanks for helping improve ShiftWatch. Keep changes focused and preserve the
standard-library-only runtime.

## Development

1. Use Python 3.11 or newer.
2. Run `python -m unittest discover -s tests -v` from the repository root.
3. Run the example commands in the README when changing the CLI or report.
4. Add tests for new metrics, validation rules, and command behavior.

## Pull requests

- Explain the problem and the behavior that changed.
- Include representative input and output for user-facing changes.
- Avoid committing private datasets, generated reports, or credentials.
- Document assumptions and known limitations in `docs/`.
