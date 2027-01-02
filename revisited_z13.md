# Revisited Z13 Analysis

This document consolidates the exploratory Z13 re-analysis documented in [Issue #6](https://github.com/gnh1201/z13_cipher_decrypt/issues/6), including the original block partition, follow-up pair grouping, the investigation of the symbols `z`, `K`, and `M`, and the comparison with previously generated name candidates.

## 1. Scope and methodological note

The analysis applies a block-based connection graph approach also used in the Z32 investigation. The binary sequence is used only as a bookkeeping representation for observing symbol-occurrence states. It does **not** imply that the original cipher uses binary encoding or a binary state machine.

All positions in this document use **zero-based indexing**.

## 2. Input and bookkeeping output

```text
Input:  A E N z 0 K 0 M 0 [ N A M
Output: 1 1 1 1 1 1 0 1 1 1 0 0 0
```

The input and output each contain 13 positions.

## 3. Four-block partition

The sequence can be partitioned as follows:

| Block | Input symbols | Position range | Binary output |
|---|---|---:|---|
| Block 1 | `A E N` | 0–2 | `111` |
| Block 2 | `z 0 K 0` | 3–6 | `1110` |
| Block 3 | `M 0 [ N` | 7–10 | `1110` |
| Block 4 | `A M` | 11–12 | `00` |

The overall structure is:

```text
B1: 111    (3 symbols)
B2: 1110   (4 symbols)
B3: 1110   (4 symbols)
B4: 00     (2 symbols)

3 + 4 + 4 + 2 = 13
```

Blocks 2 and 3 have the same length and identical four-bit bookkeeping output, `1110`, despite having different input symbols. The outer blocks have different lengths.

### 3.1 Repeated-symbol connections

Blocks are connected when the same input symbol occurs in both:

| Source block | Target block | Symbol | Zero-based positions |
|---|---|---|---|
| Block 1 | Block 4 | `A` | 0 → 11 |
| Block 1 | Block 3 | `N` | 2 → 10 |
| Block 2 | Block 3 | `0` | 4 → 8 |
| Block 2 | Block 3 | `0` | 6 → 8 |
| Block 3 | Block 4 | `M` | 7 → 12 |

The symbol `0` occurs twice within Block 2, at positions 4 and 6. Block 3 connects to each of the other three blocks in this preliminary graph.

### 3.2 Connection graph

```mermaid
flowchart TD
    B1["Block 1\nA E N\nPositions 0–2\nBinary: 111"]
    B2["Block 2\nz 0 K 0\nPositions 3–6\nBinary: 1110"]
    B3["Block 3\nM 0 [ N\nPositions 7–10\nBinary: 1110"]
    B4["Block 4\nA M\nPositions 11–12\nBinary: 00"]

    B1 -->|"N: 2 → 10"| B3
    B1 -->|"A: 0 → 11"| B4
    B2 -->|"0: 4 → 8"| B3
    B2 -->|"0: 6 → 8"| B3
    B3 -->|"M: 7 → 12"| B4
```

### 3.3 Why the four-block structure is worth testing

1. **Middle-block relationship:** Blocks 2 and 3 share the same four-bit output pattern, even though their input symbols differ. They share the symbol `0`, but are not simple copies of one another.
2. **Outer-block relationship:** Blocks 1 and 4 are connected by the repeated symbol `A`, despite their different lengths.
3. **Central role of Block 3:** Block 3 connects to each of the other three blocks under the repeated-symbol connection model.

These observations motivate further tests, but do not establish that the cipher was designed around four blocks.

## 4. Grouping Blocks 2 and 3 into two-symbol pairs

For a closer inspection of the middle section, combine Blocks 2 and 3 into Group A and divide its eight symbols into four consecutive two-symbol pairs. Blocks 1 and 4 remain as the outer blocks.

```text
Block 1 |              Group A               | Block 4
 A E N  |  z 0  |  K 0  |  M 0  |  [ N     |  A M
  111   |  11   |  10   |  11   |  10      |   00
```

| Unit | Input | Positions | Binary |
|---|---|---:|---|
| Block 1 | `A E N` | 0–2 | `111` |
| Pair 1 (P1) | `z 0` | 3–4 | `11` |
| Pair 2 (P2) | `K 0` | 5–6 | `10` |
| Pair 3 (P3) | `M 0` | 7–8 | `11` |
| Pair 4 (P4) | `[ N` | 9–10 | `10` |
| Block 4 | `A M` | 11–12 | `00` |

The binary sequence inside Group A is:

```text
P1   P2   P3   P4
11   10   11   10
```

### 4.1 Pair-level connections

| Source | Target | Shared symbol | Zero-based positions |
|---|---|---|---|
| Block 1 | Block 4 | `A` | 0 → 11 |
| Block 1 | P4 | `N` | 2 → 10 |
| P1 | P2 | `0` | 4 → 6 |
| P1 | P3 | `0` | 4 → 8 |
| P2 | P3 | `0` | 6 → 8 |
| P3 | Block 4 | `M` | 7 → 12 |

**The three connections among P1, P2, and P3 form a closed triangular cycle (a cyclic reference), not merely three unrelated pairwise links.** Each pair shares the symbol `0`: P1 ↔ P2 (positions 4 and 6), P2 ↔ P3 (positions 6 and 8), and P3 ↔ P1 (positions 8 and 4). Following these links returns to the starting pair, completing the cycle:

```mermaid
flowchart TD
    P1["P1: z 0"]
    P2["P2: K 0"]
    P3["P3: M 0"]
    P1 ---|"0 · positions 4–6"| P2
    P2 ---|"0 · positions 6–8"| P3
    P3 ---|"0 · positions 8–4"| P1
```

This is an undirected structural cycle in the repeated-symbol connection graph. The term "cyclic reference" describes the closed topology of the pair connections; it does not imply execution flow, pointer references, or a mechanism in the original cipher.

P4 is outside this triangle. It connects to Block 1 through `N`, while P3 connects to Block 4 through `M`. Block 1 and Block 4 also connect directly through `A`.

### 4.2 Pair-level interpretation

The four pairs produce an alternating bookkeeping pattern, `11 → 10 → 11 → 10`. The **closed triangular cycle P1 → P2 → P3 → P1** is a repeated-symbol topology: every edge is established by the shared symbol `0`. It is distinct from the alternating binary bookkeeping pattern and the two observations should be analyzed separately.

## 5. Investigating z, K, and M

The first three pairs each contain the symbol `0`, accompanied by a different symbol:

| Pair | Input | Binary output | Distinct symbol |
|---|---|---|---|
| P1 | `z 0` | `11` | `z` |
| P2 | `K 0` | `10` | `K` |
| P3 | `M 0` | `11` | `M` |
| P4 | `[ N` | `10` | No shared `0` |

```text
z 0   K 0   M 0
11    10    11
```

This raises several working hypotheses:

| Hypothesis | Interpretation | What to investigate |
|---|---|---|
| H1: Key or control symbols | `z`, `K`, and `M` may have a key-related or control role | Whether they have a consistent role beyond their current positions |
| H2: Data identifiers | They may identify different data fields or types | Whether their relationships resemble field or type distinctions |
| H3: Structural markers | They may distinguish positions or structures around the repeated `0` | Whether similar marker relationships occur elsewhere |

The current graph does not establish any of these interpretations. In particular, it does not demonstrate that the symbols are cryptographic keys.

## 6. Testing the constraint z = K = M against earlier candidates

The grouped-pair structure motivates a testable working constraint: the distinct symbols `z`, `K`, and `M` may correspond to the same plaintext character.

In zero-based position notation:

```text
P(3) = P(5) = P(7)
```

Applying this constraint to three previously discussed candidates gives:

### 6.1 Candidate alignment

| Position | Cipher symbol | GENEVEVE VINGE | GENEVIVE VINGE | EILEENE NEWLEN |
|---:|:---:|:---:|:---:|:---:|
| 3 | `z` | E | E | E |
| 5 | `K` | E | I | N |
| 7 | `M` | E | E | N |

### 6.2 Constraint result

| Candidate | P(3) | P(5) | P(7) | Result |
|---|:---:|:---:|:---:|---|
| GENEVEVE VINGE | E | E | E | **Matches** |
| GENEVIVE VINGE | E | I | E | Does not match |
| EILEENE NEWLEN | E | N | N | Does not match |

Among these three candidates, only `GENEVEVE VINGE` satisfies the proposed equality constraint:

```text
z = K = M = E
```

This is a useful correspondence between the structural hypothesis and an earlier candidate. However, it is **not independent statistical confirmation**: the candidate was already known when the structural constraint was identified. The constraint should be tested against broader candidate sets and, ideally, applied prospectively during candidate generation.

## 7. Candidate matches involving z, K, and M

The previously generated 4-symbol, 2+2+2, 3+2, and two-pair 2+2 merge datasets were filtered for candidate patterns in which the cipher symbol represented here as `z` (the `⊕` symbol in the stored hypotheses), `K`, and `M` all participate in the substitution rules. The results include both a single shared equivalence group and separate groups.

### 7.1 4-symbol merge

| Hypothesis | First name | Surname | Frequency-product proxy |
|---|---|---|---:|
| `E = z = K = M` | GENEVEVE | VINGE | 25,217 |

This is the direct four-symbol equality result: all four symbols map to the same character.

### 7.2 2+2+2 merge

| Hypothesis | First name | Surname | Frequency-product proxy |
|---|---|---|---:|
| `E = ⊥ / K = M / z = ⊗` | LAREESE | SEARLS | 171,100 |
| `E = K / M = N / z = ⊗` | GIANNINA | NYAGA | 155,817 |
| `E = ⊥ / K = M / z = ⊗` | AILEENE | NEILAN | 154,346 |
| `A = z / E = N / K = M` | ELLEANA | NAHLEN | 38,784 |
| `E = ⊗ / K = ⊥ / M = z` | TAIYANA | YANITY | 18,816 |

These are the five rows in the existing 2+2+2 result file whose three disjoint pair constraints involve all of `z` (stored as `⊕`), `K`, and `M`. The table does not include other 2+2+2 matches that do not involve all three symbols.

### 7.3 3+2 merge

| Hypothesis | First name | Surname | Frequency-product proxy |
|---|---|---|---:|
| `E = K = M / A = z` | INDIANA | NARDIN | 809,368 |
| `E = K = M / A = z` | INDIANA | NAUDIN | 301,476 |
| `A = z = ⊗ / K = M` | EILEENE | NEWLEN | 62,720 |
| `A = z = ⊗ / K = M` | EILEENE | NEALEN | 34,560 |
| `E = z = M / K = ⊥` | GENEVIVE | VINGE | 139,278 |

### 7.4 2+2 merge

The separate two-pair 2+2 dataset was also filtered for hypotheses in which all three symbols `z` (stored as `⊕`), `K`, and `M` participate in the two pair constraints. This produces nine matching records:

| Hypothesis | First name | Surname | Frequency-product proxy |
|---|---|---|---:|
| `N = z / K = M` | OUSSAMA | MALSOM | 159,528 |
| `z = ⊥ / K = M` | ARLIENE | NEILAN | 66,052 |
| `z = ⊗ / K = M` | ARLEENE | NEILAN | 262,186 |
| `z = ⊗ / K = M` | ARLEENE | NEWLAN | 143,152 |
| `z = ⊗ / K = M` | AILEENE | NEWLAN | 84,272 |
| `z = ⊗ / K = M` | ARLEENE | NEYLAN | 81,301 |
| `z = ⊗ / K = M` | REANNON | ONGARO | 63,909 |
| `z = ⊗ / K = M` | RIANNON | ONGARO | 61,479 |
| `z = ⊗ / K = M` | AILEENE | NEYLAN | 47,861 |

These are the nine rows selected from the complete 257-row 2+2 matching dataset. The table includes only hypotheses where the pair constraints collectively involve `z`, `K`, and `M`; it does not include other 2+2 matches that omit one or more of these symbols.

### 7.5 Observations

- `GENEVEVE VINGE` appears under the strict four-symbol equality `E = z = K = M`.
- `GENEVIVE VINGE` appears under a different 3+2 relation, `E = z = M / K = ⊥`. The shared surname is notable, although the two hypotheses are not equivalent.
- `EILEENE NEWLEN` appears under `A = z = ⊗ / K = M`, connecting this candidate to a separate substitution structure.
- The 2+2+2 results contain five matching records in which `z`, `K`, and `M` all participate in the three pair constraints.
- The 2+2 results add nine matching records in which `z`, `K`, and `M` all participate in the two pair constraints. These are not exact reproductions of the candidates from the four-symbol or 3+2 experiments.

The frequency-product proxy is the product of the separate first-name and surname occurrence counts. It is a ranking aid, not a measured joint probability or evidence that a complete name occurred in the underlying population.

These are pattern matches generated by the stated merge and substitution constraints. They should be treated as candidate-generating results, not as identification of the Zodiac cipher's plaintext or proof of a connection to the case.

## 8. Working hypotheses and further tests

The observations suggest several tests, rather than a definitive interpretation:

1. Compare the four-block partition with alternative partitions of the 13-position sequence.
2. Examine whether the shared `1110` pattern and its subpatterns (`110` and `10`) remain meaningful when aligned by block position.
3. Compare repeated-symbol connections with binary-pattern connections.
4. Treat `z`, `K`, and `M` as independent variables and examine their relative positions with respect to `0`.
5. Check whether similar pair structures occur elsewhere in the Z13 sequence.
6. Apply `P(3) = P(5) = P(7)` as an explicit filter during candidate generation. Record how much the candidate space is reduced.
7. Test the constraint prospectively against broader candidate sets, alternative partitions, and suitable control or null models.
8. Compare these structural features with corresponding block and connection structures in Z32.

## 9. Conclusion

This revisit identifies several related structural observations:

- The 13-position sequence admits a `3 + 4 + 4 + 2` partition in which the two middle blocks share the bookkeeping output `1110`.
- Repeated symbols connect the blocks, with Block 3 acting as a central node in the preliminary graph.
- Combining the middle blocks into four two-symbol pairs produces the alternating pattern `11 → 10 → 11 → 10`.
- P1, P2, and P3 form a closed triangular cycle, P1 ↔ P2 ↔ P3 ↔ P1, because each pair shares the repeated symbol `0` with the other two.
- The first three pairs associate distinct symbols `z`, `K`, and `M` with the repeated symbol `0`.
- The resulting working constraint `P(3) = P(5) = P(7)` is satisfied by `GENEVEVE VINGE` among the three previously compared candidates.
- The broader merge-dataset filter produces 20 candidate records across the 4-symbol, 2+2+2, 3+2, and 2+2 analyses: one from the 4-symbol merge, five from the 2+2+2 merge, five from the 3+2 merge, and nine from the 2+2 merge.

Together, these findings provide a structured basis for further investigation. They do not establish that the original cipher uses a binary mechanism, that `z`, `K`, and `M` are cryptographic keys, or that any listed name is the plaintext solution. The candidate correspondence is not independent confirmation and requires prospective testing.

## References

- [Issue #6: Revisiting Z13 Research Through the Z32 Analysis Approach](https://github.com/gnh1201/z13_cipher_decrypt/issues/6)
- [Four-block structure follow-up](https://github.com/gnh1201/z13_cipher_decrypt/issues/6#issuecomment-8303172050)
- [Grouped two-symbol pair analysis](https://github.com/gnh1201/z13_cipher_decrypt/issues/6#issuecomment-8303941552)
- [z, K, and M structural-role hypothesis](https://github.com/gnh1201/z13_cipher_decrypt/issues/6#issuecomment-8303994724)
- [Constraint comparison against earlier candidates](https://github.com/gnh1201/z13_cipher_decrypt/issues/6#issuecomment-8304077350)
- [Candidate matches involving z, K, and M](https://github.com/gnh1201/z13_cipher_decrypt/issues/6#issuecomment-8304312604)
