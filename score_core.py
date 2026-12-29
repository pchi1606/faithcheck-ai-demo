"""Core logic for the faithcheck-ai demo.

Two checks run here, both through the shipped package itself.
The claim check splits an answer into sentence level claims and
scores each claim against the source passages a visitor pastes.
The agreement check scores sampled answers against each other.
This module adds no scoring of its own. It parses pasted text,
hands it to the package, and renders the package report with a
plain reading of what the result does and does not mean.

Nothing here writes to disk, prints, or logs. Pasted text
stays in server memory while the session is open. The app
does not save it to disk.
"""

import re

from faithcheckai import __version__, check_faithfulness, self_consistency

PACKAGE_VERSION = "0.1.2"

NEED_TWO_TEXT = (
    "Paste at least two sampled answers in total, one per line "
    "across the two boxes, then score them."
)

NEED_CLAIM_TEXT = (
    "Paste an answer and at least one source passage, then "
    "check the claims."
)

CLAIM_CAVEAT = (
    "One caution before you rely on this. On the RAGTruth "
    "benchmark, whose contexts are long, the default scorer "
    "based pipeline flagged most faithful responses: 69 of 75 "
    "faithful responses in one run and 71 of 75 in the other. "
    "The long contexts are the cause. Each claim entailment score sits "
    "near zero against them, so most claims are marked "
    "uncertain and the response is flagged. Performance on "
    "short passages has not been measured. Treat the result "
    "as a screening signal, not a verdict on truth."
)

CLAIM_READING = (
    "How to read this: each claim is scored against every "
    "passage. Its mark comes from the passage that supports "
    "it best, and the record below names that passage. "
    "Supported means entailment of at least 0.6. Refuted "
    "means contradiction of at least 0.6 and above entailment "
    "on that same passage. Anything else is uncertain. "
    "A mark can rest on a passage that has nothing to do "
    "with the claim. In one test, a passage about bananas "
    "marked a claim about the Eiffel Tower as refuted. "
    "Read the named passage before you trust a mark."
)

AGREEMENT_READING = (
    "What the score means: it measures agreement between the "
    "samples, and nothing more. Samples can agree and all be "
    "wrong, so agreement does not prove correctness. "
    "Divergence flags samples worth inspecting. It does not "
    "prove any sample unfaithful, since samples covering "
    "different aspects of the same source can diverge while "
    "every one of them is faithful."
)


def version_warning():
    """Warn in plain words if the installed package has drifted.

    The page names one package version and the requirements
    file pins that same version. If a deploy ever installs a
    different build, the page says so instead of quietly
    showing the wrong version.
    """
    if __version__ == PACKAGE_VERSION:
        return ""
    return (
        "Version note: this page was built for faithcheck-ai "
        + PACKAGE_VERSION
        + ", but the installed package reports "
        + __version__
        + ". The scores below come from the installed package."
    )


def parse_samples(text):
    """Return one sampled answer per nonblank line."""
    lines = [line.strip() for line in (text or "").splitlines()]
    return [line for line in lines if line]


def parse_passages(text):
    """Return source passages split by blank lines."""
    blocks = re.split(r"\n\s*\n", text or "")
    return [block.strip() for block in blocks if block.strip()]


def check_claims(answer_text, source_text, scorer=None):
    """Check answer claims against pasted source passages.

    The package splits the answer into sentence level claims.
    Each claim is scored against every passage, and the
    rendered record names the passage behind each mark.
    """
    answer = (answer_text or "").strip()
    passages = parse_passages(source_text)
    if not answer or not passages:
        return NEED_CLAIM_TEXT
    report = check_faithfulness(
        answer=answer, contexts=passages, scorer=scorer
    )
    lines = [report.summary(), "", "Passage behind each mark:"]
    for claim in report.claims:
        lines.append(
            "  claim "
            + str(claim.index + 1)
            + ": passage "
            + str(claim.best_context_index + 1)
            + " ("
            + claim.verdict
            + ")"
        )
    lines.extend(["", CLAIM_READING, "", CLAIM_CAVEAT])
    return "\n".join(lines)


def score_samples(samples, scorer=None):
    """Score one sample collection with the shipped package.

    The pasted samples are yielded in order, so the package
    scores exactly what the visitor pasted. With fewer than
    two samples there is no pair to compare, and this
    function says so instead of showing a number.
    """
    if len(samples) < 2:
        return NEED_TWO_TEXT
    pasted = iter(samples)
    report = self_consistency(
        lambda: next(pasted), n=len(samples), scorer=scorer
    )
    return "\n".join([report.summary(), "", AGREEMENT_READING])


def score_sets(set_a_text, set_b_text, scorer=None):
    """Score the two pasted answer sets as one collection."""
    samples = parse_samples(set_a_text) + parse_samples(set_b_text)
    return score_samples(samples, scorer=scorer)
