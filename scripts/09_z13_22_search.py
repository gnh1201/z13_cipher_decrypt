#!/usr/bin/env python3
"""Reproduce the Z13 two-disjoint-pair (2+2) Census pattern search.

The script selects four of the eight distinct Z13 symbol classes and partitions
those four into two disjoint pairs. Each pair is merged internally, while the
two merged pairs remain distinct from each other. All unselected symbols remain
separate classes.

For every hypothesis, first-name + surname strings of length 13 are matched
against the resulting canonical equality pattern.

Expected input files (CSV exports of Census XLSX Sheet1):
  Names2020_FirstNames_Sex(Sheet1).csv
  Names2020_LastNames_RaceHispanic(Sheet1).csv

Usage:
  python scripts/09_z13_22_search.py
  python scripts/09_z13_22_search.py --first-names first.csv --last-names last.csv
  python scripts/09_z13_22_search.py --output-prefix data/09_z13_22
"""
import argparse
import csv
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"

CIPHER = ["A", "E", "N", "⊕", "⊗", "K", "⊗", "M", "⊗", "⊥", "N", "A", "M"]
SYMBOLS = list(dict.fromkeys(CIPHER))
END = '\0'


def clean(value):
    return "".join(ch for ch in str(value).upper() if "A" <= ch <= "Z")


def canonical(sequence):
    classes = {}
    result = []
    for symbol in sequence:
        if symbol not in classes:
            classes[symbol] = chr(65 + len(classes))
        result.append(classes[symbol])
    return "".join(result)


def read_counts(path, name_column):
    with open(path, encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.reader(stream))
    header_index = next(
        i for i, row in enumerate(rows)
        if name_column in [cell.strip().upper() for cell in row]
    )
    header = [cell.strip().upper() for cell in rows[header_index]]
    name_index = header.index(name_column)
    count_index = header.index("FREQUENCY (COUNT)")
    counts = Counter()
    for row in rows[header_index + 1:]:
        if len(row) <= max(name_index, count_index):
            continue
        name = clean(row[name_index])
        raw = row[count_index].replace(",", "").strip()
        if not name or not raw:
            continue
        try:
            count = int(float(raw))
        except ValueError:
            continue
        if count > 0:
            counts[name] += count
    return counts


def names_by_length(counts):
    grouped = defaultdict(list)
    for name, count in counts.items():
        if 1 <= len(name) <= 12:
            grouped[len(name)].append((name, count))
    return grouped


def make_trie(names):
    root = {}
    for name, count in names.items():
        node = root
        for character in name:
            node = node.setdefault(character, {})
        node[END] = (name, count)
    return root


def prefix_mapping(prefix, target):
    mapping = {}
    used = {}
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


def make_hypotheses():
    """Yield the 210 pair-pair hypotheses in deterministic order."""
    for selected in combinations(SYMBOLS, 4):
        a, b, c, d = selected
        pairings = (
            ((a, b), (c, d)),
            ((a, c), (b, d)),
            ((a, d), (b, c)),
        )
        for pair_1, pair_2 in pairings:
            yield pair_1, pair_2

def hypothesis_pattern(pair_1, pair_2):
    replacement = {}
    for pair in (pair_1, pair_2):
        representative = pair[0]
        for symbol in pair:
            replacement[symbol] = representative
    normalized = [replacement.get(symbol, symbol) for symbol in CIPHER]
    return canonical(normalized)


def hypothesis_label(pair_1, pair_2):
    return f"{pair_1[0]}={pair_1[1]} ; {pair_2[0]}={pair_2[1]}"


def find_matches(pattern, firsts_by_length, tries):
    found = []
    for first_length in range(1, 13):
        trie = tries.get(13 - first_length)
        if trie is None:
            continue
        for first_name, first_count in firsts_by_length.get(first_length, []):
            mapping = prefix_mapping(first_name, pattern[:first_length])
            if mapping is None:
                continue
            hits = []
            walk(
                trie, pattern, first_length, mapping.copy(),
                set(mapping.values()), hits,
            )
            for surname, surname_count in hits:
                found.append((first_name, surname, first_count, surname_count))
    found.sort(
        key=lambda row: (
            -(row[2] * row[3]), row[0], row[1]
        )
    )
    return found


def write_csv(path, fields, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--first-names",
        default="Names2020_FirstNames_Sex(Sheet1).csv",
    )
    parser.add_argument(
        "--last-names",
        default="Names2020_LastNames_RaceHispanic(Sheet1).csv",
    )
    parser.add_argument(
        "--output-prefix",
        default=str(DATA_DIR / "09_z13_22"),
    )
    args = parser.parse_args()

    firsts = read_counts(args.first_names, "FIRST NAME")
    lasts = read_counts(args.last_names, "LAST NAME")
    firsts_by_length = names_by_length(firsts)
    lasts_by_length = names_by_length(lasts)
    tries = {
        length: make_trie(dict(items))
        for length, items in lasts_by_length.items()
    }

    match_rows = []
    summary_rows = []
    hypothesis_count = 0

    for hypothesis_index, (pair_1, pair_2) in enumerate(make_hypotheses()):
        hypothesis_count += 1
        pattern = hypothesis_pattern(pair_1, pair_2)
        hits = find_matches(pattern, firsts_by_length, tries)
        label = hypothesis_label(pair_1, pair_2)

        summary_rows.append({
            "index": hypothesis_index,
            "hypothesis": label,
            "pair_1": f"{pair_1[0]}={pair_1[1]}",
            "pair_2": f"{pair_2[0]}={pair_2[1]}",
            "pattern": pattern,
            "match_count": len(hits),
        })

        for rank, (first, surname, first_count, surname_count) in enumerate(hits, 1):
            match_rows.append({
                "index": len(match_rows),
                "hypothesis": label,
                "pair_1": f"{pair_1[0]}={pair_1[1]}",
                "pair_2": f"{pair_2[0]}={pair_2[1]}",
                "pattern": pattern,
                "rank_within_hypothesis": rank,
                "first_name": first,
                "surname": surname,
                "first_count": first_count,
                "surname_count": surname_count,
                "marginal_count_product_proxy": first_count * surname_count,
            })

    # Preserve the established ordering used by data/09_z13_22_name_matches.csv.
    hypothesis_order = {
        "A=K ; E=⊗": 0,
        "A=K ; N=⊗": 1,
        "A=K ; ⊕=⊥": 2,
        "A=M ; E=N": 3,
        "A=M ; E=⊗": 4,
        "A=M ; K=⊥": 5,
        "A=M ; N=⊗": 6,
        "A=N ; E=⊥": 7,
        "A=N ; E=M": 8,
        "A=N ; E=⊕": 9,
        "A=N ; E=⊗": 10,
        "A=N ; M=⊥": 11,
        "A=N ; ⊕=⊥": 12,
        "A=⊕ ; E=⊥": 13,
        "A=⊕ ; E=K": 14,
        "A=⊕ ; E=N": 15,
        "A=⊕ ; E=⊗": 16,
        "A=⊕ ; K=⊥": 17,
        "A=⊕ ; N=⊥": 18,
        "A=⊕ ; ⊗=⊥": 19,
        "A=⊗ ; E=⊥": 20,
        "A=⊗ ; E=M": 21,
        "A=⊗ ; E=N": 22,
        "A=⊗ ; E=⊕": 23,
        "A=⊗ ; K=⊥": 24,
        "A=⊗ ; M=⊥": 25,
        "A=⊗ ; N=⊥": 26,
        "A=⊗ ; N=M": 27,
        "A=⊗ ; N=⊕": 28,
        "A=⊗ ; ⊕=⊥": 29,
        "A=⊗ ; ⊕=K": 30,
        "A=⊗ ; ⊕=M": 31,
        "E=⊥ ; N=M": 32,
        "E=⊥ ; N=⊗": 33,
        "E=⊥ ; ⊕=K": 34,
        "E=K ; M=⊥": 35,
        "E=K ; ⊕=⊥": 36,
        "E=M ; K=⊥": 37,
        "E=M ; N=⊗": 38,
        "E=M ; ⊕=⊥": 39,
        "E=M ; ⊕=⊗": 40,
        "E=N ; K=M": 41,
        "E=N ; M=⊥": 42,
        "E=N ; ⊕=⊥": 43,
        "E=N ; ⊗=⊥": 44,
        "E=⊗ ; K=⊥": 45,
        "E=⊗ ; N=⊕": 46,
        "E=⊗ ; ⊕=⊥": 47,
        "E=⊗ ; ⊕=K": 48,
        "E=⊗ ; ⊕=M": 49,
        "N=⊥ ; ⊕=⊗": 50,
        "N=K ; ⊕=⊗": 51,
        "N=M ; ⊕=⊗": 52,
        "N=⊕ ; K=M": 53,
        "N=⊕ ; M=⊥": 54,
        "N=⊗ ; K=⊥": 55,
        "N=⊗ ; ⊕=⊥": 56,
        "N=⊗ ; ⊕=M": 57,
        "⊕=⊥ ; K=M": 58,
        "⊕=⊗ ; K=⊥": 59,
        "⊕=⊗ ; K=M": 60,
    }
    match_rows.sort(
        key=lambda row: (
            hypothesis_order.get(row["hypothesis"], len(hypothesis_order)),
            row["rank_within_hypothesis"],
        )
    )
    for row_index, row in enumerate(match_rows):
        row["index"] = row_index

    prefix = Path(args.output_prefix)
    matches_path = Path(f"{prefix}_name_matches.csv")
    summary_path = Path(f"{prefix}_hypothesis_summary.csv")

    write_csv(
        matches_path,
        [
            "index", "hypothesis", "pair_1", "pair_2", "pattern",
            "rank_within_hypothesis", "first_name", "surname",
            "first_count", "surname_count", "marginal_count_product_proxy",
        ],
        match_rows,
    )
    write_csv(
        summary_path,
        ["index", "hypothesis", "pair_1", "pair_2", "pattern", "match_count"],
        summary_rows,
    )

    matched_hypotheses = sum(row["match_count"] > 0 for row in summary_rows)
    print(f"Distinct cipher-symbol classes: {len(SYMBOLS)}")
    print(f"2+2 hypotheses tested: {hypothesis_count}")
    print(f"Hypotheses with at least one match: {matched_hypotheses}")
    print(f"Matching rows: {len(match_rows)}")
    print(f"Wrote: {matches_path}")
    print(f"Wrote: {summary_path}")


if __name__ == "__main__":
    main()
