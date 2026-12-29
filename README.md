# faithcheck-ai demo

Check an answer against its source, claim by claim, or score
how much sampled answers agree. Both checks run the shipped
faithcheck-ai 0.1.2 package. The app does not save pasted
text to disk. It stays in server memory while your session
is open.

Live demo, deployed on Streamlit Community Cloud from this
repo: https://faithcheck-ai-demo-hfvfgdsuhrgfjdabniwjrq.streamlit.app/

## What it shows

The claim check comes first. Paste an answer and source
passages, separated by a blank line. Each sentence level
claim in the answer is scored against every passage. The
result names the passage behind each mark.

The agreement score comes second. Paste two sets of sampled
answers, one per line. The score is the mean pairwise NLI
entailment over all ordered pairs of the pasted samples.
Agreement does not prove correctness. The samples can agree
and all be wrong.

The stored agreement examples were recorded from
faithcheck-ai 0.1.0 runs when the demo was built. Live
scoring runs the pinned faithcheck-ai 0.1.2 package. If a
deploy installs a different build, the page says so.

## One caution

On the RAGTruth benchmark, whose contexts are long, the
default scorer based pipeline flagged most faithful
responses: 69 of 75 faithful responses in one run
and 71 of 75 in the other. The long contexts are the cause. Each claim
entailment score sits near zero against them, so most
claims are marked
uncertain and the response is flagged. Performance on short
passages has not been measured. Treat the result as a
screening signal, not a verdict on truth.

A mark can rest on a passage that has nothing to do with
the claim. In one test, a passage about bananas marked a
claim about the Eiffel Tower as refuted. Read the named
passage before you trust a mark.

## Links

Package: https://github.com/pchi1606/faithcheck-ai

Install: https://pypi.org/project/faithcheck-ai/

## Run it locally

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```
