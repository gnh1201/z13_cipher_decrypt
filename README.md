# Z13 Cipher Pattern Research

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25896816.svg)](https://doi.org/10.5281/zenodo.25896816)

> **Status: exploratory / unsolved.** This repository records a pattern-matching experiment on the Zodiac Killer's 13-symbol cipher (Z13). It does not claim to decrypt the cipher, identify a person, or establish anyone's involvement in the case.

> **Related Z32 research:** The same structural analysis approach has also been applied to the 32-symbol Zodiac cipher (Z32), including Binary-Flip analysis, repeated 12-bit patterns, and cross-block symbol relationships. See the [Z32 Structural Analysis](Z32.md) page and [GitHub Issue #4](https://github.com/gnh1201/z13_cipher_decrypt/issues/4) for the discussion.

## Research question

This experiment asks whether a 13-character string formed from a first name and surname can share Z13's repeated-symbol pattern when selected groups of visually distinct cipher symbols are treated as equivalent.

This is a constrained pattern-search experiment. It does not recover plaintext letters, establish a substitution key, or prove that Z13 encodes a person's name.

## 1. Working transcription

The working transcription used here is:

```text
A E N z 0 K 0 M 0 [ N A M
```

There are 13 positions and 8 distinct symbol classes.

- `0` is a text placeholder for the repeated circle containing an X-shaped mark. It is not the numeral zero.
- `z` and `[` are convenient placeholders for distinctive glyphs. They are not claims that the source glyphs are the literal Latin letter or punctuation mark.

Repeated positions (zero-based):

| Placeholder | Positions |
|---|---|
| A | 0, 11 |
| N | 2, 10 |
| M | 7, 12 |
| 0 (circled X-like glyph) | 4, 6, 8 |
| E, z, K, [ | each occurs once |

Renaming symbol classes in order of first appearance gives the baseline canonical equality pattern:

```text
ABCDEFEGEHCAG
```

A canonical pattern records only which positions are equal. It does not assign plaintext letters.

## 2. Normalization hypotheses

For each experiment, choose a group of (k) distinct cipher-symbol classes and treat all symbols in that group as one shared plaintext-letter class. Every unselected class remains distinct.

For example, under the two-symbol hypothesis `A=E`, the working transcription becomes:

```text
A A N z 0 K 0 M 0 [ N A M
```

Its canonical equality pattern is:

```text
AABCDEDFDGBAF
```

This equality is an experimental assumption, not evidence that the two glyphs encrypt the same letter.

There are eight distinct symbol classes. The number of independent groups tested at each size is:

| Merged symbol classes | Hypotheses |
|---:|---:|
| 2 | 28 |
| 3 | 56 |
| 4 | 70 |
| 5 | 56 |

Each group size is tested independently. A three-symbol merge is not cumulative with a two-symbol merge.

## 3. Name-data matching

The search used supplied CSV exports of the US Census Bureau's 2020 first-name and surname datasets:

- `Names2020_FirstNames_Sex(Sheet1).csv`
- `Names2020_LastNames_RaceHispanic(Sheet1).csv`

The source XLSX files can be obtained from the Census Bureau:

- [2020 Census first names](https://www2.census.gov/topics/genealogy/2020surnames/Names2020_FirstNames_Sex.xlsx)
- [2020 Census last names](https://www2.census.gov/topics/genealogy/2020surnames/Names2020_LastNames_RaceHispanic.xlsx)
- [Census Bureau 2020 names page](https://www.census.gov/topics/population/genealogy/data/2020_surnames.html)

### Matching procedure

1. Generate the normalized 13-position equality pattern for each merge hypothesis.
2. Combine first names and surnames, without a space, to form 13-character strings.
3. Convert each candidate string to the same canonical equality pattern.
4. Retain exact pattern matches.
5. Record the hypothesis and the separate Census frequency counts.

The matching rule is exact across all 13 positions. The experiment does not use phonetic matching, spelling correction, initials, aliases, transposition, or approximate edit distance.

### Frequency-score limitation

Some result rows are ranked using:

`first-name frequency × surname frequency`

This is only a rough sorting proxy based on two separate marginal counts. The Census datasets do not provide the frequency of a particular first-name/surname combination. The product is not a count of people with that full name, nor a probability that the combination existed or is the cipher solution.

## 4. Results

The following aggregate counts are from the reported runs using the supplied Census CSV files and the exact-pattern rule:

| Merged symbol classes | Hypotheses tested | Hypotheses with at least one match | Matching rows |
|---:|---:|---:|---:|
| 2 | 28 | 23 | 207 |
| 3 | 56 | 11 | 29 |
| 4 | 70 | 2 | 2 |
| 5 | 56 | 0 | 0 |

The table above covers the single-group merge experiments. The multi-group experiments are summarized separately below. These are matching rows across hypotheses, not necessarily unique people or unique full-name strings. One string may match more than one hypothesis.

### Additional experiment: two separate merge groups (3+2)

A second experiment tested two disjoint merge groups at the same time: one group of three distinct cipher-symbol classes and one group of two other distinct classes. The two groups are treated as separate plaintext-letter classes; all remaining symbol classes stay distinct.

There are 560 such hypotheses. Using the same exact 13-position equality-pattern matching procedure and the same supplied Census datasets, 24 hypotheses produced at least one match, yielding 74 matching rows.

| Experiment | Hypotheses tested | Hypotheses with at least one match | Matching rows |
|---|---:|---:|---:|
| 3+2 | 560 | 24 | 74 |


### Additional experiment: two disjoint pairs (2+2)

A separate experiment tested two disjoint pairs of cipher-symbol classes simultaneously. Each pair is treated as its own merged symbol class; the two pairs are not merged with each other, and all unselected symbol classes remain distinct. The search enumerated 210 hypotheses. Of these, 61 produced at least one exact 13-position pattern match, yielding 257 matching rows.

| Experiment | Hypotheses tested | Hypotheses with at least one match | Matching rows |
|---|---:|---:|---:|
| 2+2 | 210 | 61 | 257 |

The matching rows and hypothesis summary are available in [`data/09_z13_22_name_matches.csv`](data/09_z13_22_name_matches.csv) and [`data/09_z13_22_hypothesis_summary.csv`](data/09_z13_22_hypothesis_summary.csv).

The 2+2 matching files can be regenerated from the repository root, with the two Census CSV input files in the current working directory:

```bash
python scripts/09_z13_22_search.py
```

The script accepts optional `--first-names`, `--last-names`, and `--output-prefix` arguments. It writes the matching rows and hypothesis summary. Its output preserves the established hypothesis-group ordering in `data/09_z13_22_name_matches.csv`, with candidates ranked within each hypothesis by the marginal-count product proxy.

### Candidate Comparison Across the Four-Symbol and 3+2 Experiments

The four-symbol-merge and 3+2 experiments produced two candidates with the same surname and very similar first names:

| Experiment | Candidate | First name | First-name length | Surname | Surname length |
|---|---|---|---:|---|---:|
| Four-symbol merge | `GENEVEVE VINGE` | GENEVEVE | 8 | VINGE | 5 |
| 3+2 grouping | `GENEVIVE VINGE` | GENEVIVE | 8 | VINGE | 5 |

The first names differ at **zero-based position 5**:

| Position | 0 | 1 | 2 | 3 | 4 | **5** | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| Four-symbol merge | G | E | N | E | V | **E** | V | E |
| 3+2 grouping | G | E | N | E | V | **I** | V | E |

The two results therefore share the exact surname and seven of the eight first-name characters in the same positions. Their similarity motivated further examination of spelling patterns and comparison with previously published Z13 candidate research.

These are outputs of different normalization hypotheses applied to the same short ciphertext and Census datasets. They are not independent confirmations, and the matching procedure does not establish that either string is the original plaintext or belongs to a particular individual. The segment-based encoding hypothesis described above has not been incorporated into this candidate-generation procedure.

### Homophonic substitution count

The merge experiments above require a one-to-one map from cipher-symbol classes to letters. A separate count treats Z13 as a homophonic substitution: the same cipher symbol must map to the same letter, and different symbols may map to the same letter.

Using the same 2020 Census name files and the same first-name + surname concatenations of total length 13 as the 01/02/03/05 scripts, there are 1,437,697,383 such concatenations. Of those, 674 fit the Z13 repeated-symbol pattern under homophonic substitution, and 55 fit under simple (bijective) substitution. The same 674 combinations are recovered as the union of one-to-one matches over all 4,140 set partitions of the 8 distinct cipher symbols.

The 674 combinations are listed in `data/06_z13_homophonic_name_matches.csv`, ranked by the same frequency proxy used elsewhere (`first-name frequency × surname frequency`). The top three ranks are `ADRIANA HARRAH`, `CHASTITY TRACY`, and `EDDIE RESENDES`. `GENEVIVE VINGE` is rank 254, `EILEENE NEWLEN` is rank 394, and `GENEVEVE VINGE` is rank 591. This proxy is a sorting aid only; it is not a count of people with that full name.

Run the count from a directory containing the two Census CSV input files:

```bash
python scripts/06_z13_homophonic_search.py
```

The script accepts optional `--first-names`, `--last-names`, and `--output-prefix` arguments. It prints the concatenation total, the homophonic and bijective counts, and the partition-union check, and it writes the 674-row CSV.


## 5. Structural Analysis Approach

This research began with an observation about the repeated symbols in the working Z13 transcription:

```text
A E N z 0 K 0 M 0 [ N A M
```

Rather than immediately interpreting these symbols as conventional ciphertext characters, I explored whether their occurrence patterns could represent transitions in an underlying state system.

### 5.1. Initial Observation: Repeated Symbols as State Boundaries

The symbols `A` and `N`, which appear near the beginning of the ciphertext, also reappear toward its end.

I considered whether these repetitions could represent the declaration and subsequent release of states, similar to opening and closing operations in a stateful system.

This suggested that the ciphertext might contain structural information beyond the symbols themselves.

### 5.2. Binary Flip: Modeling Symbol Occurrences as State Transitions

To explore this idea, I introduced a simple binary state machine.

Each distinct symbol was assigned an independent binary state, initially set to `0`. Whenever a symbol appeared, its corresponding state was toggled:

- `0` becomes `1`.
- `1` becomes `0`.
- All other symbol states remain unchanged.

The states are displayed in the order in which their corresponding symbols first appear: `A, E, N, z, 0, K, M, [`.

**Binary flip output:**

| Position | Input | A | E | N | z | 0 | K | M | [ | State vector |
|---:|:---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 0 | A | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | `10000000` |
| 1 | E | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | `11000000` |
| 2 | N | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | `11100000` |
| 3 | z | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | `11110000` |
| 4 | 0 | 1 | 1 | 1 | 1 | 1 | 0 | 0 | 0 | `11111000` |
| 5 | K | 1 | 1 | 1 | 1 | 1 | 1 | 0 | 0 | `11111100` |
| 6 | 0 | 1 | 1 | 1 | 1 | 0 | 1 | 0 | 0 | `11110100` |
| 7 | M | 1 | 1 | 1 | 1 | 0 | 1 | 1 | 0 | `11110110` |
| 8 | 0 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 0 | `11111110` |
| 9 | [ | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | `11111111` |
| 10 | N | 1 | 1 | 0 | 1 | 1 | 1 | 1 | 1 | `11011111` |
| 11 | A | 0 | 1 | 0 | 1 | 1 | 1 | 1 | 1 | `01011111` |
| 12 | M | 0 | 1 | 0 | 1 | 1 | 1 | 0 | 1 | `01011101` |

For practical analysis, the binary-flip output can also be represented as a sequence aligned directly with the original input symbols:

```text
Input:  A E N z 0 K 0 M 0 [ N A M
Output: 1 1 1 1 1 1 0 1 1 1 0 0 0
```

Each output value represents the state of the corresponding symbol immediately after its occurrence-triggered transition. This compact representation makes it easier to compare the binary output pattern directly with the original ciphertext sequence.

The resulting state sequence shows how each symbol changes its corresponding binary state as the ciphertext progresses.

The binary flip is used here solely as the simplest possible state-machine model for observing how symbol states change as each symbol occurs. It is applied independently of any assumption about the cipher's encryption method. The binary values are just a convenient way to represent toggling states; they do not imply that the original cipher uses binary encoding, binary arithmetic, or a binary state machine.

### 5.3. Transition Counts: Measuring Symbol Activity

I also counted the number of state transitions associated with each symbol.

Since each occurrence triggers one binary flip, the transition count is equal to the total number of occurrences of that symbol.

**Transition counts:**

| Symbol | Occurrences | State transitions | Final state |
|---|---:|---:|---:|
| A | 2 | 2 | 0 |
| E | 1 | 1 | 1 |
| N | 2 | 2 | 0 |
| z | 1 | 1 | 1 |
| 0 | 3 | 3 | 1 |
| K | 1 | 1 | 1 |
| M | 2 | 2 | 0 |
| [ | 1 | 1 | 1 |
| **Total** | **13** | **13** | — |

The transition counts distinguish symbols that occur repeatedly from those that appear only once.

The final binary state also provides a simple parity representation:

- Symbols with an even number of occurrences return to state `0`.
- Symbols with an odd number of occurrences remain in state `1`.

This provides another way to examine the structure of the ciphertext without assigning plaintext characters.

### 5.4. Information Complexity and Hidden Repetition

The binary-state analysis suggested that the visible repetition of ciphertext symbols might not necessarily correspond directly to repetition in the original plaintext.

I therefore considered whether the encryption process might use different ciphertext symbols to represent repeated plaintext characters, potentially concealing repetition through symbol variation.

This leads to a broader question: could different segments of the ciphertext have different levels of encoding complexity?

Consider the following segmentation:

```text
A E N ⊕ | ⊗ K ⊗ M ⊗ | ⊥ N A M
```

The three regions can be examined under different assumptions:

| Region | Observed structure | Working interpretation |
|---|---|---|
| `A E N ⊕` | Four distinct symbols | Potentially conceals repetition or an underlying structure through varied symbol selection |
| `⊗ K ⊗ M ⊗` | Repeated `⊗` symbols | May have been left unchanged because its underlying structure already exhibited sufficiently low randomness |
| `⊥ N A M` | Four distinct symbols | Potentially conceals repetition or an underlying structure through varied symbol selection |

#### Two interpretations of the central region

The central region, `⊗ K ⊗ M ⊗`, presents a structural distinction from the two outer regions.

Two possible explanations are considered:

1. **Concealed Randomness:** Its apparent simplicity may have been deliberately constructed to disguise an underlying random or more complex structure.
2. **Preserved Simplicity:** The region may already have exhibited sufficiently low randomness, making additional symbol variation or structural obfuscation unnecessary.

Although the first explanation cannot be ruled out, the current analysis gives greater weight to the second.

This interpretation is partly motivated by the apparent effort to reduce or alter structural complexity in the surrounding regions. If the encoding process involved deliberate complexity adjustments, the central region may have required no further modification because its existing structure was already sufficiently regular.

Therefore, the repeated `⊗` symbols should not automatically be interpreted as evidence of randomized symbol selection. They may instead represent a region whose underlying structure was already sufficiently predictable or regular, and was consequently left unchanged.

This remains a comparative hypothesis. The visible repetition alone cannot establish the actual randomness of the underlying plaintext or encoding process.

#### The potential key role of K and M

The candidate-generation experiments also suggest that the symbols `K` and `M`, located within this comparatively regular central segment, may have played an important role in producing the candidate readings `GENEVEVE VINGE` and `GENEVIVE VINGE`.

Their treatment differs between the four-symbol-merge and 3+2 normalization hypotheses, and this difference is reflected in the candidate strings. In particular, the resulting first-name variation at zero-based position 5 indicates that the handling of the symbol `K` is relevant to the distinction between the two outputs. The symbol `M` is also part of the merge assumptions that produce these candidate patterns.

One possible explanation is that the central segment retained symbols that function as clues or key elements needed to interpret the original message. If so, its comparatively low apparent complexity may not be accidental: the segment may have been left relatively unchanged because these potentially informative features needed to remain recognizable.

Subsequent follow-up research also brought the candidate `EILEENE NEWLEN` into focus. Although this candidate had already appeared in the initial pattern-matching results, its later examination provided an additional context in which the potential key role of `K` and `M` could be considered. The observations therefore suggest that these two symbols may be relevant not only to the `GENEVEVE VINGE` and `GENEVIVE VINGE` grouping results, but also to the interpretation of the `EILEENE NEWLEN` candidate. This is a recurring structural observation across the initial and follow-up research, rather than independent proof of a particular key mechanism.

This remains an interpretation of the observed candidate-generation behavior, not proof that `K` and `M` are actual decryption keys or that any of the candidate strings is the plaintext. Further testing is needed to determine whether their apparent importance persists under alternative normalization rules and encoding models.

#### Comparing the outer regions

The two outer regions should not be treated as related merely because their symbols occupy corresponding positions. The comparison is instead based on recurring symbols across the regions, particularly patterns involving symbols such as `A` and `E`.

These recurring-symbol relationships suggest that the structures of the two regions may be interdependent. I therefore expected that reducing the structural complexity of one region would also help simplify the other. Under this hypothesis, the regions provide mutual constraints rather than forming two independent substitution problems.

While examining the cipher in an effort to further investigate and strengthen existing research, I independently noticed a structural pattern that has a conceptual connection to Matthew Brian Dominik's [*A Falsification-Driven Structural Reconstruction of the Zodiac Z13 Cipher* (2026)](https://zenodo.org/records/22818582). Dominik's work uses repeated-symbol equality relationships to propagate constraints from predefined plaintext anchors. The observation described here emerged separately, without relying on that method: it focuses on whether recurring-symbol patterns between the two outer regions can constrain and simplify each other.

This is a hypothesis about structural interdependence, not proof that recurring ciphertext symbols necessarily represent the same plaintext character or that a specific encoding mechanism is involved. Further testing is needed to determine whether simplifying one region consistently reduces the complexity of the other.

#### Comparing Possible Encoding Mechanisms

The observed differences between the three segments raise the possibility that the encoding process did not apply the same level of structural complexity throughout the ciphertext.

Several explanations remain possible:

1. **Selective symbol variation:** Different symbols may have been used to conceal repeated plaintext characters in certain regions.
2. **Preserved regularity:** Regions that already exhibited sufficiently low randomness may have been left unchanged.
3. **Context-dependent encoding:** Symbol representation may have depended on the surrounding structure or an internal encoding state.

These possibilities are not mutually exclusive.

Further analysis should determine whether the observed symbol distribution can be explained by a combination of these mechanisms, rather than assuming a single uniform substitution rule.

#### Complexity-based interpretation

The analysis therefore focuses on:

1. The frequency and positions of repeated symbols.
2. The distribution of distinct symbols within each region.
3. Possible positional relationships between the two outer blocks.
4. Whether alternative symbol assignments reveal a shared hidden pattern.
5. Whether forward and reverse transition analysis produces comparable structures.
6. Whether a simpler encoding model can explain the central region without introducing unnecessary complexity.
7. Whether different encoding mechanisms better explain the structural differences between the regions.

The previously solved Z408 cipher provided inspiration for examining repeated-symbol relationships. The broader concept also has parallels with modern malware obfuscation, where representations are deliberately altered to conceal recognizable patterns.

**Working interpretation:** The ciphertext may contain regions with different levels of encoding complexity. The outer regions may use varied symbol selection to conceal underlying repetition, while the central region may have been left unchanged because its existing structure already exhibited sufficiently low randomness.

An alternative explanation, in which apparent regularity was deliberately introduced to conceal an otherwise random or complex structure, remains possible. However, the current analysis gives greater weight to the preserved-simplicity interpretation of the central region.

This remains a hypothesis to be tested, not an established property of Z13.

### Overlap with Previously Published Z13 Candidate Research

To identify possible overlaps with previously published Z13 candidates, we compared results from five pattern-search configurations: the four-symbol merge, the 3+2 grouping, the 2+2+2 grouping, the two-pair 2+2 merge, and the two-symbol single-pair merge. In the two-pair 2+2 experiment, two disjoint pairs of cipher-symbol classes are treated as separate merged groups. The result files use the same glyph placeholders as the rest of this README. These are alternative pattern-search assumptions, not independent confirmations.

| Surname | Our candidate(s) | Method | Previously published candidate(s) |
|---|---|---|---|
| HABASH | `SHAHANA HABASH`, `SHAHARA HABASH` | 3+2 | `SHAD ASA HABASH`, `SEAN ASA HABASH`, `STAN ASA HABASH` (glurk) |
| HABASH | `SHABANA HABASH` | 2+2+2 | Same proposals above |
| HARRAH | `AIRIANA HARRAH` | 2+2+2 | `ADRIAN A HARRAH` (glurk) |
| **HARRAH** | **`ADRIANA HARRAH` — exact concatenated 13-character match** | **2+2** | **`ADRIAN A HARRAH` (glurk)** |
| HARRAH | `AARIANA HARRAH`, `ARRIANA HARRAH` | 3+2 | Same proposal above |
| REZENDEZ | `ENDRE REZENDEZ` | 2+2+2 | `EDDIE RESENDES` (David Oranchak) |
| **RESENDES** | **`EDDIE RESENDES`** | **2+2 — exact full-name match** | **`EDDIE RESENDES` (David Oranchak)** |
| HANASH | `SHAHARA HANASH` | 3+2 | Similar spelling to HABASH proposals above |
| HANASH | `SHANAYA HANASH`, `SHAWANA HANASH` | 2+2+2 | Similar spelling to HABASH proposals above |
| HADASH | `SHARADA HADASH`, `SHADAYA HADASH` | 2+2+2 | Similar spelling to HABASH proposals above |
| MANANGAN | `ANGLA MANANGAN`, `ANGIA MANANGAN` | 3+2 | `NANNANLA` (Matthew Dominik) |
| MAHANNAH | `AANYA MAHANNAH`, `ANNIA MAHANNAH`, `ANNYA MAHANNAH`, `AUNNA MAHANNAH` | 3+2 | Same proposal above |
| MAHANNAH | `AHNYA MAHANNAH` | 2+2+2 | Same proposal above |
| MANANTAN | `ANTIA MANANTAN`, `ANTHA MANANTAN` | 3+2 | Same proposal above |
| MANANTAN | `ATTIA MANANTAN` | 2+2+2 | Same proposal above |
| VANARMAN | `AAMNA VANARMAN` | 3+2 | `AIMNOTONORMAN` (Matthew Dominik) |

**Exact candidate-string overlaps in the two-pair 2+2 results:**

- **`ADRIAN A HARRAH` (glurk):** The 2+2 dataset contains `ADRIANA HARRAH` under the hypothesis `A=⊗ ; N=⊥` (rank 1 within that hypothesis), with a marginal-count product proxy of 282,140,857. The dataset stores the first name as `ADRIANA`; concatenating the published candidate's `ADRIAN` and middle initial `A` produces the same seven-letter sequence. Thus, after removing spaces, both produce the exact 13-character string `ADRIANAHARRAH`. This is an exact concatenated-string match, although the Census row represents `ADRIANA` as a single first-name field and does not independently establish a middle initial.
- **`EDDIE RESENDES` (David Oranchak):** The 2+2 experiment produced the complete first-name and surname string `EDDIE RESENDES`, character for character. It appears under the hypothesis `A=⊗ ; E=N` (rank 1 within that hypothesis), with a marginal-count product proxy of 178,978,400. This is an exact full-name match between the external candidate and a row in the Census-based pattern-search output. `EDDIE RESENDES` also ranks third by the same marginal-count product proxy among the 674 candidates in the separate homophonic-substitution results.

These are exact textual overlaps under the stated concatenation rule, not evidence that either candidate is the plaintext solution. The frequency product is only a rough sorting proxy, not a full-name frequency or probability.

The exact surname overlaps are **HABASH**, **HARRAH**, and **RESENDES**. `REZENDEZ` is a spelling-similar result to `RESENDES`, not an exact surname match. The 2+2 results include two exact candidate-string overlaps: `ADRIANA HARRAH` (matching `ADRIAN A HARRAH` after concatenation) and `EDDIE RESENDES`. The `ENDRE REZENDEZ` row from 2+2+2 is only a spelling-similar surname case. **HANASH** and **HADASH** are spelling variants resembling **HABASH**, rather than exact surname matches. For HARRAH, our search returned `AIRIANA` in 2+2+2, `ADRIANA` in 2+2, and `AARIANA` and `ARRIANA` in 3+2. The 2+2 result `ADRIANA HARRAH` is an exact match to the published `ADRIAN A HARRAH` after concatenating `ADRIAN` with the middle initial `A` and removing spaces. This normalization should not be mistaken for evidence that the Census first-name field itself records `ADRIAN A` as a two-part given name.

The MANANGAN, MANANTAN, and MAHANNAH rows are approximate surname-level similarities to the previously proposed string `NANNANLA`; the VANARMAN row is an approximate surname-level similarity to `AIMNOTONORMAN`. These are lexical comparisons, not exact candidate matches or evidence that the studies use the same method. The Zenodo record for `NANNANLA` (19104092) identifies itself as replaced by later records, including 22818582; the later 22818582 paper explicitly downgrades the earlier NANNANLA closure-signature claim and withdraws its downstream Z32 angle construction. The `AIMNOTONORMAN` paper presents a different constraint-based candidate and describes its remaining letters as lexical completions, not values uniquely forced by Z13. These qualifications should be considered when comparing the proposals.

These are candidate-string and surname-level overlaps only. The Census first-name and surname tables do not establish that a particular full-name combination belonged to a real person. Nor do these similarities establish any connection to the Zodiac case. Since all configurations analyze the same short cipher, results across them should not be treated as independent evidence.

**References:** [Z13 Solutions – Zodiac Killer Ciphers Wiki](https://zodiackillerciphers.com/wiki/index.php?title=Z13_Solutions) (glurk proposals); [David Oranchak's discussion](https://zodiackillerciphers.com/my-name-is-sarah-the-horse/); [related forum discussion](https://www.tapatalk.com/groups/zodiackillerfr/my-name-is-possible-solution-t1049.html). Additional approximate-comparison references: [Dominik, *The Zodiac Z13 and Z32 Ciphers as a Structural Anti-Cipher System* (Zenodo 19104092)](https://zenodo.org/records/19104092); [Dominik, *A Falsification-Driven Structural Reconstruction of the Zodiac Z13 Cipher* (Zenodo 22818582)](https://zenodo.org/records/22818582).

### Observed Name Similarity and the Gaikowski Family

The names **GENEVEVE** and **GENEVIVE**, produced by the four-symbol-merge and 3+2 pattern-matching experiments, show a notable spelling resemblance to **Genevieve**. These are outputs of different normalization hypotheses applied to the same short ciphertext and Census datasets. They are not independent confirmations.

For example, the name **Genevieve** appears in family relationship records associated with the **Gaikowski** family. This is an observation about a name appearing in family records, not evidence that either pattern-matching result refers to a particular person.

The Gaikowski surname also appears in FBI FOIA-related records. However, these name and record associations do not establish a connection to the Zodiac case, nor do they demonstrate that the Z13 cipher encodes a member of the Gaikowski family.

**This is an exploratory observation, not evidence of criminal involvement or identification.**

## 6. Official records and FOIA references

For primary-source government material, consult:

- [FBI FOIA Log 2018, Part 1](https://vault.fbi.gov/foia-log-2018-part-01/FOIA%20Log%202018%20Part%2001%20%28Final%29/)
- [FBI FOIA Log 2021, Part 1](https://vault.fbi.gov/foia-log-2021-part-01/FOIA%20Log%202021%20Part%2001%20%28Final%29/)
- [FBI Vault: The Zodiac Killer](https://vault.fbi.gov/The%20Zodiac%20Killer)

**Important:** A person's name appearing as the subject of a FOIA request log is not, by itself, proof that the person was a Zodiac suspect, was investigated in connection with the case, or was implicated in a crime. A FOIA log documents a records request; the underlying released records must be read and evaluated separately. This repository makes no claims about family relationships, private life, or anyone's involvement in the case.

## 7. Limitations

- Z13 is only 13 symbols long. Many strings and assumptions can share a short equality pattern.
- The normalization experiment assumes that selected distinct cipher symbols can be treated as one plaintext-letter class. That assumption has not been independently established.
- The segment-based encoding-complexity hypothesis is exploratory and has not been tested against a complete encoding model. Visible repetition and symbol diversity do not independently establish different encoding mechanisms.
- The merge-hypothesis matching experiments require one-to-one symbol-to-letter maps. Section 4 also reports a homophonic count in which different cipher symbols may share a letter. Randomized, cyclic, or context-dependent symbol selection is not modeled.
- Pattern agreement alone does not distinguish any of the 674 homophonic combinations, and a directory-name resemblance does not by itself make a candidate more likely than the others.
- The known Z408 and Z340 solutions do not establish that Z13 uses the same cipher method.
- This search does not test every possible cipher system, including transposition, polyalphabetic methods, null symbols, spelling variation, or non-name plaintext.
- Census first-name and surname lists are aggregate datasets, not a verified directory of full-name combinations.
- A pattern match does not establish that a full-name combination belongs to a particular person, connects that person to the Zodiac case, or identifies the Zodiac Killer.

**Z13 remains unsolved. No candidate should be described as the identified Zodiac Killer on the basis of this experiment.**

## 8. Post-1.0 Follow-Up Research: Entropy Comparison with Known Zodiac Ciphers

This section documents follow-up research conducted **after the release of version 1.0** of this project. It is not part of the original Z13 candidate-generation experiment or the v1.0 release findings. The purpose of this subsequent work was to explore whether candidate names identified through the earlier pattern-matching process exhibit entropy characteristics numerically similar to those of previously solved Zodiac ciphers, particularly Z340 and Z408.

The known ciphertexts are used as statistical reference points. This experiment does not attempt to decrypt Z340 or Z408, and it does not establish that Z13 uses the same encryption method.

### 8.1. Entropy Metrics

The analysis uses Shannon entropy calculated over overlapping sequences of different lengths:

\[
H_k = -\sum_{g \in G_k} p(g)\log_2 p(g)
\]

Here, \(G_k\) is the set of distinct k-grams and \(p(g)\) is the observed relative frequency of each k-gram.

| Metric | Description |
|---|---|
| H1 | Shannon entropy of individual symbols (1-grams) |
| H2 | Shannon entropy of adjacent two-symbol sequences (bigrams) |
| H3 | Shannon entropy of adjacent three-symbol sequences (trigrams) |
| H4 | Shannon entropy of adjacent four-symbol sequences (4-grams) |

Higher entropy indicates a more diverse or evenly distributed k-gram frequency distribution, while lower entropy indicates greater concentration in fewer patterns. These metrics summarize distributions; they do not preserve the positions of patterns or establish the underlying encryption mechanism.

### 8.2. Numerical Nearest Matches to Z340

The first comparison examined the entropy values of simulated candidate-name sequences against the observed Z340 ciphertext.

| Metric | Closest candidate | Candidate mean | Z340 value | Absolute difference |
|---|---|---:|---:|---:|
| H2 | `TITILOLA LOTTA` | 8.201355 | 8.248742 | 0.047387 |
| H3 | `EILEENE NEWLEN` | 8.389037 | 8.389045 | 0.000008 |
| H4 | `LAREESE SEARLS` | 8.396100 | 8.396605 | 0.000504 |

**EILEENE NEWLEN** is particularly noteworthy because its simulated H3 value is numerically very close to the observed Z340 H3 value, with an absolute difference of approximately 0.000008.

Other candidates also produced very close H3 values, indicating that this numerical proximity is not unique to EILEENE NEWLEN. The no-candidate baseline already produced an H3 mean of 8.388302, approximately 0.000743 away from Z340. That baseline mean is reproduced by `python scripts/04_z13_long_cipher_similarity.py --iterations 600 --seed 1301`. Therefore, the observed proximity should not be interpreted as candidate-specific evidence.

### 8.3. Comparison with the Two Original Z13 Candidates

The two original candidates generated by the four-symbol-merge and 3+2 grouping experiments were also examined:

| Candidate | H3 | Absolute difference from Z340 H3 |
|---|---:|---:|
| `GENEVEVE VINGE` | 8.386530 | 0.002515 |
| `GENEVIVE VINGE` | 8.387513 | 0.001532 |
| `EILEENE NEWLEN` | 8.389037 | 0.000008 |

These H3 means are taken from `data/04_z13_repository_name_entropy.csv`. Among the 120 candidates in that file, `GENEVEVE VINGE` is the farthest from the Z340 H3 value. `GENEVIVE VINGE` is closer to Z340 than `GENEVEVE VINGE`, but farther than EILEENE NEWLEN and farther than the no-candidate baseline. Consequently, H3 similarity alone does not establish a statistical advantage for either of the two original Z13 candidates.

### 8.4. H3 sampling error and adjusted p-values

The file `data/04_z13_repository_name_entropy.csv` records 120 candidates from the 340-character simulation, with 200 trials per candidate. A per-candidate sampling error for H3 can be approximated as `|H3_delta / H3_paired_effect_dz| / sqrt(200)`. Across the 120 candidates that approximation ranges from 0.000721 to 0.000924, with median 0.000827 and mean 0.000828, so 0.0008 is a rounded typical value rather than an exact standard error for every candidate.

Using that 0.0008 threshold and the reported Z340 H3 value 8.389045, 71 of the 120 candidates lie within 0.0008 of Z340 H3. `EILEENE NEWLEN` is the closest, with H3 mean 8.389037 and absolute difference 0.000008. Its `H3_paired_p` is 0.0097, which is rank 18 of 120 by p-value, and its stored `H3_BH_q` is 0.0913.

The stored `H3_BH_q` column is a Benjamini-Hochberg adjustment of all 840 paired p-values in the file (120 candidates × 7 metrics: H1, H2, H3, H4, IC, repeat_bigram_p1, and repeat_bigram_p19). A naive Benjamini-Hochberg adjustment of the 120 H3 p-values alone gives about 0.065 for `EILEENE NEWLEN` before the step-up monotonic correction (`p × 120 / 18 = 0.0648`) and 0.0631 after that correction. Those H3-only values are smaller than the stored 0.0913 because the stored column corrects a larger family of tests.

These figures are computed by:

```bash
python scripts/07_z13_entropy_csv_summary.py
```

The 0.0008 sampling-error figure is an approximation from the paired effect size. It is not a separately estimated Monte Carlo standard error, and the nearest-match comparison remains a descriptive ranking.

### 8.5. Comparison with Z408

A corresponding exploratory comparison was also conducted using Z408 as a reference. Some candidate names produced relatively close entropy values, but the nearest candidates differed depending on the metric:

- H2 and H3: `ANGIA MANANGAN`
- H4: `LALITA TOTILLO`

The results did not establish a consistent advantage for either of the two original Z13 candidates.

Z340 and Z408 have different ciphertext lengths (340 and 408 symbols). Entropy estimates, particularly for higher-order k-grams, are affected by sequence length and finite-sample limitations. Their numerical distances should therefore not be interpreted as a perfectly controlled head-to-head comparison.

### 8.6. Interpretation and Limitations

The exploratory analysis suggests that Z340 may be a more promising reference for further entropy-based investigation under the current simulation setup.

In particular, EILEENE NEWLEN produced an H3 value extremely close to the observed Z340 value. Nevertheless, this observation does not establish that the name is encoded in Z13 or that it is more likely to be correct than the original candidates.

Several limitations must be considered:

1. **No established statistical significance:** The nearest-match tables provide descriptive numerical rankings, not calibrated significance tests of candidate-to-ciphertext distance.
2. **Baseline proximity:** The no-candidate baseline was already close to Z340 on H3.
3. **Finite-sample effects:** H4 approaches its finite-sample ceiling for a 340-symbol sequence, reducing its discriminatory value.
4. **Simplified encryption model:** The simulations use a simplified Z408-derived homophonic substitution model and do not reconstruct the complete Zodiac encryption process.
5. **Different experimental conditions:** The Z340 and Z408 comparisons used different sequence lengths and simulation trial counts.

A more rigorous follow-up should use matched simulation conditions, empirical null distributions, and multiple-comparison correction. Additional structural measurements, including positional repetition patterns and lag-specific correlations, should also be considered.

**Working conclusion:** The current results identify EILEENE NEWLEN as a noteworthy numerical match to Z340 in H3 entropy. Z340 appears to be a more promising reference for further exploration than Z408 in this particular experiment. However, neither observation establishes a Z13 solution or provides statistically significant evidence in favor of a specific candidate.


### 8.7. Follow-up Research: Historical Directory Records for Similar Names

As part of a subsequent investigation following the initial candidate analysis, historical city directories from the San Francisco area were reviewed for names resembling the candidate string `EILEENE NEWLEN`. A similar name, `Eileen Newlen`, appears in directories from 1935, 1937, and 1948–1949.

The review also noted other names appearing in the same historical directory entries as part of the broader documentary cross-check. These names are mentioned only as details found in the directories; the available records do not establish any relationship among the individuals or any connection to the Zodiac case.

San Francisco is among the geographical areas associated with the Zodiac case, but this geographical overlap does not establish a connection between the directory entries and the case.

The directory entries are based on searchable historical transcriptions; the original scanned pages should be consulted to verify them.


## Post-1.1 Follow-Up Research

After applying the Binary-Flip analysis method to Z32, I revisited Z13 using the same analytical approach. The purpose was to examine the Z13 structure again and check the existing candidate results using the repository's previously generated merge datasets. This structural follow-up filters the **four-symbol merge**, **2+2+2 merge**, **3+2 merge**, and two-pair **2+2** datasets; it does not generate a new candidate set. The two-pair 2+2 results are included here alongside the other merge datasets.

The existing datasets contain the following results:

| Experiment | Matching rows | Relevant candidate results |
|---|---:|---|
| Four-symbol merge | 2 | `GENEVEVE VINGE` |
| 2+2+2 merge | 44 | No exact match for `GENEVEVE VINGE`, `GENEVIVE VINGE`, or `EILEENE NEWLEN` |
| 3+2 merge | 74 | `GENEVIVE VINGE` and `EILEENE NEWLEN` |
| Two-pair 2+2 merge | 257 | No exact match for `GENEVEVE VINGE`, `GENEVIVE VINGE`, or `EILEENE NEWLEN` |

Filtering the existing merge results recovers `GENEVEVE VINGE` from the four-symbol dataset, and `GENEVIVE VINGE` and `EILEENE NEWLEN` from the 3+2 dataset. `GENEVEVE VINGE` and `GENEVIVE VINGE` share the same surname and seven of eight first-name characters. The 2+2+2 and two-pair 2+2 datasets produce other exact pattern matches, but none of these three previously highlighted candidate strings appears as an exact result in either dataset. Therefore, the existing results do **not** show that all four experiments independently reproduce the same candidates.

The follow-up structural review also identified a **closed triangular cyclic-reference structure** in the repeated-symbol connection graph. The three pair-level units form the cycle P1 ↔ P2 ↔ P3 ↔ P1 through the shared symbol `0`. This structure corresponds to the same central region of Z13 that the earlier analysis had identified as potentially containing symbols with a key-like or control-like role in candidate interpretation.

Here, “cyclic reference” describes only the topology of the observed repeated-symbol connections. It does not imply execution flow, pointer references, or a specific mechanism in the original cipher. Likewise, the Binary-Flip representation is a bookkeeping model for symbol occurrences and does not imply that the original cipher uses binary encoding or a binary state machine.

For the detailed transcription, zero-based positions, pair relationships, graph, candidate comparisons, and methodological caveats, see [`revisited_z13.md`](revisited_z13.md). The underlying result files used in this structural follow-up are [four-symbol merge](data/01_z13_census_quad_name_matches.csv), [2+2+2 merge](data/03_z13_222_name_matches.csv), [3+2 merge](data/02_z13_32_name_matches.csv), and the two-pair [2+2 matching results](data/09_z13_22_name_matches.csv) and [2+2 hypothesis summary](data/09_z13_22_hypothesis_summary.csv).

## 9. References

- [Open Cryptology: On the 32-Character Zodiac Cipher](https://opencryptology.org/2023/982/text)
- [FBI Vault: The Zodiac Killer](https://vault.fbi.gov/The%20Zodiac%20Killer)
- [Wolfram: The Solution of the Zodiac Killer's 340-Character Cipher](https://blog.wolfram.com/2021/03/24/the-solution-of-the-zodiac-killers-340-character-cipher/)
- [Virginia Tech: The New Cryptographers](https://news.vt.edu/articles/2021/04/the-new-cryptographers.html)

## 10. Repository files

The repository contains the single-pair two-symbol merge, two-pair 2+2 merge, four-symbol merge, 3+2 grouping, 2+2+2 grouping, and homophonic-count experiments, plus the entropy comparison files:

- `scripts/01_z13_quad_merge_search.py` — four-symbol-merge search script
- `scripts/02_z13_32_validation.py` — 3+2 hypothesis generation and exact-pattern validation script
- `data/01_z13_census_quad_hypothesis_summary.csv` — four-symbol-merge hypothesis summary
- `data/01_z13_census_quad_name_matches.csv` — four-symbol-merge matching rows
- `data/02_z13_32_name_matches.csv` — all 74 matching rows from the 3+2 experiment
- `data/02_z13_32_hypothesis_summary_matched.csv` — the 24 hypotheses with at least one match in the 3+2 experiment
- `scripts/03_z13_222_validation.py` — 2+2+2 hypothesis generation and exact-pattern validation script
- `data/03_z13_222_name_matches.csv` — all 44 matching rows from the 2+2+2 experiment
- `data/03_z13_222_hypothesis_summary.csv` — one header row (`hypothesis,pattern,match_count`) plus 420 data rows, one for each normalization hypothesis, including hypotheses with no matching names. The header is not a data row and is not counted in the 420.
- `scripts/04_z13_long_cipher_similarity.py` — Monte Carlo entropy comparison script used for the no-candidate baseline
- `data/04_z13_repository_name_entropy.csv` — candidate-level entropy results from the 340-character simulation used for the Z340 comparison, including H2, H3, and H4 metrics and statistical comparison fields.
- `data/04_z13_repository_name_entropy_408.csv` — candidate-level entropy results from the 408-character simulation used for the Z408 comparison, including H2, H3, and H4 metrics and statistical comparison fields.
- `scripts/05_z13_2merge_search.py` — two-symbol-merge search script
- `data/05_z13_2merge_hypothesis_summary.csv` — two-symbol-merge hypothesis summary
- `data/05_z13_2merge_name_matches.csv` — all 207 matching rows from the two-symbol-merge experiment
- `data/09_z13_22_name_matches.csv` — all 257 matching rows from the two-pair 2+2 experiment
- `data/09_z13_22_hypothesis_summary.csv` — summary of the 210 two-pair 2+2 hypotheses
- `scripts/09_z13_22_search.py` — reproducible two-pair 2+2 hypothesis generation and exact-pattern search

The 2+2 result files can be regenerated with `scripts/09_z13_22_search.py`. The script enumerates the 210 hypotheses formed by selecting four of the eight distinct cipher-symbol classes and partitioning them into two disjoint pairs. It writes both the complete matching rows and the hypothesis summary using the original glyph placeholders (`⊕`, `⊗`, and `⊥`) in the hypothesis columns.
- `scripts/06_z13_homophonic_search.py` — homophonic and bijective concatenation count, plus the Bell(8) partition-union check
- `data/06_z13_homophonic_name_matches.csv` — all 674 first-name/surname concatenations that fit the Z13 pattern under homophonic substitution, ranked by the marginal-count product proxy
- `scripts/07_z13_entropy_csv_summary.py` — summary of H3 sampling-error, nearest-match, and Benjamini-Hochberg figures from `data/04_z13_repository_name_entropy.csv`

The 3+2 matching file records the hypothesis, canonical pattern, rank within the hypothesis, first name, surname, separate Census frequency counts, and the marginal-count product proxy. The summary file records each matching hypothesis, its canonical pattern, and its number of matching rows. The 2+2+2 script enumerates 420 hypotheses by selecting six of the eight cipher-symbol classes and partitioning them into three disjoint pairs. It writes the summary CSV with a header row and then reads that file back with the first line treated as a header, so the 420 count is the number of data rows only. Its matching CSV records the hypothesis, canonical pattern, candidate names, separate Census frequency counts, and the marginal-count product proxy. The 2+2+2 experiment produced 24 hypotheses with at least one match and 44 matching rows.

Run the search scripts from the repository root, with the two Census CSV input files in the current working directory:

```bash
python scripts/01_z13_quad_merge_search.py
python scripts/02_z13_32_validation.py
python scripts/03_z13_222_validation.py
python scripts/05_z13_2merge_search.py
python scripts/06_z13_homophonic_search.py
```

These scripts accept optional `--first-names`, `--last-names`, and `--output-prefix` arguments. By default, `--first-names` and `--last-names` look for `Names2020_FirstNames_Sex(Sheet1).csv` and `Names2020_LastNames_RaceHispanic(Sheet1).csv` in the current working directory. Default `--output-prefix` values write into `data/`, resolved from the repository root. The merge scripts write a hypothesis summary and matching rows. The homophonic script writes the 674 matching combinations. The Census input datasets are not included in this repository.

The entropy CSV summary does not need the Census files:

```bash
python scripts/07_z13_entropy_csv_summary.py
```

### Reproducibility

The official Census XLSX source files have these SHA-256 hashes:

| File | SHA-256 |
|---|---|
| `Names2020_FirstNames_Sex.xlsx` | `b763374b9b0ea4a9496f8563721312e8572e5a45136d34244db9ffba666c3326` |
| `Names2020_LastNames_RaceHispanic.xlsx` | `2e773c7edd934bb340b09be46e5d991b74a65cd63f547c94f80b6e233db462b3` |

The search scripts read CSV exports of Sheet1 from those XLSX files, saved under the expected names `Names2020_FirstNames_Sex(Sheet1).csv` and `Names2020_LastNames_RaceHispanic(Sheet1).csv`. Converted CSV hashes are not recorded, because they vary with the conversion tool and settings.

The no-candidate baseline H3 mean of 8.388302 is reproduced by:

```bash
python scripts/04_z13_long_cipher_similarity.py --iterations 600 --seed 1301
```

The per-candidate entropy files `data/04_z13_repository_name_entropy.csv` and `data/04_z13_repository_name_entropy_408.csv` do not currently include their generation script, random seed, or control definition, so those candidate-level values are not reproducible from this repository alone.

Suggested next steps:

1. Add a unified script for merge sizes 2 through 7.
2. Add unit tests for canonical-pattern generation and hypothesis enumeration.
3. Record input-file hashes and run parameters.
4. Compare observed match counts with randomized-pattern baselines.
5. Keep exact pattern matches separate from approximate spelling similarities and documentary research.

## 11. Conclusion

This research combines an initial structural investigation of Z13 with follow-up statistical and documentary analysis. The initial work examined repeated-symbol relationships and alternative grouping configurations to generate candidate patterns. The follow-up work evaluated these candidates through entropy comparisons with known Zodiac ciphers and searches for similar names in historical records.

The four-symbol and 3+2 grouping experiments produced the closely related candidates `GENEVEVE VINGE` and `GENEVIVE VINGE`. Both share the same 8+5 character structure and seven of eight first-name characters in the same positions. The separate two-pair 2+2 experiment also produced the exact full-name string `EDDIE RESENDES`, which matches a candidate listed in David Oranchak's earlier Z13 discussion. This is an exact textual overlap, not evidence that the candidate is more likely to be the plaintext; `EDDIE RESENDES` also ranks highly in the repository's separate homophonic-substitution results. Another candidate, `EILEENE NEWLEN`, had already appeared in the initial pattern-matching results but attracted further attention during subsequent entropy analysis because of its close numerical H3 match to Z340. A similar name, `Eileen Newlen`, was also found in historical directories.

These observations provide different avenues for further examination, but do not independently validate any candidate. The grouping experiments share the same ciphertext and Census datasets, while the entropy comparisons rely on a simplified simulation model. Pattern agreement alone does not distinguish any of the 674 homophonic combinations, and a directory-name resemblance does not by itself make a candidate more likely than the others.

Taken together, the structural, statistical, and documentary investigations offer complementary perspectives on the candidate patterns. However, they do not establish the plaintext of Z13, identify an individual, or demonstrate a connection to the Zodiac case. **Z13 remains unsolved**, and all candidates in this research should be treated as exploratory hypotheses rather than confirmed solutions.

## 12. License

Unless otherwise noted, the original research documentation and materials in this repository are licensed under **Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International (CC BY-NC-SA 4.0)**.

You may share and adapt the licensed material for non-commercial purposes, provided that you give appropriate credit, link to the license, indicate changes, and distribute adaptations under the same license.

- [License deed](https://creativecommons.org/licenses/by-nc-sa/4.0/)
- [Full legal code](https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode)
- [LICENSE](LICENSE)

Third-party materials, Census source datasets, and referenced content may be subject to separate rights or terms. This repository's license notice does not relicense those materials.

---

*This repository documents exploratory research. It is not an official law-enforcement finding and does not identify, accuse, or name any person.*
