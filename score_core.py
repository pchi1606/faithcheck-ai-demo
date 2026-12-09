"""Core logic for the faithcheck-ai demo Space.

Maps the two pasted answer sets to the shipped faithcheck-ai
package's own agreement check: the pasted lines become the sample
collection, and faithcheckai.self_consistency scores it as the mean
pairwise NLI entailment over all ordered pairs of samples, with the
package's default NLI scorer. This module adds no scoring of its
own: it parses the pasted text, hands the samples to the package,
and renders the package's own report, plus the reading the README
gives for what the score does and does not mean.

Nothing in this module writes to disk, prints, or logs; pasted
answers exist only in memory for the duration of the call.
"""

from faithcheckai import self_consistency

NEED_TWO_TEXT = (
    "Paste at least two sampled answers in total (one per line, "
    "across the two boxes), then score them."
)

READING = (
    "What the score means: it measures agreement between the "
    "samples, and nothing more. Samples can agree and all be "
    "wrong, so agreement does not prove correctness. Divergence "
    "flags samples worth inspecting; it does not prove any sample "
    "unfaithful, since samples covering different aspects of the "
    "same source can diverge while every one of them is faithful."
)


def parse_samples(text):
    """One sampled answer per line; blank lines are ignored."""
    lines = [line.strip() for line in (text or "").splitlines()]
    return [line for line in lines if line]


def score_samples(samples, scorer=None):
    """Score one sample collection with the shipped package.

    generate_fn yields the pasted samples in order, so the package
    scores exactly the answers the visitor pasted. With fewer than
    two samples there is no pair to compare, and the package
    honestly returns score None; this function says so in plain
    words instead of showing a number.
    """
    if len(samples) < 2:
        return NEED_TWO_TEXT
    pasted = iter(samples)
    report = self_consistency(
        lambda: next(pasted), n=len(samples), scorer=scorer
    )
    lines = [report.summary(), "", READING]
    return "\n".join(lines)


def score_sets(set_a_text, set_b_text, scorer=None):
    """Score the two pasted answer sets as one sample collection."""
    samples = parse_samples(set_a_text) + parse_samples(set_b_text)
    return score_samples(samples, scorer=scorer)
