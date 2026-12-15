"""Read-only by default; administrative mutation requires explicit owner opt-in."""

from textract_pipeline.infrastructure.persistence.security_review import main

if __name__ == "__main__":
    raise SystemExit(main())
