"""Ruwwad fork: ASPIRE_BRAND=ruwwad swaps tokens, CSS colours/fonts and logo.

theme.py reads the brand at import time, so each check runs in a fresh
interpreter with the env var set.
"""
import json
import os
import subprocess
import sys


def _run(code, brand="ruwwad", cwd=None):
    env = {**os.environ, "ASPIRE_BRAND": brand} if brand else {
        k: v for k, v in os.environ.items() if k != "ASPIRE_BRAND"}
    env.pop("ASPIRE_BRAND_PATH", None)
    out = subprocess.run([sys.executable, "-c", code], env=env, cwd=cwd,
                         capture_output=True, text=True, check=True)
    return json.loads(out.stdout.strip().splitlines()[-1])


TOKENS = ("import json; from aspire_dash import theme as t; "
          "print(json.dumps([t.ACCENT, t.ASPIRE_NAVY, t.GOLD, t.FONT_FAMILY, "
          "t.LOGO_FILENAME, t.BRAND['name']]))")


def test_ruwwad_tokens():
    accent, navy, gold, font, logo, name = _run(TOKENS)
    assert accent == "#8A1739"
    assert navy == "#3D0A1A"
    assert gold == "#AE9665"
    assert "Sora" in font
    assert logo == "ruwwad-logo.png"
    assert name.startswith("Ruwwad")


def test_default_brand_unchanged():
    accent, _, gold, font, logo, _ = _run(TOKENS, brand=None)
    assert (accent, gold, logo) == ("#004185", "#fbb800", "aspire-logo.png")
    assert "Poppins" in font


def test_setup_app_rebrands_copied_css(tmp_path):
    code = (
        "import json, dash; from aspire_dash import setup_app; "
        f"app = dash.Dash(__name__, assets_folder=r'{tmp_path}'); setup_app(app); "
        f"css = open(r'{tmp_path / '00_aspire_base.css'}', encoding='utf-8').read(); "
        "print(json.dumps(['#8A1739' in css, '#004185' in css.lower(), "
        "'Sora' in css, 'Poppins' in css]))"
    )
    has_maroon, has_blue, has_sora, has_poppins = _run(code)
    assert has_maroon and has_sora
    assert not has_blue and not has_poppins
    assert (tmp_path / "ruwwad-logo.png").exists()


def test_setup_app_default_css_untouched(tmp_path):
    code = (
        "import json, dash; from aspire_dash import setup_app; "
        f"app = dash.Dash(__name__, assets_folder=r'{tmp_path}'); setup_app(app); "
        f"css = open(r'{tmp_path / '00_aspire_base.css'}', encoding='utf-8').read(); "
        "print(json.dumps(['#004185' in css.lower()]))"
    )
    assert _run(code, brand=None) == [True]
