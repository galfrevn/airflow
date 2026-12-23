from __future__ import annotations

import subprocess
import sys

CACHED_FOLDERS = ("site/public/fonts", "site/public/sky", "site/public/clips", "site/public/logos")


def edited_in_place(base: str) -> list[str]:
    """Return the cached files whose bytes differ from the base under the same name."""
    output = subprocess.run(
        ["git", "diff", "--name-only", "--no-renames", "--diff-filter=M", base, "--", *CACHED_FOLDERS],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    return output.splitlines()


def main() -> int:
    """Fail when a file the site lets browsers keep for a year changed without a new name."""
    base = sys.argv[1] if len(sys.argv) > 1 else "origin/main"
    edited = edited_in_place(base)
    for path in edited:
        print(f"{path}: served with a one year cache, give the new version a new name")
    return 1 if edited else 0


if __name__ == "__main__":
    raise SystemExit(main())
