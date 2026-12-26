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
| Arabic abstracts: models repeat their top words more (often over 3,000 uses vs under 2,000) and use fewer region or field terms among them | Al-Shaibani and Ahmed, arXiv 2505.23276 | Study |
| About 1 in 277 PubMed papers in early 2026 cited a paper that does not exist, vs 1 in 2,828 in 2023 | Topaz et al., Lancet 2026, via Retraction Watch | Study, secondary report |

## Where sources disagree

- **"Not X but Y":** Pangram reports 3 times the human rate; Zavus found almost no overall difference, with higher rates in LinkedIn posts and abstracts. Edit it for style; do not treat it as proof.
- **Em dashes:** high in some models, close to zero in others.
- **Passive voice:** one study found less of it in GPT-4o; reviews of other work report more. Not usable as a sign.
- **Delve, tapestry:** strong in 2023 and 2024, near zero in tests of late 2026 models.

## Why no sign is proof

- Seven detectors wrongly labelled 61% of 91 TOEFL essays by second-language writers as AI (Liang et al., Patterns 2023).
- Human Arabic articles lightly polished by AI (10%) were often misjudged: one commercial detector fell from 96% accuracy to as low as 12%, depending on the polishing model (arXiv 2511.16690).
- Detectors trained on formal Arabic abstracts did well there, but results dropped sharply on social media text across models (arXiv 2505.23276).
- People pick up AI habits from reading AI text, so the gap narrows with time.
- Percentages above describe large collections. They cannot be turned into a probability for one text.

## Main sources

- Wikipedia, "Signs of AI writing", with its Markup and Style subpages: https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing
- https://arxiv.org/abs/2406.07016
- https://arxiv.org/abs/2410.16107
- https://arxiv.org/abs/2505.23276
- https://arxiv.org/abs/2511.16690
- https://pmc.ncbi.nlm.nih.gov/articles/PMC10382961/
- https://retractionwatch.com/2026-05-07/one-in-277-pubmed-indexed-papers-in-2026-shows-fabricated-references-says-analysis/
- https://www.pangram.com/ar/signs-of-ai-writing
- https://zavus.ai/guides/signs-of-ai-writing/
- https://tracysheen.com/resources/articles/ai-writing-tells-2026
- https://icmje.acponline.org/recommendations/browse/artificial-intelligence/ai-use-by-authors.html
