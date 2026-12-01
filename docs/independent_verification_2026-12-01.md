# Independent verification of F3 and F4

Date: 2026-12-01  
Verifier: Codex, acting under the owner's explicit delegated authority in the project conversation.  
Scope: algebra and identification logic only. This is not represented as a handwritten owner whiteboard exercise.

## F3: timestamp understatement

Define the decision/request cutoff as \(t_r\), the backend-level update time as \(t_b\), and the component benchmark measurement time as \(t_m\). The two reported ages at the same decision cutoff are

\[
a = t_r-t_m, \qquad a_b=t_r-t_b.
\]

Subtracting cancels the request time:

\[
u=a-a_b=(t_r-t_m)-(t_r-t_b)=t_b-t_m.
\]

Therefore:

- \(u>0\): the component was measured before the backend update; backend age is too small by \(u\).
- \(u=0\): the two timestamps imply the same age.
- \(u<0\): the component was measured after the backend update; this is not understatement and must not be silently truncated to zero.
- \(u\) is invariant to the chosen request time provided both ages refer to the same snapshot and cutoff.

Sanity check: with \(t_r=100\), \(t_b=90\), and \(t_m=70\), benchmark age is 30, backend age is 10, and \(u=20=t_b-t_m\). Reversing \(t_b\) and \(t_m\) gives \(u=-20\), correctly indicating that backend age is older than component evidence age.

The empirical F3 estimands (median \(u\), and shares above 24, 72, and 168 hours) follow directly. They describe timestamp disagreement, not latent device drift, benchmark accuracy, or application loss.

## F4: age-definition identification

For a published selection at time \(t_s\), let \(t_m^*\) be the latest component measurement available at \(t_s\). Weekly retrievals do not always observe \(t_m^*\) directly.

Let \(t_m^{\mathrm{pre}}\) be the last observed measurement at or before \(t_s\), and \(t_m^{\mathrm{post}}\) the first later retrieval's measurement event.

1. If the next retrieval still reports the same measurement event, no unseen replacement occurred between the pre-retrieval and \(t_s\). Then \(t_m^*=t_m^{\mathrm{pre}}\), so component age \(t_s-t_m^*\) is exactly identified.
2. If the event changes by the next retrieval, an unseen replacement may have occurred before or after \(t_s\). Weekly data identify only bounds; they do not justify assigning the pre-event to the selection time.
3. A claim that component age exceeded backend-level age is certain only when the lower bound on component age exceeds the published backend age. Otherwise the case is bounded/inconclusive.

Counterexample: a pre-retrieval event measured at day 0, selection at day 6, and a new event observed at day 7 does not prove a six-day component age. The replacement could have happened at day 5. Treating the pre-event as exact would bias F4 toward apparent understatement.

## Boundary checks

- The F4 result concerns the released implementation's backend-level age variable; the article text does not mention `last_update_date`.
- F4 does not re-estimate or invalidate the published hardware refresh effect.
- Weekly sampling can establish exact ages for reused events and conservative bounds otherwise; it cannot recover unobserved change times.
- The current development estimates remain exploratory until the frozen blind windows are analyzed.

## Verdict

The F3 algebra is correct and sign-consistent. The F4 rule is valid when exact and bounded cases are kept separate, with no midpoint imputation or post hoc promotion of bounded cases. These definitions are sufficiently clear to freeze, subject to the external registration and attestation gate.
