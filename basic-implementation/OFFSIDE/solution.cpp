#include <cstdio>

int main() {
    while (true) {
        int attackers;
        int defenders;
        if (scanf("%d %d", &attackers, &defenders) != 2) {
            return 0;
        }
        if (attackers == 0 && defenders == 0) {
            break;
        }
        int nearest_attacker = 1000001;
        for (int i = 0; i < attackers; ++i) {
            int distance;
            if (scanf("%d", &distance) != 1) {
                return 0;
            }
            if (distance < nearest_attacker) {
                nearest_attacker = distance;
            }
        }
        int last = 1000001;
        int second_last = 1000001;
        for (int i = 0; i < defenders; ++i) {
            int distance;
            if (scanf("%d", &distance) != 1) {
                return 0;
            }
            if (distance < last) {
                second_last = last;
                last = distance;
            } else if (distance < second_last) {
                second_last = distance;
            }
        }
        printf("%s\n", nearest_attacker < second_last ? "Y" : "N");
    }
    return 0;
}
