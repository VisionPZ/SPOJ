# SEQUENCE — Letter Sequence Analysis (SPOJ)

<https://www.spoj.com/problems/SEQUENCE/>

## Problem

Read a text of unspecified length. Extract every contiguous block of alphabetic letters. For each block, count how often each letter sequence of length one through five appears inside it. Sequences never cross a space or punctuation. Report the five most frequent frequencies per length. When multiple sequences share a frequency, list them in upper case, alphabetically, inside parentheses.

| Input | Up to tens of kilobytes of arbitrary ASCII text (any character). |
|---|---|
| Output | Five `Analysis for Letter Sequences of Length N` sections with a dash separator, one blank line between sections, and for each of the top five frequencies a `Frequency = N, Sequence(s) = (A,B,...)` line. |
| Constraints | Text length is unspecified. Only A–Z and a–z are alphabetic; all other characters break blocks. Case is folded to upper. |
| Time / Memory / Source | Typical SPOJ limits. |
| Language | C++11. |

### Sample 1

Input:

```
Peter Piper Picks Pickles!
```

Output:

```
Analysis for Letter Sequences of Length 1
-----------------------------------------
Frequency = 5, Sequence(s) = (P)
Frequency = 4, Sequence(s) = (E)
Frequency = 3, Sequence(s) = (I)
Frequency = 2, Sequence(s) = (C,K,R,S)
Frequency = 1, Sequence(s) = (L,T)

Analysis for Letter Sequences of Length 2
-----------------------------------------
Frequency = 3, Sequence(s) = (PI)
Frequency = 2, Sequence(s) = (CK,ER,IC,PE)
Frequency = 1, Sequence(s) = (ES,ET,IP,KL,KS,LE,TE)

Analysis for Letter Sequences of Length 3
-----------------------------------------
Frequency = 2, Sequence(s) = (ICK,PIC)
Frequency = 1, Sequence(s) = (CKL,CKS,ETE,IPE,KLE,LES,PER,PET,PIP,TER)

Analysis for Letter Sequences of Length 4
-----------------------------------------
Frequency = 2, Sequence(s) = (PICK)
Frequency = 1, Sequence(s) = (CKLE,ETER,ICKL,ICKS,IPER,KLES,PETE,PIPE)

Analysis for Letter Sequences of Length 5
-----------------------------------------
Frequency = 1, Sequence(s) = (CKLES,ICKLE,PETER,PICKL,PICKS,PIPER)
```

### Sample 2

Output for the first three paragraphs matches the SPOJ page. Length 1: E=201, T=112, S=96, R=90, N=84. Length 2: TH=37, EN=33, HE=27, RE=24, NC=23. Length 3: THE=24, ENC/EQU/QUE/UEN=21. Length 4: EQUE/QUEN=21, UENC=20. Length 5: EQUEN=21, QUENC=20.

## Idea

Slide a window of length one through five over each uninterrupted run of letters. Increment a counter for every substring that appears, then sort by count descending. For ties, sort alphabetically. Non-alpha characters like spaces delimit the runs, so a pair like `RP` that would cross from `PETER` into `PIPER` never forms. The set of substrings stays limited to those inside English words. The hash-map approach runs in O(N) time, where N is the total number of letters.

## Why It Works

1. The problem defines a "contiguous sequence of alphabetic characters" as a maximal run of A–Z or a–z — any other character stops it.
2. A substring of length L that straddles two runs (across a space, a comma, etc.) does not appear in the input, so counting it would be wrong.
3. Encoding each substring as a base‑26 integer (A=0 … Z=25) turns comparisons into integer lookups. The window slides in O(1) by dropping the highest digit and shifting in the next.
4. Grouping by frequency and sorting descending gives the five largest groups; ties within a group sort alphabetically, which is the natural string order for uppercase letters.

**Worked example (length 2 on "Peter Piper Picks Pickles!").**

| Block | Substrings |
|---|---|
| PETER | PE, ET, TE, ER |
| PIPER | PI, IP, PE, ER |
| PICKS | PI, IC, CK, KS |
| PICKLES | PI, IC, CK, KL, LE, ES |

Counts: PI 3, PE 2, ER 2, CK 2, IC 2, ET 1, TE 1, IP 1, KS 1, KL 1, LE 1, ES 1.  
Top frequency group: 3 → (PI). Next: 2 → (CK,ER,IC,PE) alphabetically. Next: 1 → (ES,ET,IP,KL,KS,LE,TE). No crossing `RP` or `SP` appears because those straddle a space.

## Code

```cpp
#include <cstdio>
#include <cctype>
#include <algorithm>
#include <vector>
#include <string>
#include <unordered_map>
using namespace std;

static const int POW26[5] = {1, 26, 676, 17576, 456976};
```

Powers of 26 for sliding-window arithmetic. `POW26[length - 1]` gives the value of the most-significant digit for length `L`.

```cpp
int main() {
    string input;
    int ch;
    while ((ch = getchar()) != EOF) input.push_back((char)ch);
```

Read the entire stdin into one buffer — one system call per character through `getchar` is buffered internally.

```cpp
    int n = (int)input.size();
    for (int length = 1; length <= 5; length++) {
        if (length > 1) putchar('\n');
        unordered_map<int, int> counter;
        int pow = POW26[length - 1];
        int pos = 0;
        while (pos < n) {
            while (pos < n && !isalpha((unsigned char)input[pos])) pos++;
            if (pos >= n) break;
            int blockStart = pos;
            while (pos < n && isalpha((unsigned char)input[pos])) pos++;
```

Skip non-alpha characters to reach the start of a block, then advance `pos` to the end of that block.

```cpp
            int blockLen = pos - blockStart;
            if (blockLen >= length) {
                int code = 0;
                for (int i = 0; i < length; i++)
                    code = code * 26 + (toupper((unsigned char)input[blockStart + i]) - 'A');
                counter[code]++;
                for (int i = blockStart + length; i < pos; i++) {
                    code = (code % pow) * 26 + (toupper((unsigned char)input[i]) - 'A');
                    counter[code]++;
                }
            }
        }
```

Only blocks at least `length` long contribute. The first substring is built digit by digit; each subsequent one slides by discarding the high digit (`code % pow`) and shifting in the next letter.

```cpp
        unordered_map<int, vector<int> > groups;
        for (auto &entry : counter) groups[entry.second].push_back(entry.first);
        for (auto &g : groups) sort(g.second.begin(), g.second.end());
        vector<pair<int, vector<int> > > sorted;
        sorted.reserve(groups.size());
        for (auto &g : groups) sorted.push_back(move(g));
        sort(sorted.begin(), sorted.end(),
             [](const pair<int, vector<int> > &a, const pair<int, vector<int> > &b) {
                 return a.first > b.first;
             });
```

Invert the map: frequency → list of encoded substrings. Sort each list alphabetically (the encoded ints sort the same as the strings), then sort frequencies descending.

```cpp
        printf("Analysis for Letter Sequences of Length %d\n", length);
        printf("-----------------------------------------\n");
        int limit = min(5, (int)sorted.size());
        for (int fi = 0; fi < limit; fi++) {
            printf("Frequency = %d, Sequence(s) = (", sorted[fi].first);
            for (size_t si = 0; si < sorted[fi].second.size(); si++) {
                if (si > 0) putchar(',');
                int val = sorted[fi].second[si];
                char seq[6];
                for (int k = length - 1; k >= 0; k--) {
                    seq[k] = (char)('A' + (val % 26));
                    val /= 26;
                }
                seq[length] = 0;
                printf("%s", seq);
            }
            printf(")\n");
        }
    }
    return 0;
}
```

Decode each integer back to a string by extracting digits in base 26 (least-significant first, reversed into the buffer), then print the line.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Scanning input blocks, sliding window | O(N) | O(N) for the input buffer |
| Counting substrings (hash map) | O(N) expected | O(U) where U is unique substrings |
| Grouping and sorting frequencies | O(U log U) | O(U) |

**Total time:** O(N + U log U).  
**Total space:** O(N + U).  

N is the number of input characters (including non-alpha). U is the number of distinct substrings of length ≤5 inside any single word. For English text, U is far smaller than 26⁵ ≈ 12 million.