#include <cstdio>

int main() {
    int groups = 0, teams = 0, advancing = 0, direct = 0;
    while (std::scanf("%d %d %d %d", &groups, &teams, &advancing, &direct) == 4) {
        if (groups == -1 && teams == -1 && advancing == -1 && direct == -1) {
            break;
        }
        long long group_games =
            static_cast<long long>(groups) * teams * (teams - 1) / 2;
        long long knockout_teams =
            static_cast<long long>(groups) * advancing + direct;
        long long stage = 1;
        while (stage < knockout_teams) {
            stage <<= 1;
        }
        long long added = stage - knockout_teams;
        long long games = group_games + stage - 1;
        std::printf("%d*%d/%d+%d=%lld+%lld\n", groups, advancing, teams, direct,
                    games, added);
    }
    return 0;
}
