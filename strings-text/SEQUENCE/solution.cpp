#include <cstdio>
#include <cctype>
#include <algorithm>
#include <vector>
#include <string>
#include <unordered_map>
using namespace std;

static const int POW26[5] = {1, 26, 676, 17576, 456976};

int main() {
    string input;
    int ch;
    while ((ch = getchar()) != EOF) input.push_back((char)ch);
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