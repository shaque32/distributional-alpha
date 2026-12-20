# Does concentrating hardship among poorer households amplify or shrink the aggregate cut?

Groups: P = poorest 40% of adults, R = richest 60%. Shares s_P = 0.4, s_R = 0.6.
u_g = share of group g unable to raise the emergency sum. Adult-weighted overall rate U = 0.4 u_P + 0.6 u_R.
D = able_R - able_P = u_P - u_R (percentage points).
Holding U fixed: u_P = U + 0.6 D and u_R = U - 0.4 D.

Per-capita spending c_g. Marginal spending cut after a common payment shock: m_g^c if unable, m_g^a if able.
Delta_g = m_g^c - m_g^a. Aggregate cut per adult:
    K = sum_g s_g c_g [u_g m_g^c + (1 - u_g) m_g^a]
    dK/dD |_U = 0.4*0.6*c_P*Delta_P - 0.6*0.4*c_R*Delta_R = 0.24 (c_P Delta_P - c_R Delta_R)

Amplification (the thesis sign) iff c_P Delta_P > c_R Delta_R, i.e. Delta_P / Delta_R > c_R / c_P.
- If being unable to raise funds raises the cut by the same share of spending in both groups
  (Delta_P = Delta_R), the shift toward the poor SHRINKS aggregate losses whenever c_R > c_P.
- The thesis sign needs the liquidity penalty for poor households to exceed the rich/poor spending ratio.
  Illustration (assumed shares, not data): if the poorest 40% do 15-25% of spending, c_R/c_P = 2.0 to 3.8,
  so the poor penalty must be 2.0 to 3.8 times the rich penalty (code/analysis.py section 3).
- Income weights would overstate c_R / c_P (spending is flatter than income) and bias toward the "shrink" sign.

Verdict on sign: not defensible from published country-level aggregates, because Delta_P and Delta_R are not observed
by country. The directional prediction is withdrawn; the work is retained as a measurement study.
Observation that would overturn: a pre-2024 published estimate of group-specific consumption responses showing
Delta_P / Delta_R above the group spending ratio in the same economy.
