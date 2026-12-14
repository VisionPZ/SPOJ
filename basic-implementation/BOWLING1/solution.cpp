#include <cstdio>

static bool readInt(int &value) {
    return scanf("%d", &value) == 1;
}

int main() {
    int t;
    if (!readInt(t)) return 0;
    while (t-- > 0) {
        int rolls[21];
        int n = 0;
        bool ok = true;
        for (int frame = 0; frame < 10 && ok; ++frame) {
            int first;
            ok = readInt(first);
            if (!ok) break;
            rolls[n++] = first;
            if (frame < 9) {
                if (first != 10) {
                    int second;
                    ok = readInt(second);
                    if (ok) rolls[n++] = second;
                }
            } else if (first == 10) {
                int bonus1, bonus2;
                ok = readInt(bonus1) && readInt(bonus2);
                if (ok) {
                    rolls[n++] = bonus1;
                    rolls[n++] = bonus2;
                }
            } else {
                int second;
                ok = readInt(second);
                if (!ok) break;
                rolls[n++] = second;
                if (first + second == 10) {
                    int bonus;
                    ok = readInt(bonus);
                    if (ok) rolls[n++] = bonus;
                }
            }
        }
        if (!ok) return 0;
        int score = 0;
        int pos = 0;
        for (int frame = 0; frame < 9; ++frame) {
            if (rolls[pos] == 10) {
                score += 10 + rolls[pos + 1] + rolls[pos + 2];
                pos += 1;
            } else if (rolls[pos] + rolls[pos + 1] == 10) {
                score += 10 + rolls[pos + 2];
                pos += 2;
            } else {
                score += rolls[pos] + rolls[pos + 1];
                pos += 2;
            }
        }
        while (pos < n) score += rolls[pos++];
        printf("%d\n", score);
    }
    return 0;
}
