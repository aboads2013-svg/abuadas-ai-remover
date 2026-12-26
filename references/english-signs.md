# English signs

WP codes are shortcuts on Wikipedia's "Signs of AI writing" page. Strength is for one occurrence; a cluster is stronger. For the studies behind the numbers see `evidence.md`.

## 1. Chatbot leftovers (strong)

| Source | Looks like |
|---|---|
| ChatGPT | `contentReference`, `oaicite`, `oai_citation`, `turn0search0`, `iturn0image0`, `attributableIndex` |
| Gemini | `[cite: 1, 2]`, `[span_1](start_span)`, `<mark>` around pasted text |
| Grok | `grok_card`, `grok_render_citation_card_json` |
| DeepSeek | `【85†L261-269】` |
| Perplexity | `[attached_file:1]`, `[web:1]`, `ppl-ai-file-upload` |
| Unidentified | `:::writing{variant="document" id="12345"}` |
| Link tracking | `utm_source=chatgpt.com`: the link came from a chatbot; says nothing about the prose (WP:UTMSOURCE) |
| Chat replies (WP:COLLABCOMM) | "Certainly!", "I hope this helps", "Would you like me to", "Here is a revised version" |
| Blanks (WP:AIPLACEHOLDER) | `[Your Name]`, `[Insert citation]`, `2026-XX-XX`, `INSERT_SOURCE_URL` |
| Refusal or cutoff (WP:AICUTOFF) | "as an AI language model", "as of my last update" |

Raw Markdown (`**bold**`, `## heading`) in a Word file is medium: people who write in Markdown leave it too.

## 2. Content (medium in clusters)

| Sign | Example | Fix |
|---|---|---|
| Inflated importance (WP:AILEGACY) | "marks a pivotal moment in" | keep the fact |
| "Shapes discussions" (WP:ITSHAPESDISCUSSIONS) | "has sparked debate about X, Y and Z" | who said what, or cut |
| Empty -ing ending (WP:SUPERFICIAL) | "..., highlighting the need for" | cut, or give evidence |
| Vague link (WP:AIASSOCIATION) | "was connected with the leadership of" | name the role |
| Vague authority (WP:AIWEASEL) | "experts argue" with no citation | cite or cut |
| Source parade (WP:OVERATTRIBUTION) | listing where something was covered | say what the source says |
| Stilted identification (WP:AIDENTIFY) | "the record identifies her as a nurse" | "she is a nurse" |
| Formula ending (WP:FACESCHALLENGES) | "Despite these challenges, ... Looking ahead" | end on the last real point |
| Stacked caution (WP:AIDISCLAIMER) | "should be treated as X rather than Y", "does not by itself establish" | one limitation, where it matters |
| Generic example | "for example, a busy professional" | a real case from the user, or cut |

## 3. Newer habits, 2026 (medium in clusters)

- **Announced importance:** "this matters", "why X matters", "X is more than a Y; it"
- **Forward closers:** "looking ahead", "what comes next", "adds another layer"
- **Corrective hinge:** "rather than", "rather than simply"
- **Candour words:** genuinely, honestly, truly, "plenty of", roughly
- **Quiet adjectives:** quietly, dependable, clearer, steady, practical
- **Reassurance nobody asked for:** "you're not alone", "you're not imagining it"
- **Staged openers:** "Honestly?", "Here's the thing", "Here's what most people miss"
- **Closing flourish:** a last sentence that sounds like an ending and adds nothing

These come from tests of a few models. Another model may show none of them.

## 4. Language

| Sign | Watch for | Fix |
|---|---|---|
| Dense style words (WP:AIVOCAB) | crucial, pivotal, intricate, foster, underscore, showcase, highlight, notably, robust, landscape, interplay, meticulous, garner, testament, tapestry, delve | plain word |
| Avoiding is/has (WP:AINOCOPULA) | serves as, stands as, boasts, features | is, has |
| Negative parallelism (WP:AIPARALLEL) | "not just X but Y", "it's not X, it's Y" | say both if both are claims (X and Y); state Y only if X is empty |
| Threes (WP:RO3) | three adjectives, three benefits, three clauses | keep what adds something |
| Heavy nouns | "the implementation of the utilization of" | use the verb |
| Section recap (WP:INCONCLUSION) | "In summary", "Overall" repeating the section | cut |
| Swapped synonyms | patients / individuals / participants for one group | one term throughout |

"Delve" and "tapestry" have nearly vanished from newer models. Their absence means nothing; their presence suggests an older tool.
These words are now common in published papers, so a cluster of only these words is weak. "Enhance" and "comprehensive" are ordinary in nursing papers and are not signs.
Keep technical uses: robust standard errors, significant (p < .05), enhanced recovery.

## 5. Rhythm and layout (weak)

- Sentences of nearly equal length; paragraphs of equal size and the same internal shape. This does not apply to abstracts, which are even in human writing too
- The same point repeated in new words. Do not count this for second-language writers
- Title Case In Headings, bold in the middle of prose, bullets that all start with a bold label
- Emoji before headings, keycap numbers, arrows, a rule between every section
- Small tables that should be one sentence; a heading followed by a line repeating it
- Em dashes (WP:AIDASH): rates vary widely by model and some newer ones avoid them. Neither many nor none is evidence

## 6. Not signs (WP:AIDETECTIVE)

Common in human papers, so weak even together with one other sign: "in recent years", "in conclusion", "not only", "studies have shown", "plays a key role", "despite this".

Correct grammar, formal or dry prose, one transition word, curly quotes, missing citations, contractions, mixed registers. Text from before 30 November 2022 is almost never chatbot text.

People more often write (WP:HUMANSIGNS): "there is", "has", simple verbs (used, tried, wrote), definite claims (the first, the only), plain qualifiers (very, perhaps, tends to), and odd, specific details. Keep these when editing.
