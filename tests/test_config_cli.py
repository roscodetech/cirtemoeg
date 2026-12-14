"""BuildConfig metric resolution + CLI entry point."""

from __future__ import annotations

import pytest
from fontTools.ttLib import TTFont

from perfect_font.cli import main
from perfect_font.config import BuildConfig
from perfect_font.metrics import ENDINGS, Metrics


def test_config_defaults_to_strict_sans():
    cfg = BuildConfig()
    m = cfg.metrics()
    assert not m.overshoot_enabled
    assert cfg.stem == "Cirtemoeg-Sans"


def test_config_optical_and_mono_naming():
    cfg = BuildConfig(mono=True, optical=True)
    assert cfg.metrics().overshoot_enabled
    assert cfg.stem == "Cirtemoeg-Mono-Optical"


def test_flat_alternative_is_its_own_family():
    cfg = BuildConfig(ending="flat")
    assert cfg.metrics().ending == "flat"
    assert (cfg.family_name, cfg.stem) == ("Cirtemoeg Flat", "Cirtemoeg-Flat-Sans")


def test_stemless_alternative_is_its_own_family():
    cfg = BuildConfig(stemless=True)
    assert not cfg.metrics().stem_corners
    assert (cfg.family_name, cfg.stem) == ("Cirtemoeg Stemless", "Cirtemoeg-Stemless-Sans")
    assert BuildConfig().metrics().stem_corners
    assert BuildConfig(stemless=True, ending="upright").family_name == "Cirtemoeg Upright Stemless"


def test_config_metric_overrides():
    cfg = BuildConfig(cap_height=800, stroke=100, overshoot=20, optical=True)
    m = cfg.metrics()
    assert m.cap_height == 800
    assert m.stroke == 100
    assert m.x_height == 400
    assert m.round_top(400) == 420


@pytest.mark.compile
def test_cli_builds_mono_font(tmp_path):
    rc = main(["--mono", "--out", str(tmp_path)])
    assert rc == 0
    assert (tmp_path / "Cirtemoeg-Mono.otf").exists()
    ttf = tmp_path / "Cirtemoeg-Mono.ttf"
    assert ttf.exists()
    assert TTFont(ttf)["post"].isFixedPitch != 0


@pytest.mark.compile
def test_cli_builds_the_alternatives_beside_the_main_font(tmp_path):
    for ending in ENDINGS:
        assert main(["--ending", ending, "--out", str(tmp_path)]) == 0
    names = {TTFont(tmp_path / f"{stem}.ttf")["name"].getDebugName(1)
             for stem in ("Cirtemoeg-Sans", "Cirtemoeg-Upright-Sans", "Cirtemoeg-Flat-Sans")}
    assert names == {"Cirtemoeg Sans", "Cirtemoeg Upright Sans", "Cirtemoeg Flat Sans"}


@pytest.mark.compile
def test_cli_all_builds_every_family(tmp_path):
    assert main(["--all", "--out", str(tmp_path)]) == 0
    families = ("Cirtemoeg", "Cirtemoeg-Upright", "Cirtemoeg-Flat", "Cirtemoeg-Stemless")
    assert {p.stem for p in tmp_path.glob("*.ttf")} == {
        f"{family}-{style}" for family in families for style in ("Sans", "Mono")}


def test_unknown_ending_is_rejected():
    with pytest.raises(ValueError, match="ending must be one of"):
        Metrics(ending="wavy")
