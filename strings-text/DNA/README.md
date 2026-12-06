# DNA — DNA Translation (SPOJ)

<https://www.spoj.com/problems/DNA/>

## Problem

A DNA strand is a string of letters A, C, G, and T. The input gives one DNA strand per line and the output is the protein that strand encodes, if any, or `*** No translatable DNA found ***`. The input stops at a line containing a single `*`.

The given strand could be either the coding strand or its complement, and could appear in forward or reverse order. The cell reads a messenger RNA copy of the coding strand in groups of three bases, starting at the first occurrence of `AUG` (the start codon) and stopping at the next stop codon (UAA, UAG, or UGA). Each triplet between the start and the stop maps to one amino acid through the standard genetic code. The start codon itself only marks where to begin; translation produces the protein from the codon that follows the start.

| Item | Bound |
|---|---|
| Input line length | at most 255 characters |
| Characters per line | A, C, G, T only |
| Termination | a single `*` on its own line |
| Judge limit | 1000 ms |

The input is tiny — 255 chars per line — so the work is in the biology logic, not the algorithm.

The sample case:

```
ATACTCGTAATTCACTCC
CACCTGTACACAGAGGTAACTTAG
TTAATACGACATAATTAT
GCCTTGATATGGAGAACTCATTAGATA
AAGTGTATGTTGAATTATATAAAACGGGCATGA
ATGATGATGGCTTGA
*
```

```
Ser-Ile-Lys
Cys-Leu-His
Ser-Tyr
*** No translatable DNA found ***
Leu-Asn-Tyr-Ile-Lys-Arg-Ala
Met-Met-Ala
```

## Idea

A DNA strand can appear in four orientations. The algorithm tries each one, converts it to messenger RNA by replacing T with U, looks for the first AUG, reads codons three at a time from the base after the AUG, and assembles the amino acid string until a stop codon ends the chain.

Trying the four orientations and checking each one for a valid open reading frame is fast because the input is short. The genetic code maps 64 RNA triplets to 20 amino acids and three stops, so the translation step is a flat lookup.

Checking every orientation instead of guessing which one the problem picked saves the biochem knowledge and keeps the code simple.

## Why It Works

1. The coding strand and its three variants (reverse, complement, reverse complement) cover all four ways the input could appear. One of them will contain the true coding strand in 5'→3' direction.
2. The first AUG in a messenger RNA is where translation starts. Every base after it, read three at a time, specifies an amino acid until a stop codon appears.
3. A start codon that only marks the start (no amino acid of its own) keeps the protein sequence consistent across all four strand orientations.
4. If none of the four orientations contains an AUG followed by a stop in the same reading frame, no valid protein exists.

The four strand orientations and the one-letter codes for A and T:

| Term | Meaning |
|---|---|
| primary forward | input is the coding strand as written |
| primary reverse | input is the coding strand written backward |
| complement forward | input is the complementary strand as written |
| complement reverse | input is the complementary strand written backward |
| A ↔ T | base pair partners |
| C ↔ G | base pair partners |

A script traced the first sample strand through all four orientations:

```
input:          ATACTCGTAATTCACTCC
primary fwd:    AUACUCGUAAUUCACUCC    no AUG
primary rev:    CCUCACUUAAUGCUCAUA    AUG at pos 9, no stop
comp rev:       GGAGUGAAUUACGAGUAU    no AUG
comp fwd:       UAUGAGCAUUAAGUGAGG    AUG at pos 1, start at 4
                                        AGC=Ser AUU=Ile AAG=Lys
                                        UGA=STOP
result:         Ser-Ile-Lys
```

Only one orientation gives a valid reading frame.

## Code

**Genetic code.** A character-by-character decision tree tests the first two bases, then the third, to return the three-letter abbreviation or NULL for a stop codon.

```c
static const char *codon_lookup(const char codon[4])
{
    if (codon[0] == 'U' && codon[1] == 'U') {
        if (codon[2] == 'U' || codon[2] == 'C') return "Phe";
        return "Leu";
    }
    if (codon[0] == 'U' && codon[1] == 'C') return "Ser";
    if (codon[0] == 'U' && codon[1] == 'A') {
        if (codon[2] == 'U' || codon[2] == 'C') return "Tyr";
        return NULL;
    }
    if (codon[0] == 'U' && codon[1] == 'G') {
        if (codon[2] == 'U' || codon[2] == 'C') return "Cys";
        if (codon[2] == 'A') return NULL;
        return "Trp";
    }
    if (codon[0] == 'C' && codon[1] == 'U') return "Leu";
    if (codon[0] == 'C' && codon[1] == 'C') return "Pro";
    if (codon[0] == 'C' && codon[1] == 'A') {
        if (codon[2] == 'U' || codon[2] == 'C') return "His";
        return "Gln";
    }
    if (codon[0] == 'C' && codon[1] == 'G') return "Arg";
    if (codon[0] == 'A' && codon[1] == 'U') {
        if (codon[2] == 'G') return "Met";
        return "Ile";
    }
    if (codon[0] == 'A' && codon[1] == 'C') return "Thr";
    if (codon[0] == 'A' && codon[1] == 'A') {
        if (codon[2] == 'U' || codon[2] == 'C') return "Asn";
        return "Lys";
    }
    if (codon[0] == 'A' && codon[1] == 'G') {
        if (codon[2] == 'U' || codon[2] == 'C') return "Ser";
        return "Arg";
    }
    if (codon[0] == 'G' && codon[1] == 'U') return "Val";
    if (codon[0] == 'G' && codon[1] == 'C') return "Ala";
    if (codon[0] == 'G' && codon[1] == 'A') {
        if (codon[2] == 'U' || codon[2] == 'C') return "Asp";
        return "Glu";
    }
    if (codon[0] == 'G' && codon[1] == 'G') return "Gly";
    return NULL;
}
```

A separate inline function checks the three stop-codon patterns. The tree costs one or two conditionals per lookup, no hash or table walk.

**Translation of one mRNA.** Find AUG, skip it, walk three at a time until a stop or the end.

```c
static int translate_rna(const char *rna, int len, char *protein)
{
    const char *p = strstr(rna, "AUG");
    if (!p) return 0;
    int start = (int)(p - rna) + 3;
    protein[0] = 0;
    int prolen = 0;
    int found_stop = 0;
    for (int pos = start; pos + 3 <= len; pos += 3) {
        char codon[4];
        codon[0] = rna[pos];
        codon[1] = rna[pos + 1];
        codon[2] = rna[pos + 2];
        codon[3] = 0;
        if (is_stop(codon)) { found_stop = 1; break; }
        const char *aa = codon_lookup(codon);
        if (!aa) return 0;
        if (prolen > 0) { protein[prolen] = '-'; prolen++; }
        int aalen = (int)strlen(aa);
        memcpy(protein + prolen, aa, aalen);
        prolen += aalen;
        protein[prolen] = 0;
    }
    return found_stop && prolen > 0;
}
```

`found_stop` catches the case where the mRNA runs out without a stop codon — that would mean a truncated gene, not a valid protein.

**Four-strand dispatch.** Each interpretation gets its own buffer; the first one that reports success wins.

```c
static int try_translate(const char *dna, int len, char *protein)
{
    char buf1[MAX_LINE];
    char buf2[MAX_LINE];

    to_rna(dna, buf1, len);
    if (translate_rna(buf1, len, protein)) return 1;

    reverse_str(dna, buf1, len);
    to_rna(buf1, buf2, len);
    if (translate_rna(buf2, len, protein)) return 1;

    reverse_str(dna, buf1, len);
    complement_str(buf1, buf2, len);
    to_rna(buf2, buf1, len);
    if (translate_rna(buf1, len, protein)) return 1;

    complement_str(dna, buf1, len);
    to_rna(buf1, buf2, len);
    if (translate_rna(buf2, len, protein)) return 1;

    return 0;
}
```

`to_rna`, `reverse_str`, and `complement_str` are each a single loop — no library overhead, no allocation.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read input | O(L) | O(L) where L is the length of one line |
| For each line: 4 conversions | O(L) each | two buffer copies of size L |
| Find AUG | O(L) | one integer |
| Translate codons | O(K) where K is the number of codons | one protein output buffer (at most 85 amino acids) |
| Output | O(K) | one line |

Total time per line is linear in its length. A 255-character line runs in microseconds.

| Measure | Value |
|---|---|
| Time per line | O(L + K) |
| Space per line | O(L) |
| Input lines | arbitrary, terminated by `*` |
| Protein length | at most ((L − 3) / 3) amino acids |