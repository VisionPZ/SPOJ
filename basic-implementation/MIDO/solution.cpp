#include <algorithm>
#include <cstdio>

struct Event {
    int team;
    int second;
};

int main() {
    int n = 0;
    if (std::scanf("%d", &n) != 1 || n < 1 || n > 100) {
        return 0;
    }
    Event events[100];
    for (int i = 0; i < n; ++i) {
        int minutes = 0;
        int seconds = 0;
        if (std::scanf("%d %d:%d", &events[i].team, &minutes, &seconds) != 3) {
            return 0;
        }
        events[i].second = minutes * 60 + seconds;
    }
    std::sort(events, events + n, [](const Event &a, const Event &b) {
        return a.second < b.second;
    });
    int goals[3] = {0, 0, 0};
    int lead[3] = {0, 0, 0};
    int leader = 0;
    int previous = 0;
    for (int i = 0; i < n; ++i) {
        if (leader != 0) {
            lead[leader] += events[i].second - previous;
        }
        previous = events[i].second;
        ++goals[events[i].team];
        if (goals[1] > goals[2]) {
            leader = 1;
        } else if (goals[2] > goals[1]) {
            leader = 2;
        } else {
            leader = 0;
        }
    }
    if (leader != 0) {
        lead[leader] += 48 * 60 - previous;
    }
    std::printf("%02d:%02d\n", lead[1] / 60, lead[1] % 60);
    std::printf("%02d:%02d\n", lead[2] / 60, lead[2] % 60);
    return 0;
}
