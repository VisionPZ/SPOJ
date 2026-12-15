#include <cstdio>
#include <string>

static const int MAXN = 100000;
static const int MAXS = 2 * MAXN + 5;

static int len_[MAXS];
static int link_[MAXS];
static int next_[MAXS * 10];
static int size_ = 1;
static int last_ = 0;

static void extend(int c) {
    int cur = size_++;
    len_[cur] = len_[last_] + 1;
    int p = last_;
    while (p != -1 && next_[p * 10 + c] == 0) {
        next_[p * 10 + c] = cur;
        p = link_[p];
    }
    if (p == -1) {
        link_[cur] = 0;
    } else {
        int q = next_[p * 10 + c];
        if (len_[p] + 1 == len_[q]) {
            link_[cur] = q;
        } else {
            int clone = size_++;
            len_[clone] = len_[p] + 1;
            link_[clone] = link_[q];
            for (int d = 0; d < 10; ++d) {
                next_[clone * 10 + d] = next_[q * 10 + d];
            }
            while (p != -1 && next_[p * 10 + c] == q) {
                next_[p * 10 + c] = clone;
                p = link_[p];
            }
            link_[q] = clone;
            link_[cur] = clone;
        }
    }
    last_ = cur;
}

static bool occurs(long long value) {
    std::string digits = std::to_string(value);
    int state = 0;
    for (char ch : digits) {
        int d = ch - '0';
        state = next_[state * 10 + d];
        if (state == 0) {
            return false;
        }
    }
    return true;
}

int main() {
    static char text[MAXN + 5];
    if (std::scanf("%100000s", text) != 1) {
        std::printf("0\n");
        return 0;
    }
    link_[0] = -1;
    for (int i = 0; text[i] != '\0'; ++i) {
        extend(text[i] - '0');
    }
    long long answer = 0;
    while (occurs(answer)) {
        ++answer;
    }
    std::printf("%lld\n", answer);
    return 0;
}
