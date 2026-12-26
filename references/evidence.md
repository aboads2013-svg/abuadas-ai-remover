# Evidence behind the signs

Collected 26 December 2026. "Vendor" means the source sells a detector or an editing tool, so read its numbers with that in mind.

## What has been measured

| Finding | Source | Type |
|---|---|---|
| 379 excess style words in 2024 PubMed abstracts, 66% of them verbs; at least 13.5% of abstracts processed with an LLM. "Delves" 28 times the expected rate, "underscores" 13.8, "showcasing" 10.7 | Kobak et al., arXiv 2406.07016v5 | Study |
| Instruction-tuned models use present participle clauses 2 to 5 times as often as people and nominalizations 1.5 to 2 times; GPT-4o used agentless passive about half as often | Reinhart et al., PNAS 2025, arXiv 2410.16107 | Study |
| Per 10,000 words, AI vs human: Markdown 90 vs 8, em dashes 17 vs 2, bulleted lists 28 vs 3, threes 19 vs 5, "not just X but Y" 3 vs 1 | Pangram | Vendor |
| When AI polishes human text: genuinely 12.5x, roughly 7.7x, plenty of 7.2x, rather than 3.7x; sentence length variation 0.56 to 0.59 vs 0.65 | Zavus, 7,554 passage pairs | Vendor |
| Claude Opus 5.5: "this matters" 116x, "looking ahead, the" 40x, dependable 23x, quietly 11x | Graphite, reported by Inc. and T. Sheen | Secondary report |
| Arabic abstracts: in three of four models the top word appeared over 3,000 times, vs 1,972 in the human set (raw counts); human top words included more field and region terms | Al-Shaibani and Ahmed, arXiv 2505.23276 | Preprint |
| About 1 in 277 PubMed papers in the first seven weeks of 2026 cited a paper that does not exist, vs 1 in 2,828 in 2023 | Topaz et al., Lancet 2026 | Correspondence, read via Retraction Watch |
| "Crucial" appeared in 60.6% of MDPI full texts in 2025, vs 29.8% in 2021; "intricate" and "delve" are falling | arXiv 2604.07565 | Preprint |
| medRxiv Discussions with at least one em dash: 4.23% before ChatGPT, 20.3% in 2025 | PMC13895410 | Study |

## Our own test on human text

We ran the scanner on nursing texts from PubMed published 2017 to 2021, before ChatGPT. Rules were adjusted on the same texts, so expect somewhat more false alarms elsewhere.

| | 695 abstracts, version 1 | 695 abstracts, version 2 | 23 full articles, version 2 |
|---|---|---|---|
| Strong matches | 0 | 0 | 0 |
| Medium matches | 44 | 11 | 8 |
| Weak matches | 285 | 171 | 89 |
| Texts with two different medium signs | 2 | 0 | 0 |

One medium match is therefore normal in human writing. Student essays and Arabic papers have not been measured this way.

## Where sources disagree

- **"Not X but Y":** Pangram reports 3 times the human rate; Zavus found almost no overall difference, with higher rates in LinkedIn posts and abstracts. Edit it for style; do not treat it as proof.
- **Em dashes:** high in some models, close to zero in others.
- **Passive voice:** GPT-4o used less of it than people in one study. Not usable as a sign.
- **Delve, tapestry:** strong in 2023 and 2024, near zero in tests of late 2026 models.

## Why no sign is proof

- Seven detectors wrongly labelled 61% of 91 TOEFL essays by second-language writers as AI (Liang et al., Patterns 2023).
- One commercial detector judged 92% of untouched human Arabic articles correctly, but only 12% after light polishing (10%) by some models (arXiv 2511.16690, preprint).
- Within Arabic social media text, detectors trained on one model often missed another's output: F1 fell to 29% (arXiv 2505.23276, preprint).
- Screens covering 23 model versions flagged one in eight human abstracts, or missed one in three from the newest models (arXiv 2610.11599, preprint).
- Percentages above describe large collections. They cannot be turned into a probability for one text.

## Main sources

- Wikipedia, "Signs of AI writing", with its Markup and Style subpages: https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing
- https://arxiv.org/abs/2406.07016
- https://arxiv.org/abs/2410.16107
- https://arxiv.org/abs/2505.23276
- https://arxiv.org/abs/2511.16690
- https://arxiv.org/abs/2604.07565
- https://arxiv.org/abs/2610.11599
- https://pmc.ncbi.nlm.nih.gov/articles/PMC13895410/
- https://pmc.ncbi.nlm.nih.gov/articles/PMC10382961/
- https://retractionwatch.com/2026-05-07/one-in-277-pubmed-indexed-papers-in-2026-shows-fabricated-references-says-analysis/
- https://www.pangram.com/ar/signs-of-ai-writing
- https://zavus.ai/guides/signs-of-ai-writing/
- https://tracysheen.com/resources/articles/ai-writing-tells-2026
- https://icmje.acponline.org/recommendations/browse/artificial-intelligence/ai-use-by-authors.html
