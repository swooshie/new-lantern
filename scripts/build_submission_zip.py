from __future__ import annotations

from pathlib import Path
import zipfile


ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT / "submission"
ZIP_PATH = OUTPUT_DIR / "relevant_priors_submission.zip"

INCLUDE_PATHS = [
    "app",
    "scripts",
    "tests",
    "AGENTS.md",
    "SKILL.md",
    "README.md",
    "requirements.txt",
    "experiments.md",
]

EXCLUDED_DIR_NAMES = {
    "__pycache__",
    ".pytest_cache",
    ".venv",
    "submission",
}

EXCLUDED_SUFFIXES = {
    ".pyc",
    ".pyo",
}


def should_include(path: Path) -> bool:
    if any(part in EXCLUDED_DIR_NAMES for part in path.parts):
        return False
    if path.suffix in EXCLUDED_SUFFIXES:
        return False
    return True


def main() -> None:
    OUTPUT_DIR.mkdir(exist_ok=True)
    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for relative in INCLUDE_PATHS:
            path = ROOT / relative
            if path.is_dir():
                for child in path.rglob("*"):
                    if child.is_file() and should_include(child.relative_to(ROOT)):
                        archive.write(child, child.relative_to(ROOT))
            elif path.is_file() and should_include(path.relative_to(ROOT)):
                archive.write(path, path.relative_to(ROOT))
    print(ZIP_PATH)


if __name__ == "__main__":
    main()
