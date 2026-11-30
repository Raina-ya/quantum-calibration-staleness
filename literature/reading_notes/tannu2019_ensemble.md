# Tannu and Qureshi (2019) ??Ensemble of Diverse Mappings

- Evidence level: relevant sections read from the 13-page MICRO paper.
- Direct relevance: explicitly rejects blind commitment to the single highest estimated mapping and uses top-k alternatives.

## Question and method

The paper observes that correlated errors can repeatedly favor wrong outputs. It runs multiple logically equivalent physical mappings and combines their output distributions so that mapping-specific correlated errors become less aligned. Candidate mappings are chosen from high compile-time estimated-success mappings and diversified.

## Clever techniques

1. Do not trust the single compile-time winner; preserve a top-k set.
2. Use disagreement across physically distinct mappings as a resource.
3. Execute baseline and proposed policies close together because calibration states change.
4. Separate estimated success at compile time from runtime success and inference strength.

## Relevance and gap

This is direct prior art against claiming that ?op-k rather than top-1??is new. It attributes winner reversals to imperfect calibration, temporal variation, and crosstalk, but does not estimate select-the-best bias, provide an age-indexed regret curve, or calibrate when no candidate is reliable enough. The remaining contribution must concern uncertainty/expiry of the selection evidence, not merely ensemble diversity.
