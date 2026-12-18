# Full-text judge protocol, version 2 (LLM-as-judge; same decision rules as human coding protocol version 2)

For each case, read the title, abstract, claims (possibly truncated) and the opening of the description, then answer:

1. **`env_scope`: what kind of function does the invention mainly have?** (categories below)
2. **`green_label`: is it green?** An invention is green if its **primary technical function reduces greenhouse-gas
   emissions or supports adaptation to climate change, including the environmental technologies that climate-change
   technology schemes treat as mitigation or adaptation: air-quality and emission control, water and wastewater treatment
   and water saving, and waste processing and recycling.** `green_label` = 1 if `env_scope` is `climate` or `env_in_scope`;
   0 if `env_other` or `none`; U if `env_scope` is U.

Read all of the text: the claims define what is protected; the description often states the purpose and technical effect.

## Do not use
Classification codes, patent numbers, assignee names, outside knowledge of who filed it, web searches, or any other file.
Judge only from the text of the case.

## `env_scope` categories
| Value | Primary function | Examples |
|---|---|---|
| `climate` | Directly reduces greenhouse-gas emissions or energy/fuel use, enables low-carbon energy, captures or stores greenhouse gases, or improves resilience to climate impacts, **through a mechanism stated in the text** | wind-turbine blade; heat-pump control that cuts electricity use; EV battery management; CO2 capture; flood barrier |
| `env_in_scope` | Air-quality or emission control, water or wastewater treatment, water saving, or waste processing and recycling, **with no stated greenhouse-gas or energy effect** | catalytic converter, particulate filter, NOx/SO2 control; wastewater or drinking-water treatment; sludge processing; paper or plastics recycling process; hazardous-waste treatment |
| `env_other` | Some other environmental purpose, or an environmental benefit that is clearly secondary | consumer product made from recycled material; soil decontamination; fertiliser that reduces nutrient loss; cabin-air filter |
| `none` | No environmental or climate function | generic machine part, chemical synthesis, software, medical device |

## Decision rules
1. **Mechanism, not topic.** `climate` needs a stated mechanism (how the invention reduces emissions, saves energy, enables low-carbon energy, captures greenhouse gases or improves climate resilience). A mention of "environment", "green" or "efficiency" alone is not enough.
2. **Primary function.** Judge the invention's main purpose. A generic device that *could* be used in a green application is `none`, unless the text states that application and the mechanism. This applies to `env_in_scope` too: an engine part is `none` unless its stated main purpose is emission control.
3. **Efficiency counts only if stated.** Lower energy use, lower fuel consumption or lower emissions must be stated as a technical effect of the invention, not just as a general benefit.
4. **Enabling components count** when the text explicitly ties them to a low-carbon system (e.g., a battery-management circuit for an electric vehicle, a component of a wind turbine): `climate`. A component of an emission-control system (e.g., a mounting mat for a catalytic converter) is `env_in_scope`.
5. **Fossil-fuel technologies** (extraction, conventional combustion) are `none`, unless the stated main function is emission reduction or capture: greenhouse gases → `climate`; other pollutants (NOx, CO, soot, SO2) → `env_in_scope`.
6. **Pollution control, water and waste.** If the text links them to greenhouse-gas reduction, energy saving or climate adaptation → `climate`. If their main function is air-quality or emission control, water or wastewater treatment, water saving, or waste processing or recycling, without such a link → `env_in_scope`. Other environmental purposes → `env_other`.
7. **When two categories apply**, choose the first that fits, in this order: `climate`, `env_in_scope`, `env_other`, `none`.
8. **U** only if the text is genuinely insufficient or ambiguous after reading everything. Never use `none` as a substitute for "can't tell".

## Output: one JSON object per case, one per line (JSONL), in the order the cases appear
```
{"case_id": "HA-0001", "env_scope": "climate"|"env_in_scope"|"env_other"|"none"|"U",
 "green_label": "1"|"0"|"U", "confidence": "high"|"medium"|"low",
 "domain": "energy"|"transport"|"buildings"|"production"|"ict_efficiency"|"air_quality"|"waste_water"|"carbon_capture"|"adaptation"|"non_green"|"other",
 "basis": "abstract"|"claims"|"description",
 "evidence_quote": "<= 20 words copied verbatim from the text>",
 "reason": "<one sentence>"}
```
`green_label` must follow `env_scope` (climate/env_in_scope → "1"; env_other/none → "0"; U → "U").
`basis` = the part of the text your decision mainly rests on. Use `domain = "non_green"` when `green_label = "0"`.
