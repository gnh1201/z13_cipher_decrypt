#!/usr/bin/env python3
"""Search Z13 two-symbol-merge hypotheses against the 2020 US Census name CSVs.

Choose two distinct cipher-symbol classes and treat them as one shared class.
Every unselected class remains distinct. There are C(8,2) = 28 hypotheses.
The matching rule is the same exact 13-position canonical equality pattern used
by scripts/01_z13_quad_merge_search.py.

Expected Census input files in the current working directory:
  Names2020_FirstNames_Sex(Sheet1).csv
  Names2020_LastNames_RaceHispanic(Sheet1).csv

Default outputs are written under the repository data/ directory.

Usage:
  python scripts/05_z13_2merge_search.py
  python scripts/05_z13_2merge_search.py --first-names first.csv --last-names last.csv
"""
import argparse
import csv
import itertools
from collections import Counter, defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / 'data'

CIPHER = ['A', 'E', 'N', '⊕', '⊗', 'K', '⊗', 'M', '⊗', '⊥', 'N', 'A', 'M']
SYMBOLS = list(dict.fromkeys(CIPHER))
END = '\0'


def clean(value):
    return ''.join(ch for ch in str(value).upper() if 'A' <= ch <= 'Z')


def canonical(sequence):
    classes, result = {}, []
    for symbol in sequence:
        if symbol not in classes:
            classes[symbol] = chr(65 + len(classes))
        result.append(classes[symbol])
    return ''.join(result)


def read_counts(path, name_column):
    with open(path, encoding='utf-8-sig', newline='') as stream:
        rows = list(csv.reader(stream))
    header_index = next(
        i for i, row in enumerate(rows)
        if name_column in [cell.strip().upper() for cell in row]
    )
    header = [cell.strip().upper() for cell in rows[header_index]]
    name_index = header.index(name_column)
    count_index = header.index('FREQUENCY (COUNT)')
    counts = Counter()
    for row in rows[header_index + 1:]:
        if len(row) <= max(name_index, count_index):
            continue
        name = clean(row[name_index])
        raw = row[count_index].replace(',', '').strip()
        if not name or not raw:
            continue
        try:
            count = int(float(raw))
        except ValueError:
            continue
        if count > 0:
            counts[name] += count
    return counts


def make_trie(names):
    root = {}
    for name, count in names.items():
        node = root
        for character in name:
            node = node.setdefault(character, {})
        node[END] = (name, count)
    return root


def prefix_mapping(prefix, target):
    mapping, used = {}, {}
    for cipher_class, character in zip(target, prefix):
        if cipher_class in mapping:
            if mapping[cipher_class] != character:
                return None
        else:
            if character in used and used[character] != cipher_class:
                return None
            mapping[cipher_class] = character
            used[character] = cipher_class
    return mapping


def walk(node, target, position, mapping, used, found):
    if position == len(target):
        if END in node:
            found.append(node[END])
        return
    cipher_class = target[position]
    if cipher_class in mapping:
        child = node.get(mapping[cipher_class])
        if child is not None:
            walk(child, target, position + 1, mapping, used, found)
        return
    for character, child in node.items():
        if character == END or character in used:
            continue
        mapping[cipher_class] = character
        used.add(character)
        walk(child, target, position + 1, mapping, used, found)
        used.remove(character)
        del mapping[cipher_class]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--first-names', default='Names2020_FirstNames_Sex(Sheet1).csv')
    parser.add_argument('--last-names', default='Names2020_LastNames_RaceHispanic(Sheet1).csv')
    parser.add_argument('--output-prefix', default=str(DATA_DIR / '05_z13_2merge'))
    args = parser.parse_args()

    firsts = read_counts(args.first_names, 'FIRST NAME')
    lasts = read_counts(args.last_names, 'LAST NAME')
    surnames_by_length = defaultdict(dict)
    for surname, count in lasts.items():
        if 1 <= len(surname) <= 12:
            surnames_by_length[len(surname)][surname] = count
    tries = {length: make_trie(group) for length, group in surnames_by_length.items()}

    match_rows, summary_rows = [], []
    for pair in itertools.combinations(SYMBOLS, 2):
        base, merged = pair[0], set(pair)
        pattern = canonical([base if symbol in merged else symbol for symbol in CIPHER])
        hits = {}
        for first_length in range(1, 13):
            trie = tries.get(13 - first_length)
            if trie is None:
                continue
            for first_name, first_count in firsts.items():
                if len(first_name) != first_length:
                    continue
                mapping = prefix_mapping(first_name, pattern[:first_length])
                if mapping is None:
                    continue
                found = []
                walk(trie, pattern, first_length, mapping.copy(),
                     set(mapping.values()), found)
                for surname, surname_count in found:
                    hits[(first_name, surname)] = (first_count, surname_count)

        scored = sorted(
            ((fc * lc, first, last, fc, lc)
             for (first, last), (fc, lc) in hits.items()),
            reverse=True,
        )
        label = '='.join(pair)
        summary_rows.append({
            'hypothesis': label,
            'merged_symbols': label,
            'pattern': pattern,
            'match_count': len(scored),
        })
        for rank, (proxy, first, last, fc, lc) in enumerate(scored, 1):
            match_rows.append({
                'hypothesis': label,
                'pattern': pattern,
                'rank_within_hypothesis': rank,
                'first_name': first,
                'surname': last,
                'first_count': fc,
                'surname_count': lc,
                'marginal_count_product_proxy': proxy,
            })

    summary_path = Path(f'{args.output_prefix}_hypothesis_summary.csv')
    matches_path = Path(f'{args.output_prefix}_name_matches.csv')
    with summary_path.open('w', newline='', encoding='utf-8') as stream:
        writer = csv.DictWriter(
            stream, fieldnames=['hypothesis', 'merged_symbols', 'pattern', 'match_count'],
            lineterminator='\n')
        writer.writeheader()
        writer.writerows(summary_rows)
    fields = [
        'hypothesis', 'pattern', 'rank_within_hypothesis', 'first_name',
        'surname', 'first_count', 'surname_count',
        'marginal_count_product_proxy',
    ]
    with matches_path.open('w', newline='', encoding='utf-8') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator='\n')
        writer.writeheader()
        writer.writerows(match_rows)

    unique_pairs = {(row['first_name'], row['surname']) for row in match_rows}
    matched_hypotheses = sum(row['match_count'] > 0 for row in summary_rows)
    print(f'First-name entries: {len(firsts):,}')
    print(f'Surname entries: {len(lasts):,}')
    print(f'Hypotheses: {len(summary_rows):,} (expected 28)')
    print(f'Matched hypotheses: {matched_hypotheses:,}')
    print(f'Matching rows: {len(match_rows):,}')
    print(f'Unique name pairs: {len(unique_pairs):,}')
    print(f'Wrote: {summary_path} and {matches_path}')


if __name__ == '__main__':
    main()
