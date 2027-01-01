#!/usr/bin/env python3
"""Monte Carlo comparison of Z13 candidate cribs in Zodiac-like synthetic ciphers.

This is an exploratory, reproducible model, not a decryption or authenticity test.
Requires: Python 3.9+ and TextBlob (for its bundled English spelling-frequency list).

Example:
  python scripts/04_z13_long_cipher_similarity.py --iterations 2000 --seed 1301
"""
from __future__ import annotations
import argparse, csv, math, random, re, statistics, bisect
from collections import Counter, defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / 'data'

Z408 = '''9%P/Z/UB%kOR=pX=B
WV+eGYF69HP@K!qYe
MJY^UIk7qTtNQYD5)
S(/9#BPORAU%fRlqE
k^LMZJdr\\pFHVWe8Y
@+qGD9KI)6qX85zS(
RNt!YElO8qGBTQS#B
Ld/P#B@XqEHMU^RRk
cZKqpI)Wq!85LMr9#
BPDR+j=6\\N(eEUHkF
ZcpOVWI5+tL)l^R6H
I9DR_TYr\\de/@XJQA
P5M8RUt%L)NVEKH=G
rI!Jk598LMlNA)Z(P
zUpkA9#BVW\\+VTtOP
^=SrlfUe67DzG%%IM
Nk)ScE/9%%ZfAP#BV
peXqWq_F#8c+@9A9B
%OT5RUc+_dYq_^SqW
VZeGYKE_TYA9%#Lt_
H!FBX9zXADd\\7L!=q
_ed##6e5PORXQF%Gc
Z@JTtq_8JI+rBPQW6
VEXr9WI6qEHM)=UIk'''
Z408_PT = '''ILIKEKILLINGPEOPL
EBECAUSEITISSOMUC
HFUNITISMOREFUNTH
ANKILLINGWILDGAME
INTHEFORRESTBECAU
SEMANISTHEMOATDAN
GEROUEANAMALOFALL
TOKILLSOMETHINGGI
VESMETHEMOATTHRIL
LINGEXPERENCEITIS
EVENBETTERTHANGET
TINGYOURROCKSOFFW
ITHAGIRLTHEBESTPA
RTOFITIATHAEWHENI
DIEIWILLBEREBORNI
NPARADICESNDALLTH
EIHAVEKILLEDWILLB
ECOMEMYSLAVESIWIL
LNOTGIVEYOUMYNAME
BECAUSEYOUWILLTRY
TOSLOIDOWNORSTOPM
YCOLLECTINGOFSLAV
ESFORMYAFTERLIFEE
BEORIETEMETHHPITI'''
Z340 = '''HER>pl^VPk|1LTG2d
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
>MDHNpkSzZO8A|K;+'''


def clean(s):
    return ''.join(c for c in s if not c.isspace())

Z408, Z408_PT, Z340 = map(clean, (Z408, Z408_PT, Z340))
assert len(Z408) == len(Z408_PT) == 408, (len(Z408), len(Z408_PT))
assert len(Z340) == 340, len(Z340)


def build_homophone_key():
    # Empirical per-letter homophone distribution from the published Z408
    # ciphertext/plaintext alignment. No symbol in the transcription maps
    # to more than one plaintext letter.
    by_letter = defaultdict(Counter)
    symbol_to_plain = defaultdict(set)
    for sym, plain in zip(Z408, Z408_PT):
        by_letter[plain][sym] += 1
        symbol_to_plain[sym].add(plain)
    collisions = {s: p for s, p in symbol_to_plain.items() if len(p) > 1}
    if collisions:
        raise ValueError(f'Unexpected ambiguous Z408 symbol mapping: {collisions}')
    return {letter: (list(counts), list(counts.values()))
            for letter, counts in by_letter.items()}

KEY = build_homophone_key()


def english_word_sampler():
    try:
        from textblob.en import spelling
    except Exception as e:
        raise SystemExit('TextBlob is required: pip install textblob') from e
    words, weights = [], []
    for w, freq in spelling.items():
        w = w.upper()
        if 2 <= len(w) <= 13 and w.isalpha() and freq > 0:
            words.append(w)
            weights.append(float(freq) ** 0.72)
    return words, weights

WORDS, WORD_WEIGHTS = english_word_sampler()
_CUM_WEIGHTS = []
_total = 0.0
for _w in WORD_WEIGHTS:
    _total += _w
    _CUM_WEIGHTS.append(_total)


def make_english_letters(rng, n):
    # Sample complete words according to TextBlob's bundled frequency list,
    # then remove spaces, approximating ordinary English letter sequences.
    out = []
    while len(out) < n:
        out.append(WORDS[bisect.bisect_left(_CUM_WEIGHTS, rng.random()*_total)])
    return ''.join(out)[:n]


def plaintext_with_crib(rng, n, crib=None):
    if crib is None:
        return make_english_letters(rng, n)
    crib = clean(crib).upper()
    if len(crib) > n:
        raise ValueError('Crib longer than message')
    letters = make_english_letters(rng, n)
    start = rng.randrange(0, n - len(crib) + 1)
    return letters[:start] + crib + letters[start + len(crib):]


MISSING_SYMBOLS = {'J':'¤', 'Q':'§', 'Z':'¶'}

def encipher_z408_style(plain, rng):
    out = []
    for ch in plain:
        if ch not in KEY:
            # Three letters absent from the known Z408 plaintext receive
            # distinct one-symbol placeholders so ciphertext length stays exact.
            out.append(MISSING_SYMBOLS.get(ch, '¤'))
            continue
        symbols, counts = KEY[ch]
        out.append(rng.choices(symbols, weights=counts, k=1)[0])
    return ''.join(out)


def period_transpose(text, period=19):
    # Read columns of a row-major grid, a transparent period-k proxy.
    # This is NOT the complete Z340 transposition (which is segmented and
    # includes additional operations).
    return ''.join(text[i::period] for i in range(period))


def entropy(seq, n):
    grams = [seq[i:i+n] for i in range(len(seq)-n+1)]
    c = Counter(grams); total = len(grams)
    return -sum((v/total)*math.log2(v/total) for v in c.values()) if total else 0.0


def repeat_ngrams(seq, n=2, period=1):
    # Count repeated ordered symbol pairs separated by `period` positions.
    grams = [(seq[i], seq[i+period]) for i in range(len(seq)-period)]
    c = Counter(grams)
    return sum(v-1 for v in c.values() if v > 1)


def features(seq):
    n = len(seq)
    c = Counter(seq)
    ic = sum(v*(v-1) for v in c.values())/(n*(n-1)) if n > 1 else 0
    f = {
        'length': n,
        'alphabet_size': len(c),
        'H1': entropy(seq,1), 'H2': entropy(seq,2),
        'H3': entropy(seq,3), 'H4': entropy(seq,4),
        'IC': ic,
    }
    for p in (1,2,3,5,10,19):
        f[f'repeat_bigram_p{p}'] = repeat_ngrams(seq,2,p)
    return f

FEATURES = ['H1','H2','H3','H4','IC','repeat_bigram_p1','repeat_bigram_p2',
            'repeat_bigram_p3','repeat_bigram_p5','repeat_bigram_p10','repeat_bigram_p19']


def mean_sd(xs):
    return statistics.mean(xs), (statistics.stdev(xs) if len(xs)>1 else 0.0)


def empirical_p(observed, samples):
    # Two-sided tail probability around the Monte Carlo median.
    med = statistics.median(samples)
    tail = sum(abs(x-med) >= abs(observed-med) for x in samples)
    return (tail+1)/(len(samples)+1)


def run(args):
    rng = random.Random(args.seed)
    candidates = {'H1_GENEVEVE_VINGE':'GENEVEVEVINGE',
                  'H2_GENEVIVE_VINGE':'GENEVIVEVINGE'}
    lengths = [340,408] if args.both_lengths else [340]
    real = {'Z408': features(Z408), 'Z340': features(Z340)}
    rows, summary = [], []
    for length in lengths:
        # Four model conditions: no crib, each proposed crib, and random
        # English-word crib of the same 13-character length.
        conditions = {'BASELINE_NO_CRIB': None, 'RANDOM_13_LETTER_PLACEBO': 'RANDOM', **candidates}
        for condition, crib in conditions.items():
            samples = {f: [] for f in FEATURES}
            dist_z408, dist_z340 = [], []
            for _ in range(args.iterations):
                active_crib = make_english_letters(rng, 13) if crib == 'RANDOM' else crib
                pt = plaintext_with_crib(rng, length, active_crib)
                ct = encipher_z408_style(pt, rng)
                if args.transposed:
                    ct = period_transpose(ct, 19)
                ft = features(ct)
                for f in FEATURES: samples[f].append(ft[f])
                # Euclidean distance after feature-wise standardization using
                # the pooled simulated distribution, avoiding unit dominance.
            # Report empirical distributions and compare authentic references.
            for f in FEATURES:
                mu, sd = mean_sd(samples[f])
                rows.append({'length':length,'condition':condition,'feature':f,
                             'sim_mean':mu,'sim_sd':sd,
                             'Z408_observed':real['Z408'][f],
                             'Z408_empirical_p':empirical_p(real['Z408'][f],samples[f]),
                             'Z340_observed':real['Z340'][f],
                             'Z340_empirical_p':empirical_p(real['Z340'][f],samples[f])})
            # Candidate vs baseline effect sizes are computed below.
            summary.append((length, condition, samples))

    # Write detailed feature distributions.
    with open(args.csv, 'w', newline='', encoding='utf-8') as fp:
        w=csv.DictWriter(fp, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)

    # concise console summary
    print(f'Z408 symbols={len(Z408)} alphabet={len(set(Z408))}; Z340 symbols={len(Z340)} alphabet={len(set(Z340))}')
    print('Model: empirical Z408 homophone pools, sampled using observed per-letter homophone frequencies.')
    print('Corpus: TextBlob English word-frequency list; words concatenated without spaces.')
    print(f'Iterations/condition={args.iterations}; seed={args.seed}; transposed19={args.transposed}')
    for name, fdict in real.items():
        print('\n'+name)
        for f in FEATURES: print(f'  {f:20s} {fdict[f]:.5f}')
    for length in lengths:
        by = {name:s for ln,name,s in summary if ln==length}
        print(f'\nLENGTH {length}: simulated mean ± SD (crib is inserted once at random position)')
        for name in ['BASELINE_NO_CRIB','RANDOM_13_LETTER_PLACEBO',*candidates.keys()]:
            s=by[name]
            h2=mean_sd(s['H2']); p19=mean_sd(s['repeat_bigram_p19']); ic=mean_sd(s['IC'])
            print(f'  {name:22s} H2={h2[0]:.3f}±{h2[1]:.3f}  IC={ic[0]:.5f}±{ic[1]:.5f}  repeat-p19={p19[0]:.2f}±{p19[1]:.2f}')
        base=by['RANDOM_13_LETTER_PLACEBO']
        for name in candidates:
            print(f'\n  Effect {name} vs random 13-letter placebo:')
            for f in ['H1','H2','H3','H4','IC','repeat_bigram_p1','repeat_bigram_p19']:
                a,b=mean_sd(by[name][f]),mean_sd(base[f])
                pooled=math.sqrt((a[1]**2+b[1]**2)/2)
                d=(a[0]-b[0])/pooled if pooled else 0
                p=empirical_p(a[0],base[f])
                print(f'    {f:20s} delta={a[0]-b[0]:+.5f}  Cohen_d≈{d:+.3f}  baseline-tail-p≈{p:.4f}')
    print(f'\nCSV: {Path(args.csv).resolve()}')


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--iterations',type=int,default=2000)
    ap.add_argument('--seed',type=int,default=1301)
    ap.add_argument('--csv',default=str(DATA_DIR / 'z13_long_cipher_similarity.csv'))
    ap.add_argument('--both-lengths',action='store_true',help='test both 340 and 408 characters')
    ap.add_argument('--transposed',action='store_true',help='apply simple period-19 columnar proxy; not full Z340')
    args=ap.parse_args()
    run(args)
if __name__ == '__main__': main()
