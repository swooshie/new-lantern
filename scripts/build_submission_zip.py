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


def main() -> None:
    OUTPUT_DIR.mkdir(exist_ok=True)
    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for relative in INCLUDE_PATHS:
            path = ROOT / relative
            if path.is_dir():
                for child in path.rglob("*"):
                    if child.is_file():
                        archive.write(child, child.relative_to(ROOT))
            elif path.is_file():
                archive.write(path, path.relative_to(ROOT))
    print(ZIP_PATH)


if __name__ == "__main__":
    main()
