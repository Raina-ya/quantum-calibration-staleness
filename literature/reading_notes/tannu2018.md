# Tannu and Qureshi (2018/2019) ??A Case for Variability-Aware Policies for NISQ-Era Quantum Computers

- DOI: `10.1145/3293882.3330557` (conference version; verify final metadata before citation).
- Evidence level: relevant sections read from the 12-page manuscript.
- Direct relevance: foundational variability-aware allocation and routing paper.

## Question and design

The authors collect more than 50 IBM-Q20 characterization reports over 52 days, characterize spatial and temporal variation, define reliability metrics, and propose variation-aware qubit allocation and movement policies.

## Findings relevant here

- Qubits and coupling links vary strongly across space and time.
- Strong links often remain strong and weak links often remain weak, but calibration cycles can reverse apparent quality.
- Minimizing communication or SWAP count need not maximize reliability.
- Steering operations toward stronger components can improve modeled system reliability.

## Clever techniques worth reusing

1. Treat topology decisions and error heterogeneity jointly instead of ranking components in isolation.
2. Distinguish spatial variation from temporal variation.
3. Compare a reliability-aware policy against the conventional shortest-path objective.
4. State the limits of the assumed independent, static error model explicitly.

## Limits and remaining questions

- Historical reports describe variation, but evidence age is not turned into a prospective loss curve.
- The policy model assumes static, uncorrelated errors during evaluation and ignores retention errors.
- The work does not quantify winner's curse from selecting the best reported components.
- It does not provide uncertainty-aware top-k selection, abstention, or temporal holdout evaluation.

## Consequence for this project

Simple variability characterization and ?void weak qubits??are established prior art. The project must study uncertainty in selection itself and evaluate a decision made at time t against later reports without leaking future information.
