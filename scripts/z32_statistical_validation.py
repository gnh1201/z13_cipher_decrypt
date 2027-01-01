#!/usr/bin/env python3
"""Reproducible statistical controls for the Z32 Binary-Flip observation.

Dependencies: numpy, numba
All positions and ranges are zero-based.
"""
import argparse
from itertools import combinations
import numpy as np
from numba import njit

CIPHER = "C9J|#Ok[AMf8?ORTGX6FDVj%HCELzPW9"
OBSERVED_BITS = "11111111111110111111111110111110"


def binary_flip(ciphertext):
    states = {}
    bits = []
    for symbol in ciphertext:
        states[symbol] = 1 - states.get(symbol, 0)
        bits.append(states[symbol])
    return np.asarray(bits, dtype=np.uint8)


@njit
def global_stat(zero_positions):
    bits = np.ones(32, dtype=np.uint8)
    for k in range(3):
        bits[zero_positions[k]] = 0
    best = 0
    best_length = 0
    best_offset = 0
    for length in range(4, 17):
        for offset in range(1, 17):
            count = 32 - offset - length + 1
            if count <= 0:
                continue
            run = 0
            for start in range(count):
                equal = True
                for j in range(length):
                    if bits[start + j] != bits[start + offset + j]:
                        equal = False
                        break
                if equal:
                    run += 1
                    if run > best:
                        best = run
                        best_length = length
                        best_offset = offset
                else:
                    run = 0
    return best, best_length, best_offset


@njit
def fixed_stat(zero_positions):
    bits = np.ones(32, dtype=np.uint8)
    for k in range(3):
        bits[zero_positions[k]] = 0
    best = 0
    run = 0
    for start in range(32 - 12 - 12 + 1):
        equal = True
        for j in range(12):
            if bits[start + j] != bits[start + 12 + j]:
                equal = False
                break
        if equal:
            run += 1
            if run > best:
                best = run
        else:
            run = 0
    return best


@njit
def simulate_symbol_permutations(trials, seed, observed_global, observed_fixed):
    np.random.seed(seed)
    labels = np.empty(32, dtype=np.int64)
    for i in range(3):
        labels[2 * i] = i
        labels[2 * i + 1] = i
    for i in range(26):
        labels[6 + i] = i + 3
    counts = np.zeros(29, dtype=np.int64)
    zeros = np.empty(3, dtype=np.int64)
    global_exceed = 0
    fixed_exceed = 0
    for trial in range(trials):
        order = labels.copy()
        for i in range(31, 0, -1):
            j = np.random.randint(0, i + 1)
            temp = order[i]
            order[i] = order[j]
            order[j] = temp
        counts[:] = 0
        found = 0
        for position in range(32):
            symbol = order[position]
            counts[symbol] += 1
            if symbol < 3 and counts[symbol] == 2:
                zeros[found] = position
                found += 1
        gs, _, _ = global_stat(zeros)
        fs = fixed_stat(zeros)
        if gs >= observed_global:
            global_exceed += 1
        if fs >= observed_fixed:
            fixed_exceed += 1
    return global_exceed, fixed_exceed


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--trials", type=int, default=1_000_000)
    parser.add_argument("--seed", type=int, default=20270102)
    args = parser.parse_args()

    observed = binary_flip(CIPHER)
    assert "".join(str(int(x)) for x in observed) == OBSERVED_BITS
    zeros = np.flatnonzero(observed == 0).astype(np.int64)
    observed_global, best_length, best_offset = global_stat(zeros)
    observed_fixed = fixed_stat(zeros)

    global_exceed = fixed_exceed = 0
    for zero_tuple in combinations(range(32), 3):
        z = np.asarray(zero_tuple, dtype=np.int64)
        gs, _, _ = global_stat(z)
        fs = fixed_stat(z)
        global_exceed += int(gs >= observed_global)
        fixed_exceed += int(fs >= observed_fixed)

    symbol_global, symbol_fixed = simulate_symbol_permutations(
        args.trials, args.seed, observed_global, observed_fixed
    )
    print("Observed bits:", OBSERVED_BITS)
    print("Observed global maximum run:", observed_global,
          "(window length", best_length, "offset", best_offset, ")")
    print("Observed fixed 12-bit / offset-12 run:", observed_fixed)
    print("Binary-frequency null: exact", global_exceed, "/ 4960 =",
          global_exceed / 4960, "(global);", fixed_exceed, "/ 4960 =",
          fixed_exceed / 4960, "(fixed)")
    print("Symbol-frequency null: Monte Carlo", symbol_global, "/", args.trials,
          "=", (symbol_global + 1) / (args.trials + 1), "(global, plus-one);",
          symbol_fixed, "/", args.trials, "=",
          (symbol_fixed + 1) / (args.trials + 1), "(fixed, plus-one)")
    print("Seed:", args.seed)


if __name__ == "__main__":
    main()
