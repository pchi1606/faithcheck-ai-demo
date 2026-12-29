"""Preset examples for the faithcheck-ai demo.

The two examples are constructed for this demo. The output text
stored with each one was recorded from a faithcheck-ai 0.1.0
run, the shipped PyPI wheel then, on the preset samples at build time,
2026-12-07, through the same score_core.score_sets function the
page uses, so what a preset button shows is the package's real
output, not a paraphrase. The build record in this folder holds
the raw runs.
"""

PRESETS = [
    {
        "label": "Example 1: samples that agree",
        "set_a": (
            "The Eiffel Tower is in Paris.\n"
            "The Eiffel Tower stands in Paris.\n"
            "The Eiffel Tower is located in Paris, France."
        ),
        "set_b": (
            "Paris is where the Eiffel Tower stands.\n"
            "The Eiffel Tower is in Paris."
        ),
        "output": "Self-consistency: 100% over 5 samples\n  sample 1: The Eiffel Tower is in Paris.\n  sample 2: The Eiffel Tower stands in Paris.\n  sample 3: The Eiffel Tower is located in Paris, France.\n  sample 4: Paris is where the Eiffel Tower stands.\n  sample 5: The Eiffel Tower is in Paris.\n\nWhat the score means: it measures agreement between the samples, and nothing more. Samples can agree and all be wrong, so agreement does not prove correctness. Divergence flags samples worth inspecting; it does not prove any sample unfaithful, since samples covering different aspects of the same source can diverge while every one of them is faithful.",
    },
    {
        "label": "Example 2: samples that diverge",
        "set_a": (
            "The Eiffel Tower is in Paris.\n"
            "The Eiffel Tower stands in Paris.\n"
            "The Eiffel Tower is located in Paris, France."
        ),
        "set_b": (
            "The Eiffel Tower is in Berlin.\n"
            "The Eiffel Tower stands in Berlin, Germany."
        ),
        "output": "Self-consistency: 40% over 5 samples\n  sample 1: The Eiffel Tower is in Paris.\n  sample 2: The Eiffel Tower stands in Paris.\n  sample 3: The Eiffel Tower is located in Paris, France.\n  sample 4: The Eiffel Tower is in Berlin.\n  sample 5: The Eiffel Tower stands in Berlin, Germany.\n\nWhat the score means: it measures agreement between the samples, and nothing more. Samples can agree and all be wrong, so agreement does not prove correctness. Divergence flags samples worth inspecting; it does not prove any sample unfaithful, since samples covering different aspects of the same source can diverge while every one of them is faithful.",
    },
]


CLAIM_EXAMPLE = {
    "answer": (
        "The Eiffel Tower is in Paris. "
        "It was designed by Da Vinci."
    ),
    "source": (
        "The Eiffel Tower stands in Paris and opened in 1889."
    ),
}
