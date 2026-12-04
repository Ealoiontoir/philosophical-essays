"""BTC-Ω · Update 001 · Data Foundation + Geometry + Null models.
Input: Coin Metrics Community btc.csv (PriceUSD, daily close, UTC), snapshot file in this folder.
Output: results.json (embedded into the page).
"""
import hashlib, json, itertools, sys, datetime
import numpy as np, pandas as pd

SNAP = 'btc_coinmetrics_snapshot.csv'
RNG = np.random.default_rng(20261204)          # fixed seed = capsule date
NSIM = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
HALVINGS = pd.to_datetime(['2012-11-28', '2016-07-09', '2020-05-11', '2024-04-20'])

raw = open(SNAP, 'rb').read()
df = pd.read_csv(SNAP, usecols=['time', 'PriceUSD', 'HashRate', 'AdrActCnt', 'FeeTotNtv', 'TxCnt', 'SplyCur', 'CapMrktCurUSD'])
df['time'] = pd.to_datetime(df.time)
df = df.dropna(subset=['PriceUSD']).set_index('time')
px = df.PriceUSD
dates = px.index

# ---------------- episodes (pre-registered rule) ----------------
def segments(p):
    """Split a price array into ATH-to-next-ATH segments. Returns list of (peak_i, trough_i, recover_i or None)."""
    p = np.asarray(p)
    runmax = np.maximum.accumulate(p)
    is_ath = p >= runmax  # new (or equal) all-time high
    ath_idx = np.flatnonzero(is_ath)
    out = []
    for k, i in enumerate(ath_idx):
        j = ath_idx[k + 1] if k + 1 < len(ath_idx) else None
        if j is not None and j == i + 1:
            continue
        end = j if j is not None else len(p)
        if end - i < 2:
            continue
        t = i + int(np.argmin(p[i:end]))
        out.append((i, t, j))
    return out

def episodes(p, th):
    res = []
    for i, t, j in segments(p):
        depth = 1 - p[t] / p[i]
        if depth >= th:
            res.append(dict(peak_i=i, trough_i=t, rec_i=j, depth=depth))
    return res

def epoch_of(i, idx):
    d = idx[i]
    return int(np.searchsorted(HALVINGS.values, np.datetime64(d), side='right'))

def cycles_by_epoch(p, idx, th=0.5):
    """Rule B: in each halving epoch keep the deepest ATH episode (depth >= th) whose peak lies in that epoch."""
    best = {}
    for e in episodes(p, th):
        ep = epoch_of(e['peak_i'], idx)
        if ep not in best or e['depth'] > best[ep]['depth']:
            best[ep] = e
    return [best[k] for k in sorted(best)]

def describe(e, p, idx):
    i, t, j = e['peak_i'], e['trough_i'], e['rec_i']
    return dict(peak_date=str(idx[i].date()), peak=round(float(p[i]), 2), trough_date=str(idx[t].date()), trough=round(float(p[t]), 2),
                depth_pct=round(100 * e['depth'], 2), abs_drop=round(float(p[i] - p[t]), 2), decline_days=int(t - i),
                recovery_days=(int(j - t) if j is not None else None), recovered=j is not None)

P = px.values
variants = {'close': px, 'sma7': px.rolling(7).mean(), 'sma30': px.rolling(30).mean()}
sens = {}
for name, s in variants.items():
    s = s.dropna(); arr = s.values; idx = s.index
    sens[name] = {
        'ruleB_cycles': [describe(e, arr, idx) for e in cycles_by_epoch(arr, idx)],
        'counts': {str(int(th * 100)): len(episodes(arr, th)) for th in (0.2, 0.3, 0.4, 0.5)},
    }
allA = [describe(e, P, dates) for e in episodes(P, 0.5)]
ep20 = [describe(e, P, dates) for e in episodes(P, 0.2)]
cyc = sens['close']['ruleB_cycles']

# peak multiples between successive Rule-B cycle peaks (+ ongoing peak)
peaks = [c['peak'] for c in cyc]
mult = [dict(frm=cyc[k - 1]['peak_date'][:4], to=cyc[k]['peak_date'][:4], G=round(peaks[k] / peaks[k - 1], 4), lnG=round(float(np.log(peaks[k] / peaks[k - 1])), 4)) for k in range(1, len(cyc))]

# ---------------- trend tests ----------------
def kendall_tau(x):
    n = len(x); s = 0
    for a in range(n):
        for b in range(a + 1, n):
            s += np.sign(x[b] - x[a])
    return s / (n * (n - 1) / 2)

def exact_p_le(x):
    """P(tau <= observed) under random ordering (exact permutation)."""
    obs = kendall_tau(x); n = len(x)
    perms = list(itertools.permutations(range(n)))
    cnt = sum(kendall_tau([x[i] for i in pm]) <= obs + 1e-12 for pm in perms)
    return obs, cnt / len(perms)

complete = [c for c in cyc if c['recovered']]
depths_complete = [c['depth_pct'] for c in complete]
tauB, pB = exact_p_le(depths_complete)
depthsA = [e['depth_pct'] for e in allA if e['recovered']]
tauA = kendall_tau(depthsA)
# permutation p for A (n may be large -> Monte Carlo permutations)
permA = np.array([kendall_tau(list(RNG.permutation(depthsA))) for _ in range(20000)])
pA = float((permA <= tauA + 1e-12).mean())
lnG = [m['lnG'] for m in mult]
tauG, pG = exact_p_le(lnG) if len(lnG) <= 8 else (kendall_tau(lnG), None)

# ---------------- realized volatility ----------------
r = np.diff(np.log(P))
rv = pd.Series(r, index=dates[1:]).rolling(365).std() * np.sqrt(365)
rv_year = (pd.Series(r, index=dates[1:]).groupby(dates[1:].year).std() * np.sqrt(365)).round(4)

# ---------------- null models ----------------
def ewma_sigma(x, lam=0.94):
    s = np.empty_like(x); v = np.var(x[:30])
    for k, xi in enumerate(x):
        s[k] = np.sqrt(v); v = lam * v + (1 - lam) * xi * xi
    return s

sig = ewma_sigma(r)
z = r / sig

def geometry_stats(path):
    cs = cycles_by_epoch(path, dates)
    comp = [c for c in cs if c['rec_i'] is not None]
    d = [c['depth'] for c in comp]
    pk = [path[c['peak_i']] for c in cs]
    lg = [np.log(pk[k] / pk[k - 1]) for k in range(1, len(pk))]
    return dict(n=len(comp), tau=(kendall_tau(d) if len(d) >= 3 else np.nan), drop=(d[0] - d[-1] if len(d) >= 2 else np.nan),
                taug=(kendall_tau(lg) if len(lg) >= 3 else np.nan), last=(d[-1] if d else np.nan))

def sim_shuffle():
    return P[0] * np.exp(np.concatenate([[0], np.cumsum(RNG.permutation(r))]))

def sim_volscaled():
    return P[0] * np.exp(np.concatenate([[0], np.cumsum(RNG.permutation(z) * sig)]))

from arch import arch_model
am = arch_model(r * 100, mean='Constant', vol='GARCH', p=1, q=1, dist='t')
fit = am.fit(disp='off')
garch_params = {k: round(float(v), 5) for k, v in fit.params.items()}

def sim_garch():
    sim = am.simulate(fit.params, nobs=len(r), burn=500)
    return P[0] * np.exp(np.concatenate([[0], np.cumsum(sim['data'].values / 100)]))

obs = geometry_stats(P)
nulls = {}
for name, fn in [('shuffle', sim_shuffle), ('volscaled', sim_volscaled), ('garch_t', sim_garch)]:
    st = [geometry_stats(fn()) for _ in range(NSIM)]
    n = np.array([s['n'] for s in st]); tau = np.array([s['tau'] for s in st]); drop = np.array([s['drop'] for s in st]); taug = np.array([s['taug'] for s in st])
    ok = n >= 4
    nulls[name] = dict(
        nsim=NSIM,
        share_ge4_complete=round(float(ok.mean()), 4),
        p_tau_le_obs=round(float(np.mean(ok & (tau <= obs['tau'] + 1e-12))), 4),
        p_tau_le_obs_given4=round(float(np.mean(tau[ok] <= obs['tau'] + 1e-12)) if ok.any() else float('nan'), 4),
        p_drop_ge_obs_given4=round(float(np.mean(drop[ok] >= obs['drop'] - 1e-12)) if ok.any() else float('nan'), 4),
        p_both_given4=round(float(np.mean((tau[ok] <= obs['tau'] + 1e-12) & (drop[ok] >= obs['drop'] - 1e-12))) if ok.any() else float('nan'), 4),
        p_taug_le_obs=round(float(np.nanmean(np.where(np.isnan(taug), np.nan, (taug <= obs['taug'] + 1e-12).astype(float)))), 4),
        tau_hist=np.histogram(tau[ok], bins=[-1.01, -0.99, -0.5, -0.01, 0.01, 0.5, 0.99, 1.01])[0].tolist(),
    )

# ---------------- feature snapshot (core subset available in Coin Metrics) ----------------
feat_cols = {'PriceUSD': 'price', 'CapMrktCurUSD': 'market_cap', 'SplyCur': 'supply', 'HashRate': 'hash_rate', 'FeeTotNtv': 'fees', 'AdrActCnt': 'active_addresses', 'TxCnt': 'transaction_count'}
features = {v: dict(first=str(df[k].dropna().index.min().date()), last=str(df[k].dropna().index.max().date()), n=int(df[k].notna().sum())) for k, v in feat_cols.items()}
derived = ['returns_1d', 'returns_7d', 'returns_30d', 'returns_90d', 'volatility_7d', 'volatility_30d', 'volatility_90d', 'skew', 'kurtosis', 'drawdown', 'time_under_water']

# yearly closes for chart (downsampled weekly)
wk = px.resample('W').last()
out = dict(
    edition='update-001', computed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),
    snapshot=dict(source='Coin Metrics Community · btc.csv · PriceUSD', url='https://raw.githubusercontent.com/coinmetrics/data/master/csv/btc.csv',
                  sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw), first=str(dates[0].date()), last=str(dates[-1].date()), days=len(px), missing_days=0,
                  price_type='daily close (Coin Metrics reference rate, UTC)', intraday='not available in this source'),
    rule=dict(episode='segment between successive all-time highs (close); trough = lowest close; depth = 1 - trough/peak; recovered when close exceeds peak',
              ruleA='every episode with depth >= 50%', ruleB='per halving epoch, the deepest episode with depth >= 50% whose peak lies in that epoch'),
    ath=dict(capsule_working=124720, coinmetrics_close=round(float(P.max()), 2), coinmetrics_close_date=str(dates[int(P.argmax())].date())),
    cycles=cyc, mult=mult, ruleA=allA, ep20=ep20, sens={k: v for k, v in sens.items()},
    trend=dict(ruleB_depths=depths_complete, tau=round(tauB, 3), p_exact=round(pB, 4), ruleA_n=len(depthsA), ruleA_tau=round(tauA, 3), ruleA_p=round(pA, 4),
               lnG=lnG, tau_lnG=round(tauG, 3), p_lnG=(round(pG, 4) if pG is not None else None)),
    vol_year={str(k): v for k, v in rv_year.items()},
    observed=dict(tau=obs['tau'], drop=round(obs['drop'], 4), taug=obs['taug']),
    nulls=nulls, garch=garch_params,
    features=features, derived=derived,
    weekly=[[str(i.date()), round(float(v), 2)] for i, v in wk.items()],
)
json.dump(out, open('results.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps({k: out[k] for k in ['ath', 'cycles', 'mult', 'trend', 'observed', 'nulls', 'garch', 'vol_year']}, ensure_ascii=False, indent=1))
print('ruleA', [(e['peak_date'], e['depth_pct'], e['recovered']) for e in allA])
print('counts', {k: v['counts'] for k, v in sens.items()})
print('sens B', {k: [(c['peak_date'], c['depth_pct']) for c in v['ruleB_cycles']] for k, v in sens.items()})
