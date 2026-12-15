"""Run from repository root with uv; default mode makes no network calls."""

from textract_pipeline.core.diagnostics import main

if __name__ == "__main__":
    raise SystemExit(main())
