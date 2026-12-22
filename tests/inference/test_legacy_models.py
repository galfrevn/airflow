import json
from pathlib import Path

import pytest

from runtime import models

WEIGHTS = b"weights"


@pytest.fixture
def machine(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A build that lists one model, on a machine with empty user folders."""
    lock = tmp_path / "models.lock.json"
    files = {"weights.bin": {"bytes": len(WEIGHTS), "sha256": "unused"}}
    lock.write_text(json.dumps({"models": {"selector": {"files": files}}}), encoding="utf-8")
    monkeypatch.setattr(models, "ROOT", str(tmp_path / "build"))
    monkeypatch.setattr(models, "LOCK", str(lock))
    monkeypatch.delenv("AIRFLOW_MODELS", raising=False)
    for name in ("HOME", "USERPROFILE", "XDG_DATA_HOME", "LOCALAPPDATA"):
        monkeypatch.setenv(name, str(tmp_path / "home"))

    return tmp_path


def place(home: str, weights: bytes = WEIGHTS) -> str:
    folder = Path(home) / "selector"
    folder.mkdir(parents=True)
    (folder / "weights.bin").write_bytes(weights)

    return str(folder)


def test_the_older_model_folders_are_tried_newest_name_first(machine: Path) -> None:
    freefall_home, che_home = models.legacy_homes()

    oldest = place(che_home)
    assert models.path("selector") == oldest

    freefall = place(freefall_home)
    assert models.path("selector") == freefall

    current = place(models.home())
    assert models.path("selector") == current


def test_an_incomplete_older_folder_is_passed_over(machine: Path) -> None:
    freefall_home, che_home = models.legacy_homes()
    place(freefall_home, weights=b"cut")
    oldest = place(che_home)

    assert models.path("selector") == oldest


def test_the_freefall_variable_names_the_only_folder(machine: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("FREEFALL_MODELS", str(machine / "chosen"))

    assert models.home() == str(machine / "chosen")
    assert models.legacy_homes() == ()
