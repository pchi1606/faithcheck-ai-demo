"""Lock the demo to the shipped package version and caveat.

The demo once named and pinned faithcheck-ai 0.1.0 while the
package on PyPI was 0.1.2, and it showed only the agreement
score. These tests keep the pin, the page text, the claim
check, and the benchmark caveat in step.
"""

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import score_core  # noqa: E402
from presets import CLAIM_EXAMPLE, PRESETS  # noqa: E402


class StubScorer:
    """Fixed scorer: Paris claims are entailed, others are not."""

    def score(self, premise, hypothesis):
        """Return fixed entailment and contradiction scores."""
        if "Paris" in premise and "Paris" in hypothesis:
            return {"entailment": 1.0, "contradiction": 0.0}
        if "Paris" in premise and "Berlin" in hypothesis:
            return {"entailment": 0.0, "contradiction": 1.0}
        return {"entailment": 0.0, "contradiction": 0.0}


def read(name):
    """Read one demo file as text."""
    return (ROOT / name).read_text(encoding="utf-8")


def test_pin_matches_named_version():
    """Requirements pin equals the version the page names."""
    assert score_core.PACKAGE_VERSION == "0.1.2"
    assert "faithcheck-ai[nli]==0.1.2" in read("requirements.txt")


def test_no_stale_version_outside_recorded_examples():
    """Old version appears only as a labelled recorded run."""
    for name in ("streamlit_app.py", "README.md", "presets.py"):
        text = read(name)
        for match in __import__("re").finditer("0.1.0", text):
            window = text[max(0, match.start() - 160):match.end() + 80]
            assert "recorded" in window, (name, window)
    assert "0.1.0" not in read("score_core.py")
    assert "0.1.0" not in read("requirements.txt")


def test_caveat_counts_present_everywhere():
    """The 69 and 71 of 75 caution rides on page and README."""
    for text in (score_core.CLAIM_CAVEAT, read("README.md")):
        assert "69 of 75" in text
        assert "71 of 75" in text
        assert "short" in text and "not been measured" in text
    assert "CLAIM_CAVEAT" in read("streamlit_app.py")


def test_claim_check_names_passage_behind_each_mark():
    """Claim check renders marks with their passages."""
    out = score_core.check_claims(
        CLAIM_EXAMPLE["answer"],
        CLAIM_EXAMPLE["source"],
        scorer=StubScorer(),
    )
    assert "1/2 claims supported" in out
    assert "claim 1: passage 1 (supported)" in out
    assert "claim 2: passage 1 (uncertain)" in out
    assert "69 of 75" in out and "71 of 75" in out


def test_claim_check_picks_best_passage():
    """A claim rests on the passage that supports it best."""
    out = score_core.check_claims(
        "The Eiffel Tower is in Paris.",
        "Nothing relevant here.\n\nThe Eiffel Tower is in Paris.",
        scorer=StubScorer(),
    )
    assert "claim 1: passage 2 (supported)" in out


def test_claim_check_empty_input_is_plain():
    """Empty input asks for text instead of scoring."""
    assert score_core.check_claims("", "source") == (
        score_core.NEED_CLAIM_TEXT
    )
    assert score_core.check_claims("answer", "") == (
        score_core.NEED_CLAIM_TEXT
    )


def test_agreement_check_still_works():
    """Agreement tab logic is unchanged and honest."""
    out = score_core.score_sets(
        PRESETS[0]["set_a"], PRESETS[0]["set_b"], scorer=StubScorer()
    )
    assert "Self-consistency:" in out
    assert "does not prove correctness" in out
    assert score_core.score_sets("one", "") == score_core.NEED_TWO_TEXT


def test_parse_passages_splits_on_blank_lines():
    """Passages split on blank lines, blanks dropped."""
    assert score_core.parse_passages("a\n\n b \n\n\n") == ["a", "b"]
    assert score_core.parse_passages("a\n   \nb") == ["a", "b"]
    assert score_core.parse_passages("") == []


def test_version_warning_fires_on_drift(monkeypatch):
    """A drifted install is named on the page, not hidden."""
    monkeypatch.setattr(score_core, "__version__", "0.1.2")
    assert score_core.version_warning() == ""
    monkeypatch.setattr(score_core, "__version__", "0.1.0")
    warning = score_core.version_warning()
    assert "0.1.2" in warning and "0.1.0" in warning


def test_claim_tab_comes_first():
    """The claim check is the first tab a visitor sees."""
    app = read("streamlit_app.py")
    assert 'st.tabs(["Claim check", "Agreement score"])' in app
    assert "PACKAGE_VERSION" in app


def test_unrelated_passage_warning_present():
    """The banana passage warning rides with every result."""
    out = score_core.check_claims(
        CLAIM_EXAMPLE["answer"],
        CLAIM_EXAMPLE["source"],
        scorer=StubScorer(),
    )
    assert "nothing to do" in out
    assert "bananas" in out
    assert "bananas" in read("README.md")


def test_scorer_is_cached():
    """One scorer is built and reused across clicks."""
    app = read("streamlit_app.py")
    assert "@st.cache_resource" in app
    assert app.count("scorer=get_scorer()") == 2
