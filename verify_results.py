"""Check a rerun against the archived exploratory pilot output."""
import argparse
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('rerun', type=Path)
    args = parser.parse_args()
    original = json.loads((ROOT / 'pilot_results.json').read_text())
    new = json.loads(args.rerun.read_text())
    array_sections = ('per_seed_templates', 'comparisons')
    for key in original.keys() - set(array_sections):
        if original[key] != new[key]:
            raise ValueError(f'Configuration mismatch in {key}')
    old_rows, new_rows = original['per_seed_templates'], new['per_seed_templates']
    if len(old_rows) != len(new_rows):
        raise ValueError('Number of evaluation seeds differs')
    for old, row in zip(old_rows, new_rows):
        for key in old:
            np.testing.assert_allclose(old[key], row[key], rtol=1e-9, atol=1e-9, err_msg=key)
    for method, baseline in original['comparisons'].items():
        for key, expected in baseline.items():
            tolerance = 1e-5 if key.startswith('expected_ul') else 1e-9
            np.testing.assert_allclose(
                new['comparisons'][method][key], expected, rtol=1e-9,
                atol=tolerance, err_msg=f'{method}/{key}',
            )
    print('PASS: configuration, weighted templates and expected upper limits')


if __name__ == '__main__':
    main()
