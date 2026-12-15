# Methodology

**Design.** Secondary, cross-sectional, observational analysis of 395 students. Associations only.

**Preparation.** Raw file preserved. Types, missing values (none), duplicates (none) and documented ranges (no violations) checked. No rows removed or edited. Indicators `zero_final` (G3 = 0) and `below_10` (G3 < 10) added to a working copy.

**Samples.** Primary: all 395. Sensitivity: the 357 with G3 > 0 (a selected group, not representative).

**Tests.** Spearman ρ with Bonett–Wright CI (ordinal or skewed predictors); Welch t with Hedges g and a Mann–Whitney check (two groups); Kruskal–Wallis with ε² (several groups); Pearson r for G1/G2; χ² or Fisher with Cramér's V, and Mann–Whitney with rank-biserial r, for the zero-grade profile. Benjamini–Hochberg q-values within each sample.

**Background model.** OLS, HC3 errors: `G3 ~ school + sex + age + address + Medu + famsup + studytime + failures + schoolsup + goout + absences`. Predictors chosen on ecological-framework grounds after initial exploration (not pre-registered). Ordinal variables entered as linear scores. G1/G2 excluded.

**Progression model.** OLS, HC3: G3 on G1, G2, and both.

**Diagnostics.** VIF, residual and Q-Q plots, Breusch–Pagan, Jarque–Bera, repeated 10-fold cross-validation (20 repeats, seed 42).

**Exploratory items.** Logistic model for zero grades (38 events; absences excluded because of complete separation). The "G1 below 10" flag was identified after seeing the data and needs validation on another cohort.

**Limitations.** Two Portuguese schools; 2008 data; self-report; coarse measures; no income measure; bounded outcome with a mass at zero; unexplained zeros; mirror-sourced file.
