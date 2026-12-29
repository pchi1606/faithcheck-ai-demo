"""faithcheck-ai demo on Streamlit Community Cloud.

The first tab is the claim check. A visitor pastes an answer
and source passages, and each sentence level claim is scored
against those passages. The second tab is the agreement check
for sampled answers. Both tabs call the shipped package
through score_core.py. The requirements file pins the package
version this page names.

Privacy design: the app does not save pasted text to disk
and does not log it. Pasted text stays in server memory
while the session is open.
"""

import streamlit as st

from presets import CLAIM_EXAMPLE, PRESETS
from score_core import (
    CLAIM_CAVEAT,
    PACKAGE_VERSION,
    check_claims,
    score_sets,
    version_warning,
)

TITLE = "faithcheck-ai, claim check and agreement score"

INTRO = (
    "Check an answer against its source, claim by claim, or "
    "score how much sampled answers agree. Both checks run "
    "the shipped package named in the footer. The app does "
    "not save pasted text to disk. It stays in server memory "
    "while your session is open."
)

CLAIM_INTRO = (
    "Paste an answer and the source passages behind it. "
    "Separate passages with a blank line. Each claim in the "
    "answer gets a mark, and the result names the passage "
    "behind each mark."
)

AGREEMENT_INTRO = (
    "Paste two sets of sampled answers, one answer per line, "
    "and score how much they agree. The score is the mean "
    "pairwise NLI entailment over all ordered pairs of the "
    "pasted samples. Agreement does not prove correctness. "
    "The samples can agree and all be wrong."
)

NOTE = (
    "The first score takes a while. The NLI model downloads "
    "on first use, about 568 MB, and then runs on the demo "
    "server, not on your computer."
)


@st.cache_resource
def get_scorer():
    """Build one NLI scorer and reuse it across clicks."""
    from faithcheckai.nli import NLIScorer

    return NLIScorer()

FOOTER = (
    "faithcheck-ai "
    + PACKAGE_VERSION
    + ". Code: https://github.com/pchi1606/faithcheck-ai . "
    "Install: https://pypi.org/project/faithcheck-ai/"
)


def claim_tab():
    """Render the claim check tab."""
    st.write(CLAIM_INTRO)
    st.write(CLAIM_CAVEAT)
    answer = st.text_area(
        "Answer to check",
        value=CLAIM_EXAMPLE["answer"],
        height=120,
        key="claim-answer",
    )
    source = st.text_area(
        "Source passages, separated by a blank line",
        value=CLAIM_EXAMPLE["source"],
        height=150,
        key="claim-source",
    )
    if st.button("Check claims"):
        st.text(check_claims(answer, source, scorer=get_scorer()))


def agreement_tab():
    """Render the agreement score tab."""
    st.write(AGREEMENT_INTRO)
    set_a = st.text_area(
        "Answer set A, one sampled answer per line", height=150
    )
    set_b = st.text_area(
        "Answer set B, one sampled answer per line", height=150
    )
    if st.button("Score agreement"):
        st.text(score_sets(set_a, set_b, scorer=get_scorer()))
    st.write(
        "Load an example. The stored outputs were recorded "
        "from faithcheck-ai 0.1.0 runs when the demo was "
        "built. Live scoring above runs the pinned "
        "faithcheck-ai "
        + PACKAGE_VERSION
        + " package."
    )
    for i, preset in enumerate(PRESETS):
        if st.button(preset["label"], key="preset-" + str(i)):
            st.text_area(
                "Answer set A, one sampled answer per line",
                value=preset["set_a"],
                height=150,
                key="preset-a-" + str(i),
            )
            st.text_area(
                "Answer set B, one sampled answer per line",
                value=preset["set_b"],
                height=150,
                key="preset-b-" + str(i),
            )
            st.text(preset["output"])


def main():
    """Render the page with the claim check first."""
    st.set_page_config(page_title=TITLE)
    st.title(TITLE)
    st.write(INTRO)
    warning = version_warning()
    if warning:
        st.warning(warning)
    claim, agreement = st.tabs(["Claim check", "Agreement score"])
    with claim:
        claim_tab()
    with agreement:
        agreement_tab()
    st.write(NOTE)
    st.write(FOOTER)


if __name__ == "__main__":
    main()
