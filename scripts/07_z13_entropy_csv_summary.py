#!/usr/bin/env python3
"""Summarize H3 figures from data/04_z13_repository_name_entropy.csv.

The per-candidate file records 120 candidates from the 340-character
simulation, with 200 trials per candidate. This script does not rerun that
simulation. It reads the committed CSV and reports:

- an approximate per-candidate H3 sampling error,
  |H3_delta / H3_paired_effect_dz| / sqrt(200)
- how many candidate H3 means lie within 0.0008 of Z340 H3
- the candidate closest to Z340 H3
- that candidate's paired p-value, p-value rank, and stored H3_BH_q
- a naive Benjamini-Hochberg adjustment of the 120 H3 p-values alone
- a reconstruction of the stored *_BH_q columns

Usage:
  python scripts/07_z13_entropy_csv_summary.py
  python scripts/07_z13_entropy_csv_summary.py --csv data/04_z13_repository_name_entropy.csv
"""
import argparse
import csv
import math
import statistics
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / 'data'

# Published Z340 ciphertext transcription used by scripts/04_z13_long_cipher_similarity.py.
Z340 = ''.join('''HER>pl^VPk|1LTG2d
Np+B(#O%DWY.<*Kf)
By:cM+UZGW()L#zHJ
Spp7^l8*V3pO++RK2
_9M+ztjd|5FP+&4k/
p8R^FlO-*dCkF>2D(
#5+Kq%;2UcXGV.zL|
(G2Jfj#O+_NYz+@L9
d<M+b+ZR2FBcyA64K
-zlUV+^J+Op7<FBy-
U+R/5tE|DYBpbTMKO
2<clRJ|*5T4M.+&BF
z69Sy#+N|5FBc(;8R
lGFN^f524b.cV4t++
yBX1*:49CE>VUZ5-+
|c.3zBK(Op^.fMqG2
RcT+L16C<+FlWB|)L
++)WCzWcPOSHT/()p
|FkdW<7tB_YOB*-Cc
>MDHNpkSzZO8A|K;+'''.split())
TRIALS = 200
WITHIN = 0.0008
METRICS = (
    'H1', 'H2', 'H3', 'H4', 'IC', 'repeat_bigram_p1', 'repeat_bigram_p19',
)


def entropy(sequence, n):
    grams = [sequence[i:i + n] for i in range(len(sequence) - n + 1)]
    counts = Counter(grams)
    total = len(grams)
    if not total:
        return 0.0
    return -sum((value / total) * math.log2(value / total)
                for value in counts.values())


def bh_adjust(p_values):
    m = len(p_values)
    order = sorted(range(m), key=lambda i: p_values[i])
    adjusted = [0.0] * m
    running = 1.0
    for rank_from_end, index in enumerate(reversed(order)):
        rank = m - rank_from_end
        running = min(running, p_values[index] * m / rank)
        adjusted[index] = min(1.0, running)
    return adjusted


def sampling_error(row):
    delta = float(row['H3_delta'])
    effect = float(row['H3_paired_effect_dz'])
    if effect == 0:
        return float('nan')
    return abs(delta / effect) / math.sqrt(TRIALS)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        '--csv', default=str(DATA_DIR / '04_z13_repository_name_entropy.csv'))
    args = parser.parse_args()

    path = Path(args.csv)
    with path.open(encoding='utf-8-sig', newline='') as stream:
        rows = list(csv.DictReader(stream))

    z340_h3 = entropy(Z340, 3)
    z340_h3_reported = round(z340_h3, 6)
    errors = [sampling_error(row) for row in rows]
    within = [
        row for row in rows
        if abs(float(row['H3_mean']) - z340_h3_reported) <= WITHIN
    ]
    closest = min(
        rows, key=lambda row: abs(float(row['H3_mean']) - z340_h3_reported))
    closest_diff = abs(float(closest['H3_mean']) - z340_h3_reported)

    p_ranked = sorted(rows, key=lambda row: float(row['H3_paired_p']))
    p_rank = next(
        i for i, row in enumerate(p_ranked, 1)
        if row['full_name'] == closest['full_name']
    )

    h3_p = [float(row['H3_paired_p']) for row in rows]
    naive_q = bh_adjust(h3_p)
    closest_index = next(
        i for i, row in enumerate(rows)
        if row['full_name'] == closest['full_name']
    )
    naive_rank = p_rank
    unadjusted_bh_term = (
        float(closest['H3_paired_p']) * len(rows) / naive_rank
    )

    pooled_p = []
    for row in rows:
        for metric in METRICS:
            pooled_p.append(float(row[f'{metric}_paired_p']))
    pooled_q = bh_adjust(pooled_p)
    reconstructed = 0
    mismatches = 0
    cursor = 0
    for row in rows:
        for metric in METRICS:
            stored = float(row[f'{metric}_BH_q'])
            if abs(stored - pooled_q[cursor]) < 1e-12:
                reconstructed += 1
            else:
                mismatches += 1
            cursor += 1

    print(f'Candidates: {len(rows)}')
    print(f'Trials per candidate used for the sampling-error approximation: {TRIALS}')
    print(f'Z340 symbols: {len(Z340)}')
    print(f'Z340 H3: {z340_h3:.12f} (reported as {z340_h3_reported:.6f})')
    print(
        'Approximate H3 sampling error: '
        f'min={min(errors):.6f} median={statistics.median(errors):.6f} '
        f'mean={statistics.mean(errors):.6f} max={max(errors):.6f}'
    )
    print(
        f'Candidates within {WITHIN:.4f} of Z340 H3: '
        f'{len(within)} of {len(rows)}'
    )
    print(
        f'Closest candidate: {closest["full_name"]} '
        f'H3={float(closest["H3_mean"]):.6f} '
        f'diff={closest_diff:.6f}'
    )
    print(
        f'{closest["full_name"]} H3_paired_p={float(closest["H3_paired_p"]):.4f} '
        f'p-rank={p_rank} of {len(rows)} '
        f'H3_BH_q={float(closest["H3_BH_q"]):.4f}'
    )
    print(
        f'Naive H3-only BH term p*m/rank for {closest["full_name"]}: '
        f'{unadjusted_bh_term:.4f}'
    )
    print(
        f'Naive BH q on the {len(rows)} H3 p-values for {closest["full_name"]}: '
        f'{naive_q[closest_index]:.4f}'
    )
    print(
        f'Stored BH q values reconstructed from all {len(pooled_p)} '
        f'candidate-metric p-values: {reconstructed} matched, {mismatches} mismatched'
    )
    print(
        'The stored H3_BH_q column is the Benjamini-Hochberg adjustment of '
        'the 120 candidates times 7 metrics, not of the 120 H3 p-values alone.'
    )


if __name__ == '__main__':
    main()
