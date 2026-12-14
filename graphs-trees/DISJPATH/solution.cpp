#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <string>
#include <vector>

namespace {

struct Network {
  std::vector<std::vector<int>> arcs;
  std::vector<int> target;
  std::vector<int> capacity;
  std::vector<int> initial;

  explicit Network(int nodes) : arcs(nodes) {}

  int addArc(int from, int to, int cap) {
    int index = static_cast<int>(target.size());
    target.push_back(to);
    capacity.push_back(cap);
    initial.push_back(cap);
    arcs[from].push_back(index);
    target.push_back(from);
    capacity.push_back(0);
    initial.push_back(0);
    arcs[to].push_back(index + 1);
    return index;
  }
};

int augment(Network& network, int source, int sink, std::vector<int>& parent,
            std::vector<int>& queue) {
  std::fill(parent.begin(), parent.end(), -1);
  queue.clear();
  queue.push_back(source);
  parent[source] = -2;
  for (std::size_t index = 0; index < queue.size(); index++) {
    int node = queue[index];
    if (node == sink) break;
    for (int arc : network.arcs[node]) {
      int next = network.target[arc];
      if (network.capacity[arc] > 0 && parent[next] == -1) {
        parent[next] = arc;
        queue.push_back(next);
      }
    }
  }
  if (parent[sink] == -1) return 0;
  int pushed = 1000000000;
  for (int node = sink; node != source;) {
    int arc = parent[node];
    pushed = std::min(pushed, network.capacity[arc]);
    node = network.target[arc ^ 1];
  }
  for (int node = sink; node != source;) {
    int arc = parent[node];
    network.capacity[arc] -= pushed;
    network.capacity[arc ^ 1] += pushed;
    node = network.target[arc ^ 1];
  }
  return pushed;
}

void appendInt(std::string& out, int value) {
  char digits[16];
  int count = 0;
  if (value == 0) digits[count++] = '0';
  while (value > 0) {
    digits[count++] = static_cast<char>('0' + value % 10);
    value /= 10;
  }
  while (count > 0) out.push_back(digits[--count]);
}

bool nextLine(std::string& line) {
  while (std::getline(std::cin, line)) {
    bool blank = true;
    for (char ch : line) {
      if (ch != ' ' && ch != '\t' && ch != '\r') {
        blank = false;
        break;
      }
    }
    if (!blank) return true;
  }
  return false;
}

bool parseHeader(const std::string& line, int& routes, int& nodes) {
  const char* cursor = line.c_str();
  char* end = nullptr;
  long first = std::strtol(cursor, &end, 10);
  if (end == cursor) return false;
  cursor = end;
  long second = std::strtol(cursor, &end, 10);
  if (end == cursor) return false;
  routes = static_cast<int>(first);
  nodes = static_cast<int>(second);
  return true;
}

}

int main() {
  std::ios::sync_with_stdio(false);
  std::string line;
  std::string output;
  std::vector<int> parent;
  std::vector<int> queue;
  int caseNumber = 0;
  while (true) {
    int routes = 0;
    int nodes = 0;
    bool haveHeader = false;
    while (nextLine(line)) {
      if (parseHeader(line, routes, nodes)) {
        haveHeader = true;
        break;
      }
    }
    if (!haveHeader) break;
    if (routes == 0 && nodes == 0) break;
    caseNumber++;
    Network network(2 * nodes);
    for (int vertex = 0; vertex < nodes; vertex++) {
      int cap = vertex < 2 ? routes : 1;
      network.addArc(2 * vertex, 2 * vertex + 1, cap);
    }
    for (int vertex = 0; vertex < nodes; vertex++) {
      if (!nextLine(line)) break;
      const char* cursor = line.c_str();
      char* end = nullptr;
      while (true) {
        long value = std::strtol(cursor, &end, 10);
        if (end == cursor) break;
        cursor = end;
        int neighbor = static_cast<int>(value) - 1;
        if (neighbor >= 0 && neighbor < nodes) {
          network.addArc(2 * vertex + 1, 2 * neighbor, 1);
        }
      }
    }
    parent.assign(2 * nodes, -1);
    int source = 0;
    int sink = 3;
    int flow = 0;
    while (flow < routes) {
      int pushed = augment(network, source, sink, parent, queue);
      if (pushed == 0) break;
      flow += pushed;
    }
    output += "Case ";
    appendInt(output, caseNumber);
    output += ":\n";
    if (flow < routes) {
      output += "Impossible\n";
    } else {
      for (int route = 0; route < routes; route++) {
        std::fill(parent.begin(), parent.end(), -1);
        queue.clear();
        queue.push_back(source);
        parent[source] = -2;
        for (std::size_t index = 0; index < queue.size(); index++) {
          int node = queue[index];
          if (node == sink) break;
          for (int arc : network.arcs[node]) {
            int next = network.target[arc];
            if (network.initial[arc] > 0 &&
                network.capacity[arc] < network.initial[arc] &&
                parent[next] == -1) {
              parent[next] = arc;
              queue.push_back(next);
            }
          }
        }
        std::vector<int> pathArcs;
        for (int node = sink; node != source;) {
          int arc = parent[node];
          pathArcs.push_back(arc);
          node = network.target[arc ^ 1];
        }
        for (int arc : pathArcs) {
          network.capacity[arc] += 1;
          network.capacity[arc ^ 1] -= 1;
        }
        appendInt(output, 1);
        bool started = false;
        for (std::vector<int>::reverse_iterator it = pathArcs.rbegin();
             it != pathArcs.rend(); ++it) {
          int node = network.target[*it];
          if (node % 2 == 1) {
            if (!started) {
              started = true;
              continue;
            }
            output.push_back(' ');
            appendInt(output, node / 2 + 1);
          }
        }
        output.push_back('\n');
      }
    }
    output.push_back('\n');
  }
  std::fwrite(output.data(), 1, output.size(), stdout);
  return 0;
}
