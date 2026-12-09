"""faithcheck-ai demo, Streamlit fallback version.

Same demo as app.py (Gradio), rewritten for Streamlit Community
Cloud. A visitor pastes two sets of sampled answers and sees the
agreement score faithcheck-ai 0.1.0 computes: the mean pairwise NLI
entailment over all ordered pairs of the pasted samples, scored by
the shipped package itself through score_core.py.

Why this file exists: the Gradio Lite static Space route runs the
demo in the visitor browser, where the package's default NLI scorer
cannot load (it needs transformers and torch, which Pyodide does
not provide). This Streamlit version runs server side, where the
full faithcheck-ai[nli] install works, so the score is the real NLI
score, not an approximation.

Privacy design: same as the Gradio build. Nothing pasted is stored,
written to disk, or logged. No analytics.

Deploy: copy this file with score_core.py and presets.py into a
public GitHub repo, add requirements-streamlit.txt, and deploy from
Streamlit Community Cloud. Deployment needs his go: it links his
GitHub account to Streamlit. Do not deploy without it.
"""

import streamlit as st

from presets import PRESETS
from score_core import score_sets

TITLE = "faithcheck-ai, agreement score for sampled answers"

INTRO = (
    "Paste two sets of sampled answers, one answer per line, and "
    "score how much they agree. The score is faithcheck-ai's mean "
    "pairwise NLI entailment over all ordered pairs of the pasted "
    "samples, computed by the shipped faithcheck-ai 0.1.0 package. "
    "Nothing you paste is stored."
)

READING = (
    "Agreement measures agreement between the samples, and nothing "
    "more. Samples can agree and all be wrong, so agreement does "
    "not prove correctness. Divergence flags samples worth "
    "inspecting; it does not prove any sample unfaithful."
)

NOTE = (
    "The two sets are scored together as one sample collection. "
    "With fewer than two answers in total there is no pair to "
    "compare, and the page says so instead of showing a number. "
    "The first score takes a while: the NLI model downloads on "
    "first use (about 568 MB) and then runs locally."
)

FOOTER = (
    "faithcheck-ai 0.1.0. Code: "
    "https://github.com/pchi1606/faithcheck-ai . "
    "Install: https://pypi.org/project/faithcheck-ai/"
)


def main():
    """Render the page and wire the score button."""
    st.set_page_config(page_title=TITLE)
    st.title(TITLE)
    st.write(INTRO)
    set_a = st.text_area(
        "Answer set A (one sampled answer per line)", height=150
    )
    set_b = st.text_area(
        "Answer set B (one sampled answer per line)", height=150
    )
    if st.button("Score agreement"):
        st.text(score_sets(set_a, set_b))
    st.write(
        "Load an example (outputs recorded from real "
        "faithcheck-ai 0.1.0 runs):"
    )
    for i, preset in enumerate(PRESETS):
        if st.button(preset["label"], key=f"preset-{i}"):
            st.text_area(
                "Answer set A (one sampled answer per line)",
                value=preset["set_a"],
                height=150,
                key=f"preset-a-{i}",
            )
            st.text_area(
                "Answer set B (one sampled answer per line)",
                value=preset["set_b"],
                height=150,
                key=f"preset-b-{i}",
            )
            st.text(preset["output"])
    st.write(NOTE)
    st.write(FOOTER)


if __name__ == "__main__":
    main()
