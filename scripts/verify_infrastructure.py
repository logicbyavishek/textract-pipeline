"""Explicitly authorized read-only development verification."""

from textract_pipeline.core.infrastructure_checks import main

if __name__ == "__main__":
    raise SystemExit(main())
