# Z13 Cipher Pattern Research

> **Status: exploratory / unsolved.** This repository records a pattern-matching experiment on the Zodiac Killer's 13-symbol cipher (Z13). It does not claim to decrypt the cipher, identify a person, or establish anyone's involvement in the case.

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
| 2 | 28 | 23 | 371 |
| 3 | 56 | 11 | 29 |
| 4 | 70 | 2 | 2 |
| 5 | 56 | 0 | 0 |

These are matching rows across hypotheses, not necessarily unique people or unique full-name strings. One string may match more than one hypothesis.

### Additional experiment: two separate merge groups (3+2)

A second experiment tested two disjoint merge groups at the same time: one group of three distinct cipher-symbol classes and one group of two other distinct classes. The two groups are treated as separate plaintext-letter classes; all remaining symbol classes stay distinct.

There are 560 such hypotheses. Using the same exact 13-position equality-pattern matching procedure and the same supplied Census datasets, 24 hypotheses produced at least one match, yielding 74 matching rows.

| Experiment | Hypotheses tested | Hypotheses with at least one match | Matching rows |
|---|---:|---:|---:|
| 3+2 | 560 | 24 | 74 |

### Similar Names Across the Four-Symbol and 3+2 Experiments

Two separate experiments produced candidates with the same surname and very similar first names:

| Experiment | Candidate | First name | First-name length | Surname | Surname length |
|---|---|---|---:|---|---:|
| Four-symbol merge | `GENEVEVE VINGE` | GENEVEVE | 8 | VINGE | 5 |
| 3+2 grouping | `GENEVIVE VINGE` | GENEVIVE | 8 | VINGE | 5 |

The first names differ at **zero-based position 5**:

| Position | 0 | 1 | 2 | 3 | 4 | **5** | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| Four-symbol merge | G | E | N | E | V | **E** | V | E |
| 3+2 grouping | G | E | N | E | V | **I** | V | E |

Thus, the two results share the exact surname and seven of the eight first-name characters in the same positions. They are similar pattern-search outputs, not identical names or independent confirmation of a plaintext.

This observation does not establish that either name identifies a real person connected to the Zodiac case or that either name is encoded by Z13. The complete 3+2 matching rows and the summary of its 24 matching hypotheses are included in the repository files listed below.

### Overlap with Previously Published Z13 Candidate Research

To look for overlaps with previously published Z13 candidate research as broadly as possible, this comparison includes results from the baseline four-symbol-merge experiment and the additional 3+2 experiment, as well as a further 2+2+2 experiment. The 2+2+2 experiment treats three disjoint pairs of cipher-symbol classes as three separate merged groups. These experiments broaden the set of tested normalization hypotheses; they do not provide independent confirmation of any candidate.

The table lists candidate surnames from our Census-based pattern search alongside related surnames in previously published Z13 candidate discussions. HABASH, HARRAH, and RESENDES are exact surname overlaps; HANASH and HADASH are spelling similarities to HABASH.

| Surname | Our candidate(s) | Our method | Previously published candidate(s) |
|---|---|---|---|
| HABASH | `SHAHANA HABASH`, `SHAHARA HABASH` | 3+2 | `SHAD ASA HABASH`, `SEAN ASA HABASH`, `STAN ASA HABASH` (glurk) |
| HABASH | `SHABANA HABASH` | 2+2+2 | Same proposals above |
| HARRAH | `AIRIANA HARRAH` | 2+2+2 | `ADRIAN A HARRAH` (glurk) |
| HARRAH | `AARIANA HARRAH`, `ARRIANA HARRAH` | 3+2 | Same proposal above |
| RESENDES | `ENDRE RESENDES` | 2+2+2 | `EDDIE RESENDES` (discussed by David Oranchak) |
| HANASH | `SHAHARA HANASH` | 3+2 | HABASH proposals listed above |
| HANASH | `SHANAYA HANASH`, `SHAWANA HANASH` | 2+2+2 | HABASH proposals listed above |
| HADASH | `SHARADA HADASH`, `SHADAYA HADASH` | 2+2+2 | HABASH proposals listed above |

**Interpretation:** HABASH, HARRAH, and RESENDES are exact surname overlaps; HANASH and HADASH are spelling similarities to HABASH. For HARRAH, our Census-based search produced three first-name variants across two experiments: `AIRIANA` in 2+2+2 and `AARIANA` and `ARRIANA` in 3+2. The previously published candidate shown here is `ADRIAN A HARRAH`. The complete names differ. The grouping method identifies which symbol-merging experiment produced each of our candidates. These pattern matches are not verified identities or evidence of any connection to the Zodiac case. Census first-name and surname frequency tables do not establish actual full-name combinations.

**References:** [Z13 Solutions – Zodiac Killer Ciphers Wiki](https://zodiackillerciphers.com/wiki/index.php?title=Z13_Solutions) (glurk proposals); [David Oranchak's discussion](https://zodiackillerciphers.com/my-name-is-sarah-the-horse/); [related forum discussion](https://www.tapatalk.com/groups/zodiackillerfr/my-name-is-possible-solution-t1049.html).

### Observed Name Similarity and the Gaikowski Family

The names **GENEVEVE** and **GENEVIVE**, independently produced by the four-symbol-merge and 3+2 pattern-matching experiments, show a notable spelling resemblance to **Genevieve**.

For example, the name **Genevieve** appears in family relationship records associated with the **Gaikowski** family. This is an observation about a name appearing in family records, not evidence that either pattern-matching result refers to a particular person.

The Gaikowski surname also appears in FBI FOIA-related records. However, these name and record associations do not establish a connection to the Zodiac case, nor do they demonstrate that the Z13 cipher encodes a member of the Gaikowski family.

**This is an exploratory observation, not evidence of criminal involvement or identification.**

## 5. Official records and FOIA references

For primary-source government material, consult:

- [FBI FOIA Log 2018, Part 1](https://vault.fbi.gov/foia-log-2018-part-01/FOIA%20Log%202018%20Part%2001%20%28Final%29/)
- [FBI FOIA Log 2021, Part 1](https://vault.fbi.gov/foia-log-2021-part-01/FOIA%20Log%202021%20Part%2001%20%28Final%29/)
- [FBI Vault: The Zodiac Killer](https://vault.fbi.gov/The%20Zodiac%20Killer)

**Important:** A person's name appearing as the subject of a FOIA request log is not, by itself, proof that the person was a Zodiac suspect, was investigated in connection with the case, or was implicated in a crime. A FOIA log documents a records request; the underlying released records must be read and evaluated separately. This repository makes no claims about family relationships, private life, or anyone's involvement in the case.

## 6. Limitations

- Z13 is only 13 symbols long. Many strings and assumptions can share a short equality pattern.
- The experiment assumes that selected distinct cipher symbols can be treated as one plaintext-letter class. That assumption has not been independently established.
- The known Z408 and Z340 solutions do not establish that Z13 uses the same cipher method.
- This search does not test every possible cipher system, including transposition, polyalphabetic methods, null symbols, spelling variation, or non-name plaintext.
- Census first-name and surname lists are aggregate datasets, not a verified directory of full-name combinations.
- A pattern match does not establish that a full-name combination belongs to a particular person, connects that person to the Zodiac case, or identifies the Zodiac Killer.

**Z13 remains unsolved. No candidate should be described as the identified Zodiac Killer on the basis of this experiment.**

## 7. References

- [Open Cryptology: On the 32-Character Zodiac Cipher](https://opencryptology.org/2023/982/text)
- [FBI Vault: The Zodiac Killer](https://vault.fbi.gov/The%20Zodiac%20Killer)
- [Wolfram: The Solution of the Zodiac Killer's 340-Character Cipher](https://blog.wolfram.com/2021/03/24/the-solution-of-the-zodiac-killers-340-character-cipher/)
- [Virginia Tech: The New Cryptographers](https://news.vt.edu/articles/2021/04/the-new-cryptographers.html)

## 8. Repository files

The repository contains the four-symbol-merge experiment and the additional 3+2 results:

- `01_z13_quad_merge_search.py` — four-symbol-merge search script
- `02_z13_32_validation.py` — 3+2 hypothesis generation and exact-pattern validation script
- `01_z13_census_quad_hypothesis_summary.csv` — four-symbol-merge hypothesis summary
- `01_z13_census_quad_name_matches.csv` — four-symbol-merge matching rows
- `02_z13_32_name_matches.csv` — all 74 matching rows from the 3+2 experiment
- `02_z13_32_hypothesis_summary_matched.csv` — the 24 hypotheses with at least one match in the 3+2 experiment

The 3+2 matching file records the hypothesis, canonical pattern, rank within the hypothesis, first name, surname, separate Census frequency counts, and the marginal-count product proxy. The summary file records each matching hypothesis, its canonical pattern, and its number of matching rows.

Run the 3+2 validation script from a directory containing the two Census CSV input files with `python 02_z13_32_validation.py`. Optional `--first-names`, `--last-names`, and `--output-prefix` arguments allow custom paths. The script writes the complete hypothesis summary and matching rows. The Census input datasets are not included in this repository.

Suggested next steps:

1. Add a unified script for merge sizes 2 through 7.
2. Add unit tests for canonical-pattern generation and hypothesis enumeration.
3. Record input-file hashes and run parameters.
4. Compare observed match counts with randomized-pattern baselines.
5. Keep exact pattern matches separate from approximate spelling similarities and documentary research.

## 9. License

Unless otherwise noted, the original research documentation and materials in this repository are licensed under **Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International (CC BY-NC-SA 4.0)**.

You may share and adapt the licensed material for non-commercial purposes, provided that you give appropriate credit, link to the license, indicate changes, and distribute adaptations under the same license.

- [License deed](https://creativecommons.org/licenses/by-nc-sa/4.0/)
- [Full legal code](https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode)
- [LICENSE](LICENSE)

Third-party materials, Census source datasets, and referenced content may be subject to separate rights or terms. This repository's license notice does not relicense those materials.

---

*This repository documents exploratory research. It is not an official law-enforcement finding and does not identify, accuse, or name any person.*
