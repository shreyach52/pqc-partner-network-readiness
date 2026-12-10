# Formula slide (Role A)

1. **Readiness per target** (key exchange, signature), states V / T / R:
   log p(s|E) = log pi(s) + sum_i r_i * log L(e_i | s);  p'(s) proportional to p(s)^tau
   pi = tier prior, r_i = reliability x type multiplier, L = likelihood tables (assumptions), tau = 2.0 (calibrated on synthetic data only).
2. **Confidence** = (1 - normalised entropy of p') x evidence-type coverage (attestation 0.5, questionnaire 0.3, scan 0.2) x freshness exp(-age/3).
3. **Exposure per flow** (Mosca): X + Y > Z. X = record lifetime, Y = migration time (V: Y, T: 0.5 Y, R: 0), Z ~ triangular(min, mode, max) years to a quantum computer.
4. **Partner risk** = sum over its flows of weight x criticality x E[exposure | readiness for that flow], normalised by the largest partner total.
5. **Downstream**: E_v = 1 - (1 - risk_v) x product over upstream u of (1 - alpha x w_uv x risk_u), alpha = 0.5.
6. **Ask next**: sample worlds from posteriors; U = sum of Bernoulli variances of top-k membership; value of resolving partner j = U - E[U | state of j]; score = value x evidence quality / effort.
7. **Sensitivity**: perturb priors and reliability by +/-30%, re-rank, report top-k stability.
Signed records use signature readiness (FIPS 204/205); partner APIs use key-exchange readiness (FIPS 203, hybrid).
