# Q&A prep (Role A)

- **How do you get the probabilities?** Reliability-weighted evidence combination with visible priors and likelihoods, all adjustable in the assumptions panel. Not learned; sensitivity shows how far rankings move (+/-30%).
- **Why tau = 2.0?** Without it the model under-reports certainty at the high end on synthetic data. It was tuned on synthetic data, so it must be re-fit on real labels. Say this unprompted.
- **What does confidence mean?** How much usable evidence exists and how sharp the posterior is, not how likely the partner is vulnerable.
- **Why separate signature and key-exchange readiness?** Signed records need long-term authenticity (FIPS 204/205); API traffic needs confidentiality (FIPS 203, hybrid). Public scans see key exchange better than signing.
- **What if a partner shares nothing?** Prior only, confidence 0, drawn faded; ask-next says what to request first.
- **How does ask-next work?** Monte Carlo over worlds drawn from the posteriors; it picks evidence that most reduces uncertainty about who is in the top-k, per unit effort.
- **Is the quantum timeline a prediction?** No, a scenario slider (triangular distribution).
- **What does the what-if assume?** Partners that can migrate within the deadline comply with 80% probability (assumption); others are flagged; counterparties still vulnerable are listed as needing change.
- **Weak points to admit:** hand-set likelihoods, tau tuned on synthetic data, scan is a weak proxy for signing, propagation and compatibility are assumption-based.
