from __future__ import annotations

from pathlib import Path

from runtime.providers import discovery
from tests.providers.test_discovery import FakeClient, listing_for


def test_a_gateway_lists_only_the_models_that_write_text(tmp_path: Path) -> None:
    client = FakeClient({"data": [
        {"id": "deepseek/deepseek-v4.1-flash-1214-ultrafast", "type": "language"},
        {"id": "alibaba/happywan", "type": "video"},
        {"id": "maker/untyped"},
    ]})

    listed = discovery.discover(listing_for("vercel", client, tmp_path, api_key="fake"))

    assert listed == ("deepseek/deepseek-v4.1-flash-1214-ultrafast", "maker/untyped")


def test_another_vendors_model_type_does_not_hide_its_models(tmp_path: Path) -> None:
    client = FakeClient({"data": [{"id": "claude-opus-5-5", "type": "model"}]})

    assert discovery.discover(listing_for("anthropic", client, tmp_path, api_key="fake")) == ("claude-opus-5-5",)
