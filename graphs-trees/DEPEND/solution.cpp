#include <algorithm>
#include <cstdio>
#include <iostream>
#include <queue>
#include <sstream>
#include <string>
#include <unordered_map>
#include <vector>

int main() {
  std::ios::sync_with_stdio(false);
  std::cin.tie(nullptr);
  std::unordered_map<std::string, int> ids;
  std::vector<std::vector<int>> dependencies;
  std::vector<char> available;
  auto id_of = [&](const std::string& name) -> int {
    const auto found = ids.find(name);
    if (found != ids.end()) return found->second;
    const int id = static_cast<int>(dependencies.size());
    ids.emplace(name, id);
    dependencies.emplace_back();
    available.push_back(0);
    return id;
  };
  std::string line;
  while (std::getline(std::cin, line)) {
    std::istringstream stream(line);
    std::string token;
    if (!(stream >> token)) continue;
    const int package = id_of(token);
    available[package] = 1;
    std::vector<int> listed;
    while (stream >> token) {
      if (token == "0") break;
      listed.push_back(id_of(token));
    }
    std::sort(listed.begin(), listed.end());
    listed.erase(std::unique(listed.begin(), listed.end()), listed.end());
    dependencies[package].insert(dependencies[package].end(), listed.begin(),
                                 listed.end());
  }
  const int packageCount = static_cast<int>(dependencies.size());
  std::vector<std::vector<int>> dependents(packageCount);
  std::vector<int> pending(packageCount, 0);
  for (int package = 0; package < packageCount; package++) {
    for (const int dependency : dependencies[package]) {
      dependents[dependency].push_back(package);
      pending[package]++;
    }
  }
  std::queue<int> ready;
  for (int package = 0; package < packageCount; package++) {
    if (available[package] && pending[package] == 0) ready.push(package);
  }
  int installed = 0;
  while (!ready.empty()) {
    const int package = ready.front();
    ready.pop();
    installed++;
    for (const int dependent : dependents[package]) {
      pending[dependent]--;
      if (pending[dependent] == 0 && available[dependent]) ready.push(dependent);
    }
  }
  std::printf("%d\n", installed);
  return 0;
}
