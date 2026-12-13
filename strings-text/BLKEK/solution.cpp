#include <cstdio>

int main() {
  int messageCount;
  if (std::scanf("%d", &messageCount) != 1) return 0;
  for (int index = 0; index < messageCount; index++) {
    char message[2005];
    if (std::scanf("%2004s", message) != 1) return 0;
    long long singles = 0;
    long long pairs = 0;
    long long triples = 0;
    for (const char* letter = message; *letter != '\0'; letter++) {
      if (*letter == 'K') {
        triples += pairs;
        singles += 1;
      } else if (*letter == 'E') {
        pairs += singles;
      }
    }
    std::printf("%lld\n", triples);
  }
  return 0;
}
