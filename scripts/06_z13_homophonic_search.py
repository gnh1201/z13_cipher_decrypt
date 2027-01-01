#!/usr/bin/env python3
"""Count Z13 first-name + surname concatenations under homophonic substitution.

A concatenation of total length 13 fits the working Z13 repeated-symbol pattern
under homophonic substitution when equal cipher symbols map to equal letters.
Different cipher symbols may map to the same letter. Simple substitution is the
stricter bijective case: different cipher symbols must map to different letters.

The same homophonic set is recovered as the union of one-to-one matches over
every set partition of the 8 distinct cipher symbols (Bell(8) = 4,140), using
the same exact-pattern trie matching as 01/02/03/05.

Expected Census input files in the current working directory:
  Names2020_FirstNames_Sex(Sheet1).csv
  Names2020_LastNames_RaceHispanic(Sheet1).csv

Default outputs are written under the repository data/ directory.

Usage:
  python scripts/06_z13_homophonic_search.py
  python scripts/06_z13_homophonic_search.py --first-names first.csv --last-names last.csv
"""
import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / 'data'

CIPHER = ['A', 'E', 'N', '⊕', '⊗', 'K', '⊗', 'M', '⊗', '⊥', 'N', 'A', 'M']
SYMBOLS = list(dict.fromkeys(CIPHER))
END = '\0'
# Positions that share a cipher symbol must share a letter.
EQUALITY_GROUPS = ((0, 11), (2, 10), (7, 12), (4, 6, 8))
BASELINE_PATTERN = 'ABCDEFEGEHCAG'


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


def set_partitions(items):
    items = list(items)

    def rec(index, blocks):
        if index == len(items):
            yield tuple(tuple(block) for block in blocks)
            return
        item = items[index]
        for block in blocks:
            block.append(item)
            yield from rec(index + 1, blocks)
            block.pop()
        blocks.append([item])
        yield from rec(index + 1, blocks)
        blocks.pop()

    yield from rec(0, [])


def homophonic_ok(text):
    return (
        text[0] == text[11]
        and text[2] == text[10]
        and text[7] == text[12]
        and text[4] == text[6] == text[8]
    )


def names_by_length(counts, max_length):
    grouped = defaultdict(list)
    for name, count in counts.items():
        if 1 <= len(name) <= max_length:
            grouped[len(name)].append((name, count))
    return grouped


def concatenation_total(firsts_by_length, lasts_by_length):
    total = 0
    for first_length in range(1, 13):
        total += (
            len(firsts_by_length[first_length])
            * len(lasts_by_length[13 - first_length])
        )
    return total


def find_homophonic_matches(firsts_by_length, lasts_by_length):
    matches = []
    for first_length in range(1, 13):
        last_length = 13 - first_length
        lasts = lasts_by_length[last_length]
        if not lasts:
            continue
        surname_positions = sorted({
            position - first_length
            for group in EQUALITY_GROUPS
            for position in group
            if position >= first_length
        })
        indexed = defaultdict(list)
        for surname, surname_count in lasts:
            internally_ok = True
            for group in EQUALITY_GROUPS:
                letters = [
                    surname[position - first_length]
                    for position in group
                    if position >= first_length
                ]
                if letters and len(set(letters)) > 1:
                    internally_ok = False
                    break
            if not internally_ok:
                continue
            key = tuple(surname[position] for position in surname_positions)
            indexed[key].append((surname, surname_count))

        for first_name, first_count in firsts_by_length[first_length]:
            internally_ok = True
            for group in EQUALITY_GROUPS:
                letters = [
                    first_name[position]
                    for position in group
                    if position < first_length
                ]
                if letters and len(set(letters)) > 1:
                    internally_ok = False
                    break
            if not internally_ok:
                continue

            required = {}
            conflict = False
            for group in EQUALITY_GROUPS:
                first_letters = [
                    first_name[position]
                    for position in group
                    if position < first_length
                ]
                if not first_letters:
                    continue
                if len(set(first_letters)) > 1:
                    conflict = True
                    break
                needed = first_letters[0]
                for position in group:
                    if position < first_length:
                        continue
                    surname_position = position - first_length
                    previous = required.get(surname_position)
                    if previous is not None and previous != needed:
                        conflict = True
                        break
                    required[surname_position] = needed
                if conflict:
                    break
            if conflict:
                continue

            if surname_positions and all(
                position in required for position in surname_positions
            ):
                key = tuple(required[position] for position in surname_positions)
                candidates = indexed.get(key, [])
            else:
                candidates = []
                for key, items in indexed.items():
                    if all(
                        required.get(position, key[i]) == key[i]
                        for i, position in enumerate(surname_positions)
                    ):
                        candidates.extend(items)

            for surname, surname_count in candidates:
                if homophonic_ok(first_name + surname):
                    matches.append(
                        (first_name, surname, first_count, surname_count)
                    )
    return matches


def injective_matches(pattern, firsts_by_length, tries):
    found_pairs = []
    for first_length in range(1, 13):
        trie = tries.get(13 - first_length)
        if trie is None:
            continue
        for first_name, first_count in firsts_by_length[first_length]:
            mapping = prefix_mapping(first_name, pattern[:first_length])
            if mapping is None:
                continue
            found = []
            walk(trie, pattern, first_length, mapping.copy(),
                 set(mapping.values()), found)
            for surname, surname_count in found:
                found_pairs.append(
                    (first_name, surname, first_count, surname_count)
                )
    return found_pairs


def partition_pattern(partition):
    replacement = {}
    for block in partition:
        for symbol in block:
            replacement[symbol] = block[0]
    return canonical([replacement[symbol] for symbol in CIPHER])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        '--first-names', default='Names2020_FirstNames_Sex(Sheet1).csv')
    parser.add_argument(
        '--last-names', default='Names2020_LastNames_RaceHispanic(Sheet1).csv')
    parser.add_argument('--output-prefix', default=str(DATA_DIR / '06_z13_homophonic'))
    args = parser.parse_args()

    firsts = read_counts(args.first_names, 'FIRST NAME')
    lasts = read_counts(args.last_names, 'LAST NAME')
    firsts_by_length = names_by_length(firsts, 12)
    lasts_by_length = names_by_length(lasts, 12)
    lasts_dict_by_length = {
        length: dict(items) for length, items in lasts_by_length.items()
    }
    tries = {
        length: make_trie(group)
        for length, group in lasts_dict_by_length.items()
    }

    total = concatenation_total(firsts_by_length, lasts_by_length)
    homophonic = find_homophonic_matches(firsts_by_length, lasts_by_length)
    homophonic_pairs = {(first, last) for first, last, _, _ in homophonic}
    bijective = [
        row for row in homophonic
        if canonical(row[0] + row[1]) == BASELINE_PATTERN
    ]

    partitions = list(set_partitions(SYMBOLS))
    union = set()
    matching_rows = 0
    partitions_with_match = 0
    for partition in partitions:
        hits = injective_matches(
            partition_pattern(partition), firsts_by_length, tries)
        matching_rows += len(hits)
        if hits:
            partitions_with_match += 1
        union.update((first, last) for first, last, _, _ in hits)

    scored = sorted(
        (
            (fc * lc, first, last, fc, lc)
            for first, last, fc, lc in homophonic
        ),
        reverse=True,
    )
    matches_path = Path(f'{args.output_prefix}_name_matches.csv')
    fields = [
        'rank', 'first_name', 'surname', 'first_count', 'surname_count',
        'marginal_count_product_proxy',
    ]
    with matches_path.open('w', newline='', encoding='utf-8') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator='\n')
        writer.writeheader()
        for rank, (proxy, first, last, fc, lc) in enumerate(scored, 1):
            writer.writerow({
                'rank': rank,
                'first_name': first,
                'surname': last,
                'first_count': fc,
                'surname_count': lc,
                'marginal_count_product_proxy': proxy,
            })

    print(f'First-name entries: {len(firsts):,}')
    print(f'Surname entries: {len(lasts):,}')
    print(f'Total length-13 concatenations: {total:,}')
    print(f'Homophonic-consistent combinations: {len(homophonic_pairs):,}')
    print(f'Simple-substitution (bijective) combinations: {len(bijective):,}')
    print(f'Set partitions of {len(SYMBOLS)} symbols: {len(partitions):,}')
    print(f'Partitions with at least one one-to-one match: {partitions_with_match:,}')
    print(f'One-to-one matching rows across partitions: {matching_rows:,}')
    print(f'Union of one-to-one partition matches: {len(union):,}')
    print(
        'Union equals homophonic set: '
        + ('yes' if union == homophonic_pairs else 'no')
    )
    if scored:
        print(
            'Top frequency-proxy ranks: '
            + ', '.join(
                f'{rank}. {first} {last}'
                for rank, (_, first, last, _, _) in enumerate(scored[:3], 1)
            )
        )
    print(f'Wrote: {matches_path}')


if __name__ == '__main__':
    main()
