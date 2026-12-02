"""Tests for Shareable View Links (v2.6.0).

Pins the ?shape=&cat=&radius=&iter=&sym=&phi= contract between the copy
control, the one-shot applier, the live PRESETS allowlist + category
allowlist + slider-bound clamps, the direct click wiring (no new inline
handlers), the real control IDs in public/index.html, plus the 2.6.0
release version pins.
"""

from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
HTML = (REPO / "public" / "index.html").read_text()


def test_share_button_present_and_wired():
    assert 'id="copyViewLinkBtn"' in HTML
    assert 'aria-label="Copy shareable view link"' in HTML
    assert "getElementById('copyViewLinkBtn')" in HTML
    assert "addEventListener('click'" in HTML
    assert 'id="preset-grid"' in HTML
    for slider in ("param-radius", "param-iterations", "param-symmetry",
                   "param-phi", "param-stroke", "param-rotation"):
        assert f'id="{slider}"' in HTML, f"missing slider {slider}"


def test_oneshot_applier():
    assert "function applyViewFromURL()" in HTML
    assert "function copyViewLink(" in HTML
    assert "function buildViewLink()" in HTML
    assert "function clampNum(" in HTML
    assert "__viewConsumed" in HTML
    assert "applyViewFromURL();" in HTML
    assert "generateGeometry();" in HTML
    assert "renderPresetGrid();" in HTML


def test_values_validated_against_live_data():
    assert "PRESETS.some(p => p.id === shape)" in HTML
    assert "['all', 'sacred', 'crop', 'platonic', 'fractal']" in HTML
    assert "getAttribute('onclick')" in HTML
    for preset in ("flower_of_life", "seed_of_life", "metatrons_cube",
                   "sri_yantra", "fibonacci_spiral", "sunflower_phyllotaxis",
                   "merkaba", "vesica_piscis", "tree_of_life", "torus_vortex"):
        assert f"id: '{preset}'" in HTML, f"missing preset {preset}"


def test_no_new_inline_handlers_for_view_link():
    assert HTML.count('id="copyViewLinkBtn"') == 1
    assert "onclick=\"copyViewLink" not in HTML
    assert "onclick=\"buildViewLink" not in HTML
    assert "onclick=\"applyViewFromURL" not in HTML


def test_version_pinned():
    assert "v2.6 SOVEREIGN" in HTML
    assert "v2.5 SOVEREIGN" not in HTML
    assert '"version": "2.6.0"' in (REPO / "package.json").read_text()
