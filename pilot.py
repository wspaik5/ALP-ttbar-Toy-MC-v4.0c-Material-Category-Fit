"""Reproduce the exploratory 17 MeV category fit from v4.0b event generation."""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import brentq
from scipy.special import pdtrik

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'upstream'))
import run_v40b_prereg as parent

MASS_EDGES = np.array([0, 10, 14, 17, 20, 24, 35, 60])
CALIBRATION_SEED = 460
EVALUATION_SEEDS = tuple(range(450, 458))
N_TOYS = 16_000
BACKGROUND_FLOOR = 0.05
METHODS = ('one_full_cut', 'two_full_cut', 'two_no_full_cut')
TAG = parent.R37.R35


def sample(seed):
    context = parent.R33.make_context(seed)
    return TAG.tag_arrays('M', context, 0)


def mass_histograms(events, selected):
    """Return weighted mass yields in the near and far categories."""
    distance = np.abs(events['zm'][:, None] - parent.endcap_sim.DISK_Z)
    near = np.any(
        distance <= parent.endcap_sim.DISK_HW + 2 * events['sz'][:, None],
        axis=1,
    )
    return np.array([
        np.histogram(
            1000 * events['m'][selected & category],
            bins=MASS_EDGES,
            weights=events['w'][selected & category],
        )[0]
        for category in (near, ~near)
    ])


def expected_limit(signal, background, toy_seed):
    """Find the pilot's median-background CLs-like crossing at 0.05."""
    signal, background = signal.ravel(), background.ravel()
    if np.any(signal < 0) or np.any(background <= 0):
        raise ValueError('Invalid templates for the Poisson model')
    rng = np.random.default_rng(toy_seed)
    background_only = rng.poisson(background, size=(N_TOYS, len(background)))
    uniforms = rng.random((N_TOYS, len(background)))

    def objective(strength):
        weights = np.log1p(strength * signal / background)
        score = background_only @ weights
        median = np.median(score)
        signal_plus_background = np.ceil(pdtrik(uniforms, background + strength * signal))
        numerator = np.mean(signal_plus_background @ weights <= median + 1e-12)
        denominator = np.mean(score <= median + 1e-12)
        return numerator / denominator - 0.05

    return brentq(objective, 1e-6, 0.5, xtol=1e-5)


def evaluate_seed(seed, threshold):
    conversions, signal, lc, ls, _, _, removed, _ = sample(seed)
    conversions = TAG.trimmed(conversions, removed)
    selected_signal = mass_histograms(
        signal, signal['base'] & np.isfinite(ls) & (ls >= threshold)
    )
    selected_background = mass_histograms(
        conversions, conversions['base'] & np.isfinite(lc) & (lc >= threshold)
    )
    all_signal = mass_histograms(signal, signal['base'])
    all_background = mass_histograms(conversions, conversions['base'])
    if np.any(selected_signal > all_signal + 1e-7) or np.any(selected_background > all_background + 1e-7):
        raise ValueError('Full-tag selection exceeded the reference candidate set')
    return {
        'seed': seed,
        'signal_full_cut': selected_signal.tolist(),
        'background_full_cut': selected_background.tolist(),
        'signal_no_full_cut': all_signal.tolist(),
        'background_no_full_cut': all_background.tolist(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'rerun.json')
    args = parser.parse_args()
    if not parent.set_config('A', 1):
        raise RuntimeError('Could not apply the A1 configuration')
    conversions, signal, lc, ls, _, _, removed, _ = sample(CALIBRATION_SEED)
    threshold = TAG.scan1(signal, TAG.trimmed(conversions, removed), ls, lc)['t']
    if threshold is None:
        raise ValueError('Calibration returned no cut')
    print(f'Frozen pilot threshold: {threshold:g}', flush=True)
    results = [evaluate_seed(seed, threshold) for seed in EVALUATION_SEEDS]
    for row in results:
        print(f"Generated paired templates for seed {row['seed']}", flush=True)

    def average(key):
        return np.mean([row[key] for row in results], axis=0)

    s_cut = average('signal_full_cut')
    b_cut = average('background_full_cut')
    s_all = average('signal_no_full_cut')
    b_all = average('background_no_full_cut')
    floors = np.maximum(b_cut, BACKGROUND_FLOOR)
    comparisons = {}
    for method, s, raw_b, b in zip(
        METHODS,
        (s_cut.sum(axis=0), s_cut, s_all),
        (b_cut.sum(axis=0), b_cut, b_all),
        (floors.sum(axis=0), floors, np.maximum(b_all, BACKGROUND_FLOOR)),
    ):
        comparisons[method] = {
            'signal': s.tolist(),
            'background_raw': raw_b.tolist(),
            'background_used': b.tolist(),
            'expected_ul': expected_limit(s, b, 7261),
            'expected_ul_background_times_1p2': expected_limit(s, 1.2 * b, 7262),
        }
        print(method, comparisons[method]['expected_ul'], flush=True)
    output = {
        'study': 'Exploratory pilot',
        'configuration': 'v4.0b A1, event arm M, overlay x=0',
        'mass_mev': 17,
        'mass_bin_edges_mev': MASS_EDGES.tolist(),
        'category_order': ['near', 'far'],
        'calibration_seed': CALIBRATION_SEED,
        'evaluation_seeds': list(EVALUATION_SEEDS),
        'full_tag_threshold': threshold,
        'background_floor_per_category_mass_bin': BACKGROUND_FLOOR,
        'poisson_draws_per_hypothesis': N_TOYS,
        'nominal_toy_seed': 7261,
        'background_times_1p2_toy_seed': 7262,
        'per_seed_templates': results,
        'comparisons': comparisons,
    }
    with args.output.open('x') as stream:
        json.dump(output, stream, indent=2, allow_nan=False)
        stream.write('\n')


if __name__ == '__main__':
    main()
