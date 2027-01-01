#!/usr/bin/env python3
"""Validate Z13 2+2+2 symbol-merge hypotheses against Census name CSVs.

Select six of the eight cipher-symbol classes and partition them into three
disjoint pairs. Each pair is merged into a separate equivalence class. The
remaining two classes stay distinct. There are C(8,6)*15 = 420 hypotheses.

Expected Census input files in the current working directory:
  Names2020_FirstNames_Sex(Sheet1).csv
  Names2020_LastNames_RaceHispanic(Sheet1).csv

Default outputs are written under the repository data/ directory.

Usage:
  python scripts/03_z13_222_validation.py
  python scripts/03_z13_222_validation.py --first-names first.csv --last-names last.csv
"""
import argparse, csv, itertools
from collections import Counter, defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / 'data'

CIPHER = ['A','E','N','⊕','⊗','K','⊗','M','⊗','⊥','N','A','M']
SYMBOLS = list(dict.fromkeys(CIPHER))
END = '\\0'

def clean(value):
    return ''.join(c for c in str(value).upper() if 'A' <= c <= 'Z')

def canonical(seq):
    labels, out = {}, []
    for symbol in seq:
        if symbol not in labels:
            labels[symbol] = chr(65 + len(labels))
        out.append(labels[symbol])
    return ''.join(out)

def read_counts(path, column):
    with open(path, encoding='utf-8-sig', newline='') as f:
        rows = list(csv.reader(f))
    i = next(i for i, row in enumerate(rows)
             if column in [x.strip().upper() for x in row])
    header = [x.strip().upper() for x in rows[i]]
    ni, ci = header.index(column), header.index('FREQUENCY (COUNT)')
    counts = Counter()
    for row in rows[i+1:]:
        if len(row) <= max(ni, ci): continue
        name, raw = clean(row[ni]), row[ci].replace(',', '').strip()
        if not name or not raw: continue
        try: count = int(float(raw))
        except ValueError: continue
        if count > 0: counts[name] += count
    return counts

def trie_for(names):
    root = {}
    for name, count in names.items():
        node = root
        for c in name: node = node.setdefault(c, {})
        node[END] = (name, count)
    return root

def prefix_mapping(prefix, target):
    mapping, used = {}, {}
    for cls, char in zip(target, prefix):
        if cls in mapping:
            if mapping[cls] != char: return None
        else:
            if char in used and used[char] != cls: return None
            mapping[cls], used[char] = char, cls
    return mapping

def walk(node, target, pos, mapping, used, found):
    if pos == len(target):
        if END in node: found.append(node[END])
        return
    cls = target[pos]
    if cls in mapping:
        child = node.get(mapping[cls])
        if child is not None: walk(child, target, pos+1, mapping, used, found)
        return
    for char, child in node.items():
        if char == END or char in used: continue
        mapping[cls] = char; used.add(char)
        walk(child, target, pos+1, mapping, used, found)
        used.remove(char); del mapping[cls]

def pair_partitions(items):
    if not items:
        yield ()
        return
    first = items[0]
    for i in range(1, len(items)):
        second = items[i]
        rest = items[1:i] + items[i+1:]
        for tail in pair_partitions(rest):
            yield ((first, second),) + tail

def build_hypotheses():
    for selected in itertools.combinations(SYMBOLS, 6):
        for pairs in pair_partitions(selected):
            replacements = {s: pair[0] for pair in pairs for s in pair}
            transformed = [replacements.get(s, s) for s in CIPHER]
            label = ' ; '.join('='.join(pair) for pair in pairs)
            yield label, canonical(transformed)

def hypothesis_key(label):
    # Pair order and symbol order inside a pair do not change the hypothesis.
    pairs = []
    for part in label.split(' ; '):
        left, right = part.split('=')
        pairs.append(tuple(sorted((left, right))))
    return tuple(sorted(pairs))

def match_file_label(label):
    # Main's match list writes each pair in sorted symbol order and sorts the pairs.
    pairs = []
    for part in label.split(' ; '):
        left, right = part.split('=')
        pairs.append(tuple(sorted((left, right))))
    pairs.sort(key=lambda pair: pair[0])
    return ' ; '.join(f'{left}={right}' for left, right in pairs)

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--first-names', default='Names2020_FirstNames_Sex(Sheet1).csv')
    ap.add_argument('--last-names', default='Names2020_LastNames_RaceHispanic(Sheet1).csv')
    ap.add_argument('--output-prefix', default=str(DATA_DIR / '03_z13_222'))
    args = ap.parse_args()
    firsts = read_counts(args.first_names, 'FIRST NAME')
    lasts = read_counts(args.last_names, 'LAST NAME')
    by_length = defaultdict(dict)
    for name, count in lasts.items():
        if 1 <= len(name) <= 12: by_length[len(name)][name] = count
    tries = {n: trie_for(group) for n, group in by_length.items()}
    matches, summary = [], []
    hypotheses = list(build_hypotheses())
    for label, pattern in hypotheses:
        hits = {}
        for flen in range(1, 13):
            trie = tries.get(13-flen)
            if trie is None: continue
            for first, fc in firsts.items():
                if len(first) != flen: continue
                mapping = prefix_mapping(first, pattern[:flen])
                if mapping is None: continue
                found = []
                walk(trie, pattern, flen, mapping.copy(), set(mapping.values()), found)
                for last, lc in found: hits[(first,last)] = (fc,lc)
        scored = sorted((fc*lc, first, last, fc, lc)
                        for (first,last),(fc,lc) in hits.items())
        scored.reverse()
        summary.append({'hypothesis':label,'pattern':pattern,'match_count':len(scored)})
        for proxy,first,last,fc,lc in scored:
            matches.append({'hypothesis':match_file_label(label),'pattern':pattern,
                'first_name':first,'surname':last,
                'first_count':fc,'surname_count':lc,
                'marginal_count_product_proxy':proxy})
    # Count matches by an order-insensitive hypothesis key so summary labels can
    # keep the repository summary's pair order.
    counts_by_key = Counter(hypothesis_key(row['hypothesis']) for row in matches)
    for row in summary:
        row['match_count'] = counts_by_key[hypothesis_key(row['hypothesis'])]
    matches.sort(key=lambda row: (-row['marginal_count_product_proxy'],
                                  row['first_name'], row['surname']))
    for index, row in enumerate(matches):
        row['index'] = index
    prefix = args.output_prefix
    summary_fields = ['hypothesis','pattern','match_count']
    summary_path = f'{prefix}_hypothesis_summary.csv'
    # Match the repository 03 CSVs: UTF-8 without BOM, LF line endings.
    with open(summary_path,'w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=summary_fields,lineterminator='\n')
        w.writeheader(); w.writerows(summary)
    # The committed summary follows main's convention of no trailing newline.
    summary_bytes = Path(summary_path).read_bytes()
    if summary_bytes.endswith(b'\n'):
        Path(summary_path).write_bytes(summary_bytes[:-1])
    fields=['index','hypothesis','pattern','first_name','surname',
            'first_count','surname_count','marginal_count_product_proxy']
    with open(f'{prefix}_name_matches.csv','w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n'); w.writeheader(); w.writerows(matches)
    # Re-read with the first line as a header so no hypothesis is counted as a column name.
    with open(summary_path,encoding='utf-8',newline='') as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != summary_fields:
            raise SystemExit(f'Unexpected summary header: {reader.fieldnames}')
        written_summary = list(reader)
    if len(written_summary) != 420:
        raise SystemExit(
            f'Summary data rows: {len(written_summary)} (expected 420; the header is not a data row)'
        )
    print(f'Hypotheses: {len(hypotheses)} (expected 420)')
    print(f'Summary data rows: {len(written_summary)} (header not counted)')
    print(f'Matched hypotheses: {sum(int(x["match_count"]) > 0 for x in written_summary)}')
    print(f'Matching rows: {len(matches)}')
    print(f'Unique name pairs: {len({(x["first_name"],x["surname"]) for x in matches})}')
    print(f'Wrote {prefix}_hypothesis_summary.csv and {prefix}_name_matches.csv')

if __name__ == '__main__': main()
