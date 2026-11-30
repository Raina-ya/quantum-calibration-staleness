# Theory sketch: what is and is not identified

Status: analytic draft with elementary proofs; not yet a frozen manuscript claim.

Let a reported component metric be

\[
Y_{i,t}=\theta_{i,t}+\varepsilon_{i,t},
\]

where \(\theta_{i,t}\) is latent device performance and \(\varepsilon_{i,t}\) is benchmark error. A public history supplies one reported value at each irregular component-specific measurement time.

## Non-identifiability construction

For any observed finite sequence \(y_{i,t}\), both of the following reproduce it exactly:

1. no drift: \(\theta_{i,t}=0\), \(\varepsilon_{i,t}=y_{i,t}\);
2. no measurement error: \(\theta_{i,t}=y_{i,t}\), \(\varepsilon_{i,t}=0\).

More generally, any decomposition \(a_{i,t}\) gives \(\theta_{i,t}=a_{i,t}\) and \(\varepsilon_{i,t}=y_{i,t}-a_{i,t}\). Thus public point histories alone do not identify drift and measurement error separately. A useful selection guarantee needs replicates, a benchmark-error model, a drift bound, or another structural restriction.

This construction is an observational-equivalence proof: the two mechanisms imply the same observed finite sequence but different latent paths. No estimator based only on that sequence can distinguish them without an additional restriction.

## Bounded-uncertainty selection

Suppose smaller loss is better and candidate \(j\)'s current latent loss lies in \([L_j,U_j]\). Candidate \(j\) is a robust unique winner if

\[
U_j < \min_{k\ne j} L_k.
\]

The non-dominated candidate set is

\[
\mathcal C=\{j: L_j\le \min_k U_k\}.
\]

These conditions are sharp for a rectangular uncertainty set. If \(U_j<\min_{k\ne j}L_k\), candidate \(j\) wins at every admissible point. If the inequality fails, an admissible endpoint assignment makes some competitor tie or beat it. Likewise, \(j\) can minimize at some admissible point exactly when setting it to \(L_j\) and its competitors to their upper endpoints does not leave it above the smallest competitor upper endpoint.

If \(|\varepsilon_j|\le e_j\), the latent metric changes at rate at most \(d_j\), and its evidence age is \(a_j\), then the elementary interval

\[
[L_j,U_j]=[Y_j-e_j-d_j a_j,\;Y_j+e_j+d_j a_j]
\]

is valid under those assumptions. The contribution is not this interval rule by itself; it must come from the quantum-specific asynchronous composition, empirically defensible bounds, or a sharper result.

For a layout loss that is a nonnegative weighted sum of component losses, summing the component lower and upper endpoints gives the exact range over a rectangular component uncertainty set: every term is monotone, and the lower and upper corners attain the two endpoints. Negative or interaction weights require a different propagation rule.

## Next proof obligations

- State the observation times and target decision time precisely.
- Extend from a scalar component to a monotone layout score without hiding mixed ages in one timestamp.
- Determine whether rectangular component bounds are scientifically defensible or need coupled constraints.
- Distinguish a robust winner, a candidate set, and abstention.
- Never estimate both \(e_j\) and \(d_j\) from the same unreplicated history without an identifying assumption.
