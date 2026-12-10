#!/usr/bin/env python3
import sys

def exact_tree_count(branch_count, target_depth):
    if target_depth == 0:
        return 1
    trees_up_to_prev = 1
    for depth in range(1, target_depth):
        trees_up_to_prev = 1 + trees_up_to_prev ** branch_count
    trees_up_to_target = 1 + trees_up_to_prev ** branch_count
    return trees_up_to_target - trees_up_to_prev

def main():
    input_bytes = sys.stdin.buffer.read()
    if not input_bytes:
        return
    tokens = input_bytes.split()
    queries = []
    token_index = 0
    while token_index < len(tokens):
        branch_count = int(tokens[token_index])
        tree_depth = int(tokens[token_index + 1])
        token_index += 2
        if branch_count == 0 and tree_depth == 0:
            break
        queries.append((branch_count, tree_depth))
    out_lines = []
    answer_cache = {}
    for branch_count, tree_depth in queries:
        cache_key = (branch_count, tree_depth)
        if cache_key in answer_cache:
            answer = answer_cache[cache_key]
        else:
            answer = exact_tree_count(branch_count, tree_depth)
            answer_cache[cache_key] = answer
        out_lines.append(f"{branch_count} {tree_depth} {answer}")
    sys.stdout.write("\n".join(out_lines) + "\n")

if __name__ == "__main__":
    main()