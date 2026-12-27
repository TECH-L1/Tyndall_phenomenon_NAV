"""Aggregate H15 exactly as protocol_h15.md defines. Reads results_h15/h15.json."""
import json, pathlib
import numpy as np

RES = pathlib.Path(__file__).parents[1] / 'results_h15'
rows = json.load(open(RES / 'h15.json'))
TR = ['T1', 'T2', 'T3', 'T4']
ES = ['B1', 'B2']


def sel(t, run, e, sg):
    return [r for r in rows if r['traj'] == t and r['run'] == run and r['est'] == e and abs(r['sig'] - sg) < 1e-9]


def med(t, run, e, sg, k):
    return float(np.median([r[k] for r in sel(t, run, e, sg)]))


def nd(t, run, e, sg):
    return int(sum(r['pos_rmse'] > 0.5 for r in sel(t, run, e, sg)))


out = []
P = out.append
P('## H15-0 premise: sigma 1 px in high fog, divergent seeds > 3 of 30 in at least 6 of 8 cells (4 trajectories x B1, B2)')
cells = [(t, e) for t in TR for e in ES]
n0 = sum(nd(t, 'high_all4', e, 1.0) > 3 for t, e in cells)
P(f'- cells with more than 3 divergent: {n0} of 8 -> premise {"REPLICATED" if n0 >= 6 else "NOT replicated"}')
P('\n## divergent seeds in high fog (sigma 1 / 2 / 3 px)')
P('| trajectory | B1 | B2 |')
P('|---|---|---|')
for t in TR:
    P(f'| {t} | ' + ' | '.join(' / '.join(str(nd(t, "high_all4", e, sg)) for sg in (1.0, 2.0, 3.0)) for e in ES) + ' |')
P('\n## H15-1: sigma 3 px, divergent <= 3 of 30 in all 8 high-fog cells')
h1 = all(nd(t, 'high_all4', e, 3.0) <= 3 for t, e in cells)
P(f'- max divergent {max(nd(t, "high_all4", e, 3.0) for t, e in cells)} -> {"SUPPORTED" if h1 else "NOT SUPPORTED"}')
P('\n## H15-2a harm in low and medium fog (16 cells: 4 trajectories x {low_all4, medium_repeat2} x B1, B2): sigma 3 / sigma 1 position median <= 1.5 and divergent <= 3 of 30')
lm = [(t, run, e) for t in TR for run in ('low_all4', 'medium_repeat2') for e in ES]
rat_pos = [med(t, run, e, 3.0, 'pos_rmse') / med(t, run, e, 1.0, 'pos_rmse') for t, run, e in lm]
ok_a = sum(rp <= 1.5 and nd(t, run, e, 3.0) <= 3 for rp, (t, run, e) in zip(rat_pos, lm))
P(f'- cells meeting the criterion: {ok_a} of 16 (position ratio {min(rat_pos):.2f} to {max(rat_pos):.2f}); needs 16 of 16 -> {"SUPPORTED" if ok_a == 16 else "NOT SUPPORTED"}')
P('\n## H15-2b attitude in low and medium fog: sigma 3 / sigma 1 attitude median <= 1.1 in at least 14 of 16 cells')
rat_att = [med(t, run, e, 3.0, 'att_rmse') / med(t, run, e, 1.0, 'att_rmse') for t, run, e in lm]
ok_b = sum(r <= 1.1 for r in rat_att)
P(f'- cells meeting the criterion: {ok_b} of 16 (ratio {min(rat_att):.2f} to {max(rat_att):.2f}) -> {"SUPPORTED" if ok_b >= 14 else "NOT SUPPORTED"}')
bad = [(t, run, e, round(r, 2)) for r, (t, run, e) in zip(rat_att, lm) if r > 1.1]
P(f'- cells above 1.1: {bad}')
P('\n## H15-3: fog-matched setting F (sigma 3 px in high fog, sigma 1 px in low and medium) meets H15-1, H15-2a, and H15-2b')
P('- F equals the sigma 1 px results in low and medium fog and the sigma 3 px results in high fog. H15-1 is the same test as above; H15-2a and H15-2b are met by construction (ratio 1.0).')
P(f'- -> {"SUPPORTED" if h1 else "NOT SUPPORTED"} (only H15-1 can fail)')
P('\n## sigma 2 px (descriptive): divergent seeds in high fog and attitude ratio sigma 2 / sigma 1 in low and medium fog')
P(f'- max divergent in high fog at 2 px: {max(nd(t, "high_all4", e, 2.0) for t, e in cells)} of 30')
r2 = [med(t, run, e, 2.0, 'att_rmse') / med(t, run, e, 1.0, 'att_rmse') for t, run, e in lm]
P(f'- attitude ratio sigma 2 / sigma 1 in low and medium fog: {min(r2):.2f} to {max(r2):.2f}; cells above 1.1: {sum(r > 1.1 for r in r2)} of 16')
P('\n## H15-4 beam gain at medium_pair_narrow: B2/B1 attitude ratio <= 0.5 under sigma 3 px in at least 3 of 4 trajectories')
g1 = [med(t, 'medium_pair_narrow', 'B2', 1.0, 'att_rmse') / med(t, 'medium_pair_narrow', 'B1', 1.0, 'att_rmse') for t in TR]
g3 = [med(t, 'medium_pair_narrow', 'B2', 3.0, 'att_rmse') / med(t, 'medium_pair_narrow', 'B1', 3.0, 'att_rmse') for t in TR]
P(f'- ratio at sigma 1 px: {[round(x, 2) for x in g1]}; at sigma 3 px: {[round(x, 2) for x in g3]}')
P(f'- -> {"SUPPORTED" if sum(x <= 0.5 for x in g3) >= 3 else "NOT SUPPORTED"}')
P('\n## medians (position m / attitude deg), sigma 1 px and sigma 3 px')
P('| trajectory | run | est | sigma 1 | sigma 3 |')
P('|---|---|---|---|---|')
for t in TR:
    for run in ('low_all4', 'medium_repeat2', 'medium_pair_narrow', 'high_all4'):
        for e in ES:
            P(f'| {t} | {run} | {e} | {med(t, run, e, 1.0, "pos_rmse"):.3f} / {med(t, run, e, 1.0, "att_rmse"):.3f} | {med(t, run, e, 3.0, "pos_rmse"):.3f} / {med(t, run, e, 3.0, "att_rmse"):.3f} |')
text = '\n'.join(out)
(RES / 'h15_summary.md').write_text(text, encoding='utf-8')
print(text)
