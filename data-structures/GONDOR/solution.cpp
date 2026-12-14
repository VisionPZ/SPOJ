#include <cmath>
#include <cstdio>
#include <queue>
#include <utility>
#include <vector>

int main() {
    int n;
    if (scanf("%d", &n) != 1) return 0;
    std::vector<double> x(n), y(n);
    std::vector<int> arrows(n);
    std::vector<std::vector<int>> order(n);
    for (int i = 0; i < n; ++i) {
        int px, py, s;
        if (scanf("%d %d %d", &px, &py, &s) != 3) return 1;
        x[i] = px;
        y[i] = py;
        arrows[i] = s;
        order[i].resize(n - 1);
        for (int j = 0; j < n - 1; ++j) {
            if (scanf("%d", &order[i][j]) != 1) return 1;
            --order[i][j];
        }
    }
    std::vector<char> lit(n, 0);
    std::vector<double> when(n, 0.0);
    typedef std::pair<double, int> Event;
    std::priority_queue<Event, std::vector<Event>, std::greater<Event>> pending;
    lit[0] = 1;
    for (int j = 0; j < n - 1 && arrows[0] > 0; ++j) {
        int v = order[0][j];
        if (lit[v]) continue;
        double dx = x[0] - x[v];
        double dy = y[0] - y[v];
        pending.push(Event(std::sqrt(dx * dx + dy * dy), v));
        --arrows[0];
    }
    while (!pending.empty()) {
        Event event = pending.top();
        pending.pop();
        int v = event.second;
        if (lit[v]) continue;
        lit[v] = 1;
        when[v] = event.first;
        for (int j = 0; j < n - 1 && arrows[v] > 0; ++j) {
            int w = order[v][j];
            if (lit[w]) continue;
            double dx = x[v] - x[w];
            double dy = y[v] - y[w];
            pending.push(Event(event.first + std::sqrt(dx * dx + dy * dy), w));
            --arrows[v];
        }
    }
    for (int i = 0; i < n; ++i) {
        printf("%.6f\n", when[i]);
    }
    return 0;
}
