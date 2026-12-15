#include <cstdio>
#include <vector>

struct Node {
  int child[26];
  int fromFirst;
  int fromSecond;
};

int main() {
  int players;
  while (std::scanf("%d", &players) == 1 && players != -1) {
    std::vector<Node> trie(1);
    for (int slot = 0; slot < 26; slot++) trie[0].child[slot] = -1;
    trie[0].fromFirst = 0;
    trie[0].fromSecond = 0;
    char surname[128];
    for (int team = 0; team < 2; team++) {
      for (int player = 0; player < players; player++) {
        if (std::scanf("%127s", surname) != 1) return 0;
        int node = 0;
        for (int position = 0; surname[position] != '\0'; position++) {
          int letter = surname[position] - 'A';
          if (trie[node].child[letter] == -1) {
            Node fresh;
            for (int slot = 0; slot < 26; slot++) fresh.child[slot] = -1;
            fresh.fromFirst = 0;
            fresh.fromSecond = 0;
            trie[node].child[letter] = static_cast<int>(trie.size());
            trie.push_back(fresh);
          }
          node = trie[node].child[letter];
          if (team == 0) {
            trie[node].fromFirst++;
          } else {
            trie[node].fromSecond++;
          }
        }
      }
    }
    long long total = 0;
    for (std::size_t node = 1; node < trie.size(); node++) {
      total += trie[node].fromFirst < trie[node].fromSecond
                   ? trie[node].fromFirst
                   : trie[node].fromSecond;
    }
    std::printf("%lld\n", total);
  }
  return 0;
}
