# Methodology

**Question.** How are classroom participation and LMS activity associated with academic performance across educational stages, and how do these relationships differ between middle-school and high-school students?

**Design.** Cross-sectional, observational, descriptive and associational. No causal or predictive claim is made.

**Data.** xAPI-Edu-Data, 480 records (see `data/README.md`). All 480 records form the primary analysis; four sensitivity versions test the duplicate and stage–grade issues.

**Methods**
1. Audit: structure, ranges, duplicates, stage × grade consistency.
2. Description: counts, percentages, Wilson 95% intervals, medians and means by stage and class.
3. Association: Spearman's ρ (Bonett–Wright 95% CI) between each indicator and the ordered class (Low=1, Medium=2, High=3).
4. Stage differences: Fisher-z heterogeneity test; bootstrap CIs (5,000 resamples, seed 42) for differences in ρ; Holm correction across four indicators.
5. Group comparisons: Kruskal–Wallis with ε², Dunn's test with Holm correction, probability of superiority.
6. Stage × class: χ² with Monte-Carlo permutation p-value, Cramér's V.
7. Relative engagement groups: within-stage percentile composite, bottom and top quarters, with seven alternative definitions as sensitivity.
8. Adjusted models: proportional-odds ordinal logistic regression (indicators, recorded absence, family and demographic variables), VIF, a bootstrap check of the proportional-odds assumption, likelihood-ratio tests of indicator × stage interactions. McFadden R² is in-sample and descriptive.

**Not done by design:** thresholds for "good" engagement, individual-student judgements, predictive accuracy claims, longitudinal inference.

Reproduce: `pip install -r requirements.txt`, then run notebooks 01–04 in order from `notebooks/`.
