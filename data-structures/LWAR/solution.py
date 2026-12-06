import sys

def bomb_index(s):
    n = len(s)
    res = []
    i = 0
    while i + 1 < n:
        if s[i] == '0':
            res.append('0')
            res.append(s[i+1:])
            return ''.join(res)
        if s[i:i+2] == '11':
            res.append('1')
            for j in range(i+1, n):
                res.append('1' if s[j] == '0' else '0')
            return ''.join(res)
        res.append('1')
        res.append('1')
        i += 2
    if i < n:
        res.append(s[i])
    return ''.join(res)

def main():
    data = sys.stdin.buffer.read().decode().split()
    if not data:
        return
    t = int(data[0])
    out_lines = []
    for k in range(1, t + 1):
        case = data[k]
        out_lines.append(bomb_index(case))
    sys.stdout.write('\n'.join(out_lines))

if __name__ == '__main__':
    main()