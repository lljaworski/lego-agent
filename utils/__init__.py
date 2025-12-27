from pathlib import Path


def load_instruction(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8").strip()
    except Exception as e:
        raise RuntimeError(f"Failed to load instruction from {path}: {e}")

