# Sankaran, Karlsson, and Bientinesi 2024 reading note

**Evidence level:** relevant sections read (problem, three methods, experiments, conclusion).

## Contribution

Noisy repeated measurements induce overlapping ranges whose incomparability is not transitive. The paper therefore rejects a forced total order and defines partial rankings. It supplies three graph-based constructions: longest-path depth, a heuristic rank reduction, and connected components of the incomparability graph for the minimum number of ranks.

## Clever techniques

- Turn pairwise better-than/incomparability relations into graph structure instead of collapsing uncertainty into a scalar score.
- Preserve several reasonable rankings when ties are structurally ambiguous.
- Use partial ranks as performance classes for root-cause mining.

## Limits and relevance

The setup assumes repeated measurements for every object and focuses on ranking, not downstream selection loss or asynchronous evidence ages. It directly warns this project not to present a candidate set as a novel ranking concept. Our possible extension is a time-indexed uncertainty relation built from mixed-age quantum evidence, with an explicit select/abstain decision.
