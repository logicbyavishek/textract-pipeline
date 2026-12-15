"""Run locally in an interactive terminal; passwords are never command arguments."""

from textract_pipeline.infrastructure.persistence.bootstrap import main

if __name__ == "__main__":
    raise SystemExit(main())
