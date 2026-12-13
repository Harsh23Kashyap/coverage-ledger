# Coverage Ledger

[Open the audit desk](https://harsh23kashyap.github.io/coverage-ledger/)

Trace the words and records behind a transcription score. Compare normalization choices, support policies and exact denominators; export an audit receipt. Local text comparisons stay in the browser.

Related to [Addressing Auditing Pitfalls in Automatic Speech Recognition Technologies](https://arxiv.org/abs/2506.08846v3), by Mei, Choi, Schellmann, Sloane and Koenecke. The complete pinned 44-page paper and selected released code were read. This project does not reproduce its clinical-data findings or correct its published results.

## What the study found

On 96 authored bundles, receipts match complete enumeration exactly across 5,184 conditions. Holding the overall group fixed, 25 bundles have more than one ordering across declared audit choices (posthoc decomposition). The broad full certificate varies for all 96 because it also includes different groups—different estimands, not conflicting answers to one question. No detection gain over complete enumeration, recognition improvement or real-system prevalence claim. [FINDINGS.md](FINDINGS.md) separates these results and limitations.

## Run and reproduce

Python 3.10+ standard library and Node 18+; no package installation, API, model or GPU:

```sh
python3 verify_release.py
python3 -m http.server 8000 --directory website
```

For a new collection, keep the preserved first/fresh directories unchanged:

```sh
python3 collect.py /tmp/coverage-ledger-new-run
python3 check.py /tmp/coverage-ledger-new-run
```

The collector refuses to overwrite a directory containing files. Independent recursive edit distance and exact rational arithmetic verify 48,480 eligible distances, all provenance/support/rates/certificates; browser arithmetic matches all 5,184 conditions. First and fresh collections are byte-identical. Frozen protocol 8c02993 preceded outcomes. Posthoc descriptive decomposition is explicitly separate.

## Using the desk

Pick a corpus, missingness mask and group, then inspect the three support policies. A missing record and a failed empty transcript have different meanings. Empty normalized references have no WER denominator. Lower WER is better, but an undefined comparison is neither a tie nor zero error. WER can exceed 100%.

The raw token trace preserves authored filler/fragment tags and original token indices. This is not an automatic linguistic classifier. Local examples use whitespace tokenization and lowercase only, up to 200 tokens per text. No audio or semantic/hallucination judgment is performed. Scientific saved cases are read-only; personal notes stay in browser storage and exports.

No patient records, provider API outputs, original source PDFs or author code are redistributed. Original cohort reproduction requires source permission/licensing review and is unperformed. The authors already handle missing hypotheses as empty strings; that strong control is retained. [PAPER_READ_LEDGER.md](PAPER_READ_LEDGER.md) records reading boundaries. [QA.md](QA.md) records observed checks, failed attempts and manual gaps. Independent project by Harsh Kashyap; no affiliation or endorsement implied.
