#include <cstdio>

static const int DR[4] = {-1, 0, 1, 0};
static const int DC[4] = {0, 1, 0, -1};

static int maskOf(char c) {
    if (c == '|') return 5;
    if (c == '-') return 10;
    if (c == '+') return 15;
    if (c == '1') return 6;
    if (c == '2') return 3;
    if (c == '3') return 9;
    if (c == '4') return 12;
    return 0;
}

static int R, C;
static char grid[26][27];
static int used[26][26];

struct End {
    int r, c, dir;
};

static bool firstBlock(int r, int c, int &dir) {
    int found = -1;
    for (int d = 0; d < 4; d++) {
        int nr = r + DR[d], nc = c + DC[d];
        if (nr < 0 || nr >= R || nc < 0 || nc >= C) continue;
        if (maskOf(grid[nr][nc]) != 0) {
            if (found >= 0) return false;
            found = d;
        }
    }
    if (found < 0) return false;
    dir = found;
    return true;
}

static bool trace(int sr, int sc, End &end) {
    int dir;
    if (!firstBlock(sr, sc, dir)) return false;
    int r = sr + DR[dir], c = sc + DC[dir];
    int entry = dir ^ 2;
    for (int step = 0; step <= 4 * R * C; step++) {
        int mask = maskOf(grid[r][c]);
        if (!(mask & (1 << entry))) return false;
        int exit;
        if (mask == 15) {
            exit = entry ^ 2;
        } else {
            int other = mask & ~(1 << entry);
            if (other == 0 || (other & (other - 1)) != 0) return false;
            exit = 0;
            while (!(other & (1 << exit))) exit++;
        }
        int nr = r + DR[exit], nc = c + DC[exit];
        if (nr < 0 || nr >= R || nc < 0 || nc >= C) return false;
        if (grid[nr][nc] == 'M' || grid[nr][nc] == 'Z') return false;
        if (maskOf(grid[nr][nc]) == 0) {
            end.r = nr;
            end.c = nc;
            end.dir = exit;
            return true;
        }
        r = nr;
        c = nc;
        entry = exit ^ 2;
    }
    return false;
}

static bool completes(int mr, int mc, int zr, int zc) {
    int total = 0;
    for (int i = 0; i < R; i++)
        for (int j = 0; j < C; j++)
            total += __builtin_popcount(maskOf(grid[i][j]));
    for (int i = 0; i < R; i++)
        for (int j = 0; j < C; j++) used[i][j] = 0;
    int dir;
    if (!firstBlock(mr, mc, dir)) return false;
    int r = mr + DR[dir], c = mc + DC[dir];
    int entry = dir ^ 2;
    int count = 0;
    for (int step = 0; step <= 4 * R * C; step++) {
        int mask = maskOf(grid[r][c]);
        if (!(mask & (1 << entry))) return false;
        if (used[r][c] & (1 << entry)) return false;
        used[r][c] |= 1 << entry;
        count++;
        int exit;
        if (mask == 15) {
            exit = entry ^ 2;
        } else {
            int other = mask & ~(1 << entry);
            if (other == 0 || (other & (other - 1)) != 0) return false;
            exit = 0;
            while (!(other & (1 << exit))) exit++;
        }
        if (used[r][c] & (1 << exit)) return false;
        used[r][c] |= 1 << exit;
        count++;
        int nr = r + DR[exit], nc = c + DC[exit];
        if (nr < 0 || nr >= R || nc < 0 || nc >= C) return false;
        if (nr == zr && nc == zc) return count == total;
        if (maskOf(grid[nr][nc]) == 0) return false;
        r = nr;
        c = nc;
        entry = exit ^ 2;
    }
    return false;
}

int main() {
    if (scanf("%d %d", &R, &C) != 2) return 1;
    for (int i = 0; i < R; i++) {
        if (scanf("%26s", grid[i]) != 1) return 1;
    }
    int mr = -1, mc = -1, zr = -1, zc = -1;
    for (int i = 0; i < R; i++) {
        for (int j = 0; j < C; j++) {
            if (grid[i][j] == 'M') {
                mr = i;
                mc = j;
            }
            if (grid[i][j] == 'Z') {
                zr = i;
                zc = j;
            }
        }
    }
    if (mr < 0 || zr < 0) return 1;
    End a = {0, 0, 0}, b = {0, 0, 0};
    if (!trace(mr, mc, a)) return 1;
    if (!trace(zr, zc, b)) return 1;
    if (a.r != b.r || a.c != b.c) return 1;
    int pr = a.r, pc = a.c;
    if (grid[pr][pc] != '.') return 1;
    for (int t = 0; t < 7; t++) {
        char type = "|-+1234"[t];
        grid[pr][pc] = type;
        if (completes(mr, mc, zr, zc)) {
            printf("%d %d %c\n", pr + 1, pc + 1, type);
            break;
        }
    }
    return 0;
}
