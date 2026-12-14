#include <cstdio>
#include <cstring>
#include <functional>
#include <queue>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

static const long long INF = (1LL << 60);

using Graph = std::vector<std::vector<std::pair<int, int>>>;

static std::vector<long long> dijkstra(const Graph& graph, int source) {
  std::vector<long long> distance(graph.size(), INF);
  using State = std::pair<long long, int>;
  std::priority_queue<State, std::vector<State>, std::greater<State>> pending;
  distance[source] = 0;
  pending.push(State(0, source));
  while (!pending.empty()) {
    State current = pending.top();
    pending.pop();
    if (current.first != distance[current.second]) {
      continue;
    }
    for (const std::pair<int, int>& edge : graph[current.second]) {
      long long candidate = current.first + edge.second;
      if (candidate < distance[edge.first]) {
        distance[edge.first] = candidate;
        pending.push(State(candidate, edge.first));
      }
    }
  }
  return distance;
}

static int weightOf(const char* arrow) {
  int weight = 0;
  for (const char* cursor = arrow; *cursor != '\0'; ++cursor) {
    if (*cursor >= '0' && *cursor <= '9') {
      weight = weight * 10 + (*cursor - '0');
    }
  }
  return weight;
}

int main() {
  int locationCount = 0;
  int carCount = 0;
  int roadCount = 0;
  int caseIndex = 0;
  char firstName[64];
  char arrow[64];
  char secondName[64];
  while (std::scanf("%d %d %d", &locationCount, &carCount, &roadCount) == 3) {
    if (locationCount == 0 && carCount == 0 && roadCount == 0) {
      break;
    }
    std::unordered_map<std::string, int> ids;
    auto getId = [&ids](const char* name) {
      std::string key(name);
      auto found = ids.find(key);
      if (found != ids.end()) {
        return found->second;
      }
      int next = static_cast<int>(ids.size());
      ids.emplace(key, next);
      return next;
    };
    std::vector<int> places;
    places.reserve(static_cast<std::size_t>(carCount) + 1);
    for (int index = 0; index <= carCount; ++index) {
      if (std::scanf("%63s", firstName) != 1) {
        return 0;
      }
      places.push_back(getId(firstName));
    }
    Graph forward(ids.size());
    Graph backward(ids.size());
    for (int index = 0; index < roadCount; ++index) {
      if (std::scanf("%63s %63s %63s", firstName, arrow, secondName) != 3) {
        return 0;
      }
      int first = getId(firstName);
      int second = getId(secondName);
      if (static_cast<int>(forward.size()) <= first) {
        forward.resize(static_cast<std::size_t>(first) + 1);
        backward.resize(static_cast<std::size_t>(first) + 1);
      }
      if (static_cast<int>(forward.size()) <= second) {
        forward.resize(static_cast<std::size_t>(second) + 1);
        backward.resize(static_cast<std::size_t>(second) + 1);
      }
      int weight = weightOf(arrow);
      bool hasLeft = arrow[0] == '<';
      bool hasRight = arrow[std::strlen(arrow) - 1] == '>';
      if (hasLeft && hasRight) {
        forward[first].push_back(std::make_pair(second, weight));
        backward[second].push_back(std::make_pair(first, weight));
        forward[second].push_back(std::make_pair(first, weight));
        backward[first].push_back(std::make_pair(second, weight));
      } else if (hasLeft) {
        forward[second].push_back(std::make_pair(first, weight));
        backward[first].push_back(std::make_pair(second, weight));
      } else {
        forward[first].push_back(std::make_pair(second, weight));
        backward[second].push_back(std::make_pair(first, weight));
      }
    }
    std::vector<long long> fromGarage = dijkstra(forward, places[0]);
    std::vector<long long> toGarage = dijkstra(backward, places[0]);
    long long total = 0;
    for (int index = 1; index <= carCount; ++index) {
      int place = places[static_cast<std::size_t>(index)];
      if (fromGarage[place] < INF) {
        total += fromGarage[place];
      }
      if (toGarage[place] < INF) {
        total += toGarage[place];
      }
    }
    std::printf("%d. %lld\n", ++caseIndex, total);
  }
  return 0;
}
