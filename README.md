# Corrected Y02 green-patent labels: administrative, PatentSBERTa and LLM judgments

This repository holds the patent-level labels behind the study of systematic error in the Y02 green-patent tag (False Green and Silent Green). It also holds a 700-patent validation sample reviewed from full text by two further language models.

**Status:** these are machine labels, not human ground truth. A blinded human audit of the 700-patent sample is in progress.

## Files

| File | Rows | Content |
|---|---:|---|
| `data/y02_labels_admin_tf_llm.parquet` (same content as `.csv.gz`) | 859,129 | Every US granted patent that Y02 or PatentSBERTa labels green, with both LLM judgments, the consensus and the corrected label |
| `data/fulltext_review_700_claude_chatgpt.csv` | 700 | Stratified validation sample with the full-text judgments of Claude and ChatGPT under three definitions of green |
| `prompts/` | | The exact prompt used for Qwen and Gemma, and the full-text protocol given to Claude and ChatGPT |
| `code/` | | Scripts that built these files from the project data |

**Universe.** The study covers 9,075,421 US granted patents. The 8,216,292 patents not in the label file have `y02_admin` = 0 and `tf_green_088` = 0, and they are not green under the corrected label.

## Counts

| | Patents |
|---|---:|
| Y02-tagged (`y02_admin` = 1) | 592,387 |
| PatentSBERTa green at τ = 0.88 (`tf_green_088` = 1) | 608,099 |
| Both green (`disagreement_pool` = `both_green`), not judged | 341,357 |
| Y02 only (`Y02_only`), judged | 251,030 |
| PatentSBERTa only (`TF_only`), judged | 266,742 |
| **False Green** (Y02 only, consensus not green) | **180,384** |
| **Silent Green** (PatentSBERTa only, consensus green) | **29,465** |
| Unresolved (Qwen and Gemma disagree, or either is uncertain) | 117,586 |
| **Corrected green** = Y02 − False Green + Silent Green | **441,468** |

## How the labels were made

1. **Administrative label (`y02_admin`):** CPC Y02 tag at family level, from PATSTAT (Autumn 2025).
2. **PatentSBERTa (`tf_p_green`, `tf_green_088`):** a patent-domain language model fine-tuned to predict Y02 from title and abstract. The threshold is τ = 0.88.
3. **LLM judges:** all disagreements between 1 and 2 were judged by two open-weight models, `Qwen/Qwen2.5-32B-Instruct-AWQ` and `gemma-4-31b-it-w4a16`.
   - **Settings:** vLLM, temperature 0, prompt version `true_green_functional_audit_v2_2026_06_29`.
   - **Input:** title and abstract, plus CPC metadata.
   - **Output:** a green judgment, a benefit type (`direct`, `incidental`, `none`, `uncertain`), confidence, a domain and a short reason.
   - **Mechanism label (`*_mechanism_label`):** 1 if the benefit type is `direct`, 0 if it is `incidental` or `none`, missing if it is `uncertain`.
4. **Consensus (`consensus_label`):** the mechanism label when Qwen and Gemma agree. Otherwise the case is `unresolved`, and unresolved patents keep their Y02 status in `corrected_green`.

**Disclosure.** The CPC metadata in the Qwen and Gemma prompts included the Y02 class and subclass for every `Y02_only` patent. The judges were therefore not blind to the administrative label for that pool. This exposure works against finding False Green. The full-text reviews in the 700-patent file were blind: they saw no codes, patent numbers or labels.

## The 700-patent full-text sample

- **Sample:** 700 patents, stratified by disagreement pool and consensus outcome.
  - 500 disagreement cases come from an earlier validation sample: 241 `Y02_only` and 259 `TF_only`.
  - 100 patents are drawn at random from those both labels call green, and 100 from those both call not green.
  - Cases per stratum: 100 each, except the two unresolved strata (41 and 59).
- **Population weights:** `population_weight` gives the number of patents in the population that each case represents. Use these weights for any population estimate.
- **Full text:** for 695 cases, the reviewers read the title, abstract, claims (up to 7,000 characters) and the opening of the description (up to 10,000 characters). The patent number was masked.
- **Reviewers:** Claude (Anthropic, Claude Opus 5.5) and ChatGPT (OpenAI). They worked independently, under the same protocol (`prompts/`).
- **Categories:** each reviewer coded the invention's primary function into one of four categories, which yield three definitions of green:

| `env_scope` | Narrow | Core (Y02's own scope) | Broad |
|---|:-:|:-:|:-:|
| `climate`: stated climate mechanism | 1 | 1 | 1 |
| `env_in_scope`: air quality or emission control, water, waste, recycling | 0 | 1 | 1 |
| `env_other`: other environmental purpose | 0 | 0 | 1 |
| `none` | 0 | 0 | 0 |

The **strata** (`sample_stratum`):
- Y02_only, consensus not green (False Green)
- Y02_only, consensus green
- Y02_only, unresolved
- TF_only, consensus green (Silent Green)
- TF_only, consensus not green
- TF_only, unresolved
- Y02 and TF both green
- Y02 and TF both not green

## Data dictionary

### `y02_labels_admin_tf_llm`

| Column | Meaning |
|---|---|
| `patent_id` | USPTO patent number |
| `filing_date`, `filing_year` | Filing date and year |
| `y02_admin` | 1 if the patent carries a CPC Y02 tag |
| `tf_p_green` | PatentSBERTa probability of green |
| `tf_green_088` | 1 if `tf_p_green` ≥ 0.88 |
| `disagreement_pool` | `both_green`, `Y02_only` or `TF_only` |
| `qwen_green`, `gemma_green` | The model's raw binary green answer |
| `qwen_benefit_type`, `gemma_benefit_type` | `direct`, `incidental`, `none` or `uncertain` |
| `qwen_mechanism_label`, `gemma_mechanism_label` | 1 if direct, 0 if incidental or none |
| `qwen_confidence`, `gemma_confidence` | `high`, `medium` or `low` |
| `qwen_domain`, `gemma_domain` | Technology domain given by the model |
| `qwen_reason`, `gemma_reason` | Short justification (25 words or fewer) |
| `consensus_label` | Mechanism label when both models agree; empty otherwise |
| `unresolved` | 1 if the models disagree or either is uncertain |
| `false_green` | 1 if `Y02_only` and the consensus is not green |
| `silent_green` | 1 if `TF_only` and the consensus is green |
| `corrected_green` | Corrected label: (Y02 and not False Green) or Silent Green |
| `qwen_model`, `gemma_model`, `prompt_version` | Model checkpoints and prompt version |
| `qwen_prompt_md5`, `gemma_prompt_md5` | MD5 of the exact user prompt, for verification |

The LLM columns are empty for `both_green` patents, which were not judged.

### `fulltext_review_700_claude_chatgpt`

Columns follow the full label file where they overlap. In addition:
- `case_id`, `sample_stratum`, `population_weight` and `fulltext_available` describe the sample.
- For each reviewer (`claude_*`, `chatgpt_*`):
  - `env_scope`;
  - the three derived labels: `narrow`, `core` and `broad`;
  - `green_label`, which is the core label;
  - `confidence`, `domain` and `basis` (the part of the text the decision rests on);
  - `evidence_quote` (copied verbatim from the patent) and `reason`.
- `google_patents_url` links to the patent.

## Main validation results (core definition, 695 patents)

| | Claude | ChatGPT |
|---|---:|---:|
| False Green confirmed (judged not green) | 91% | 87% |
| Silent Green confirmed (judged green) | 86% | 82.5% |
| Agreement with the Qwen+Gemma consensus (κ) | 87% (0.73) | 86% (0.71) |
| Population-weighted precision: Y02 / PatentSBERTa / corrected | 0.37 / 0.39 / 0.51 | 0.46 / 0.47 / 0.62 |

Claude and ChatGPT agree on 91% of cases (κ = 0.81).

## Citation and licence

Citation: *[add the paper reference]*.
Licence: [CC BY 4.0](LICENSE). The licence covers the data, prompts, code and documentation in this repository.
