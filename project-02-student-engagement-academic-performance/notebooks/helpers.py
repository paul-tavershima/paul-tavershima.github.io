"""Shared statistical helpers for Project 02 notebooks (no dependencies beyond numpy/scipy/pandas)."""
import numpy as np, pandas as pd
from scipy import stats
from itertools import combinations

def spearman_ci(x, y, level=0.95):
    """Spearman rho with a Bonett-Wright (2000) confidence interval."""
    r = stats.spearmanr(x, y)[0]; n = len(x)
    z = np.arctanh(r); se = np.sqrt((1 + r**2 / 2) / (n - 3)); q = stats.norm.ppf(0.5 + level / 2)
    return r, np.tanh(z - q * se), np.tanh(z + q * se)

def heterogeneity_test(rs, ns):
    """Chi-square test that independent Spearman correlations are equal (Fisher z, Bonett-Wright variance)."""
    z = np.arctanh(np.array(rs)); v = np.array([(1 + r**2 / 2) / (n - 3) for r, n in zip(rs, ns)]); w = 1 / v
    zbar = (w * z).sum() / w.sum(); q = (w * (z - zbar) ** 2).sum()
    return q, len(rs) - 1, stats.chi2.sf(q, len(rs) - 1)

def boot_diff_rho(a, b, xcol, ycol, reps=5000, seed=42):
    """Bootstrap CI for rho(a) - rho(b), resampling each independent group."""
    rng = np.random.default_rng(seed); out = np.empty(reps)
    for i in range(reps):
        sa = a.sample(len(a), replace=True, random_state=int(rng.integers(1e9)))
        sb = b.sample(len(b), replace=True, random_state=int(rng.integers(1e9)))
        out[i] = stats.spearmanr(sa[xcol], sa[ycol])[0] - stats.spearmanr(sb[xcol], sb[ycol])[0]
    d = stats.spearmanr(a[xcol], a[ycol])[0] - stats.spearmanr(b[xcol], b[ycol])[0]
    return d, *np.percentile(out, [2.5, 97.5])

def kruskal_eps(groups):
    """Kruskal-Wallis H, p and epsilon-squared (H / (n-1))."""
    h, p = stats.kruskal(*groups); n = sum(len(g) for g in groups)
    return h, p, h / (n - 1)

def dunn_holm(df, value, group):
    """Dunn's pairwise rank-sum tests with tie correction and Holm adjustment."""
    ranks = stats.rankdata(df[value]); n = len(df); df = df.assign(_r=ranks)
    _, counts = np.unique(ranks, return_counts=True); tie = 1 - (counts**3 - counts).sum() / (n**3 - n)
    levels = list(df[group].unique()); rows = []
    for a, b in combinations(levels, 2):
        ga, gb = df[df[group] == a]._r, df[df[group] == b]._r
        se = np.sqrt(n * (n + 1) / 12 * tie * (1 / len(ga) + 1 / len(gb)))
        z = (ga.mean() - gb.mean()) / se; rows.append([a, b, z, 2 * stats.norm.sf(abs(z))])
    out = pd.DataFrame(rows, columns=['group_a', 'group_b', 'z', 'p'])
    order = np.argsort(out.p.values); m = len(out); adj = np.empty(m); run = 0
    for rank, i in enumerate(order):
        run = max(run, (m - rank) * out.p.values[i]); adj[i] = min(run, 1)
    out['p_holm'] = adj; return out

def auc_ordinal(x_high, x_low):
    """P(random 'high' student exceeds random 'low' student) + 0.5*ties (common-language effect size)."""
    u = stats.mannwhitneyu(x_high, x_low)[0]; return u / (len(x_high) * len(x_low))

def wilson(k, n, level=0.95):
    z = stats.norm.ppf(0.5 + level / 2); p = k / n
    c = (p + z**2 / (2 * n)) / (1 + z**2 / n); h = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / (1 + z**2 / n)
    return p, c - h, c + h

def cramers_v(tab):
    chi2 = stats.chi2_contingency(tab, correction=False)[0]; return np.sqrt(chi2 / (tab.values.sum() * (min(tab.shape) - 1)))

def perm_chi2(tab, reps=10000, seed=42):
    """Monte-Carlo permutation p-value for chi-square independence (valid with sparse cells)."""
    rng = np.random.default_rng(seed); rows = np.repeat(np.arange(tab.shape[0]), tab.values.sum(axis=1))
    cols = np.concatenate([np.repeat(np.arange(tab.shape[1]), tab.values[i]) for i in range(tab.shape[0])])
    obs = stats.chi2_contingency(tab, correction=False)[0]; cnt = 0
    for _ in range(reps):
        t = np.zeros(tab.shape); np.add.at(t, (rows, rng.permutation(cols)), 1)
        cnt += stats.chi2_contingency(t + 1e-12, correction=False)[0] >= obs - 1e-9
    return (cnt + 1) / (reps + 1)
