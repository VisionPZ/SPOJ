#!/usr/bin/env python3
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT.parents[1] / "skills" / "spoj" / "tools"
sys.path.insert(0, str(TOOLS))
from spoj_hardcases import Suite

CODE_RE = re.compile(r"^/status/([A-Z0-9_]+),")
CLOSE_RE = re.compile(r"</html>", re.IGNORECASE)
MAX_INPUT_BYTES = 2_000_000
MAX_OUTPUT_BYTES = 20_000


class PageParser(HTMLParser):
    def __init__(self, track_sections):
        super().__init__(convert_charrefs=True)
        self.track_sections = track_sections
        self.in_solved = not track_sections
        self.codes = set()

    def handle_data(self, data):
        if not self.track_sections:
            return
        low = data.lower()
        if "of solved" in low:
            self.in_solved = True
        elif "todo list" in low or "unsolved " in low:
            self.in_solved = False

    def handle_starttag(self, tag, attrs):
        if tag != "a" or not self.in_solved:
            return
        for key, value in attrs:
            if key == "href" and value:
                match = CODE_RE.match(value)
                if match:
                    self.codes.add(match.group(1))


def parse_page(html_text, track_sections):
    parser = PageParser(track_sections)
    parser.feed(html_text)
    parser.close()
    return parser.codes


def oracle(text):
    if not text:
        return ""
    match = CLOSE_RE.search(text)
    if not match:
        return ""
    mine = parse_page(text[:match.start()], False)
    rest_pos = match.end()
    first_tag = text.find("<", rest_pos)
    count_slice = text[rest_pos:] if first_tag < 0 else text[rest_pos:first_tag]
    stripped = count_slice.strip()
    if not stripped:
        return ""
    competitor_count = int(stripped.split()[0])
    pos = rest_pos
    counts = {}
    for _ in range(competitor_count):
        close_match = CLOSE_RE.search(text, pos)
        end_pos = len(text) if not close_match else close_match.start()
        solved = parse_page(text[pos:end_pos], True)
        for code in solved - mine:
            counts[code] = counts.get(code, 0) + 1
        if not close_match:
            pos = len(text)
        else:
            pos = close_match.end()
    ordered = sorted(counts, key=lambda k: (-counts[k], k))
    return "".join(f"{code}\n" for code in ordered)


def make_page(
    user,
    solved_classical=(),
    todo_classical=(),
    solved_challenge=(),
    unsolved_other=(),
    header_extra="",
    footer_extra="",
    close_tag="</html>",
    solved_heading="List of solved classical problems:",
    todo_heading="TODO list of classical problems:",
    challenge_heading="List of solved challenge problems:",
    unsolved_heading="List of unsolved problems:",
    cols=4,
    eol="\n",
    single_line=False,
    attrs_extra="",
    include_bad_links=False,
    pad_bytes=0,
):
    parts = [f"<!DOCTYPE HTML>{eol}<html><head><title>{user}</title></head><body>"]
    if header_extra:
        parts.append(header_extra)
    if include_bad_links:
        parts.append(f'<a href="/status/{user}/">status</a><a href="/status/lower,x/">x</a>')

    def table_block(heading, codes):
        rows = [f"<b>{heading}</b><table class=\"problems\"{attrs_extra}>"]
        for idx in range(0, len(codes), cols):
            cells = "".join(
                f'<td><a href="/status/{code},{user}/">{code}</a></td>'
                for code in codes[idx:idx + cols]
            )
            rows.append(f"<tr>{cells}</tr>")
        rows.append("</table>")
        return eol.join(rows)

    if solved_classical is not None:
        parts.append(table_block(solved_heading, list(solved_classical)))
    if todo_classical:
        parts.append(table_block(todo_heading, list(todo_classical)))
    if solved_challenge:
        parts.append(table_block(challenge_heading, list(solved_challenge)))
    if unsolved_other:
        parts.append(table_block(unsolved_heading, list(unsolved_other)))
    if pad_bytes > 0:
        parts.append("<div>" + ("x" * pad_bytes) + "</div>")
    if footer_extra:
        parts.append(footer_extra)
    parts.append(f"</body>{close_tag}")
    sep = "" if single_line else eol
    return sep.join(parts)


def make_case(my_page, comp_pages, count=None, sep="\n", count_fmt=None):
    c = len(comp_pages) if count is None else count
    c_str = str(c) if count_fmt is None else count_fmt(c)
    return my_page + sep + c_str + sep + sep.join(comp_pages)


def build_sample():
    me = make_page(
        "alice",
        solved_classical=["TEST", "PRIME1"],
        todo_classical=["COINS"],
    )
    bob = make_page(
        "bob",
        solved_classical=["TEST", "FCTRL", "ADDREV", "COINS"],
        todo_classical=["ONP"],
        solved_challenge=["SIZECON"],
    )
    carol = make_page(
        "carol",
        solved_classical=["PRIME1", "ADDREV", "EDIST"],
        unsolved_other=["ACODE"],
    )
    dave = make_page(
        "dave",
        solved_classical=["ADDREV", "EDIST", "SIZECON", "FCTRL"],
        solved_challenge=["SIZECON"],
    )
    return make_case(me, [bob, carol, dave])


def build_random(rng, per_seed):
    pool_size = rng.randint(10, 60)
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_"
    pool = []
    seen = set()
    while len(pool) < pool_size:
        ln = rng.randint(1, 8)
        code = "".join(rng.choice(alphabet) for _ in range(ln))
        if code not in seen:
            seen.add(code)
            pool.append(code)
    my_solved = rng.sample(pool, rng.randint(0, min(15, pool_size)))
    my_todo = rng.sample(pool, rng.randint(0, min(10, pool_size)))
    me = make_page(
        f"u_{rng.randint(1, 999)}",
        solved_classical=my_solved,
        todo_classical=my_todo,
        include_bad_links=rng.random() < 0.5,
    )
    comp_count = rng.randint(0, min(per_seed, 25))
    comps = []
    solved_heads = [
        "List of solved classical problems:",
        "LIST OF SOLVED CLASSICAL PROBLEMS:",
        "list of solved problems:",
    ]
    todo_heads = [
        "TODO list of classical problems:",
        "todo list:",
        "List of unsolved problems:",
        "UNSOLVED PROBLEMS:",
    ]
    for ci in range(comp_count):
        sc = rng.sample(pool, rng.randint(0, min(20, pool_size)))
        if sc and rng.random() < 0.4:
            sc.append(rng.choice(sc))
        tc = rng.sample(pool, rng.randint(0, min(12, pool_size)))
        ch = rng.sample(pool, rng.randint(0, min(8, pool_size))) if rng.random() < 0.5 else []
        uo = rng.sample(pool, rng.randint(0, min(8, pool_size))) if rng.random() < 0.4 else []
        comps.append(
            make_page(
                f"c{ci}_{rng.randint(1, 99)}",
                solved_classical=sc,
                todo_classical=tc,
                solved_challenge=ch,
                unsolved_other=uo,
                solved_heading=rng.choice(solved_heads),
                todo_heading=rng.choice(todo_heads),
                close_tag="</html>" if rng.random() < 0.85 else "</HTML>",
                include_bad_links=rng.random() < 0.5,
                single_line=rng.random() < 0.25,
                header_extra='<div class="nav">TODO list | unsolved problems</div>' if rng.random() < 0.4 else "",
            )
        )
    return make_case(me, comps)


def build_max_input():
    me = make_page("me", solved_classical=[f"M{i:03d}" for i in range(50)], todo_classical=[f"T{i:02d}" for i in range(20)])
    comps = []
    for ci in range(99):
        solved = [f"P{(ci * 7 + i * 3) % 1000:04d}" for i in range(220)]
        todo = [f"U{(ci + i) % 100:03d}" for i in range(40)]
        comps.append(make_page(f"user{ci:02d}", solved_classical=solved, todo_classical=todo, pad_bytes=6000))
    return make_case(me, comps)


def build_max_output():
    me = make_page("me", solved_classical=["SKIP0001"], todo_classical=["SKIP0002"])
    comps = []
    for ci in range(99):
        start = ci * 28
        solved = [f"PRB{start + i:04d}" for i in range(28)]
        comps.append(make_page(f"out{ci:02d}", solved_classical=solved))
    return make_case(me, comps)


def build_extreme():
    me = make_page(
        "me",
        solved_classical=["TODO", "SKIPME"],
        todo_classical=["HOT0001", "HOT0002"],
    )
    comps = []
    for ci in range(99):
        start = ci * 26
        solved = [f"EXM{start + i:04d}" for i in range(26)]
        solved.extend(["HOT0001", "UNSOLVED", "LIST", "SOLVED"])
        if ci % 2 == 0:
            solved.append(solved[0])
        todo = [f"NOPE{ci:02d}_{j}" for j in range(20)]
        comps.append(
            make_page(
                f"ex{ci:02d}",
                solved_classical=solved[:15],
                todo_classical=todo,
                solved_challenge=solved[15:],
                unsolved_other=[f"UNS{ci:02d}"],
                solved_heading="List Of Solved Classical Problems:",
                todo_heading="todo list of classical:",
                close_tag="</HTML>" if ci % 3 == 0 else "</html>",
                header_extra="<span>unsolved problems</span>",
                pad_bytes=12000,
            )
        )
    return make_case(me, comps, sep="\r\n")


def build_memory():
    me = make_page("mem", solved_classical=["MEM_BASE"], todo_classical=["MEM_TODO"])
    comps = []
    for ci in range(99):
        solved = [f"MEM_{(ci * 13 + i) % 2600:04d}" for i in range(150)]
        comps.append(make_page(f"m{ci:02d}", solved_classical=solved, pad_bytes=10000))
    return make_case(me, comps)


def main():
    suite = Suite(
        "FINDPROB",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample(build_sample())

    suite.add("02_tiny", "empty", "", raw=True)
    suite.add("02_tiny", "zero_comp", make_case(make_page("me", ["TEST"]), []))
    suite.add("02_tiny", "empty_comp", make_case(make_page("me", ["TEST"]), [make_page("bob", [])]))
    suite.add("02_tiny", "all_attempted", make_case(make_page("me", ["A"], ["B"]), [make_page("bob", ["A", "B"])]))
    suite.add("02_tiny", "only_todo", make_case(make_page("me", []), [make_page("bob", [], ["X", "Y"])]))

    suite.add("03_boundary", "c99_single", make_case(make_page("me", []), [make_page(f"u{i}", ["Z"]) for i in range(99)]))
    suite.add("03_boundary", "one_char_codes", make_case(make_page("me", ["A"]), [make_page("bob", ["Z", "0", "_", "A"])]))
    suite.add("03_boundary", "long_codes", make_case(make_page("me", []), [make_page("bob", ["ABCDEFGHIJKLMNOPQRST", "A123456789_123456789"])]))
    suite.add("03_boundary", "todo_excluded", make_case(make_page("me", [], ["MINE_TODO"]), [make_page("bob", ["MINE_TODO", "NEW_ONE"])]))
    suite.add("03_boundary", "extra_page_ignored", make_case(make_page("me", []), [make_page("bob", ["YES"]), make_page("ghost", ["NO"])], count=1))
    suite.add("03_boundary", "dup_in_comp", make_case(make_page("me", []), [make_page("bob", ["D1", "D1"], [], ["D1"])]))

    suite.add("04_structured", "all_equal_ties", make_case(make_page("me", []), [make_page("b", ["E", "C", "A", "D", "B"])]))
    suite.add("04_structured", "decreasing_counts", make_case(make_page("me", []), [make_page(f"u{i}", [f"P{j}" for j in range(i + 1)]) for i in range(6)]))
    suite.add("04_structured", "alternating_sections", make_case(make_page("me", []), [make_page("b", ["S1"], ["T1"], ["S2"], ["U1"])]))
    suite.add("04_structured", "identical_comps", make_case(make_page("me", []), [make_page("same", ["X", "Y", "Z"]) for _ in range(5)]))

    suite.add("05_adversarial", "keyword_codes", make_case(make_page("me", []), [make_page("bob", ["TODO", "UNSOLVED", "LIST", "SOLVED", "HTML"])]))
    suite.add("05_adversarial", "nav_before_solved", make_case(make_page("me", []), [make_page("bob", ["REAL"], ["SKIP"], header_extra="<nav>TODO list and unsolved problems</nav>")]))
    suite.add("05_adversarial", "bad_links", make_case(make_page("me", []), [make_page("BOB", ["OK"], include_bad_links=True, header_extra='<a href="/status/BOB/">BOB</a>')]))
    suite.add("05_adversarial", "mixed_case_tags", make_case(make_page("me", [], close_tag="</HTML>"), [make_page("bob", ["MIX1"], ["NO1"], ["MIX2"], ["NO2"], solved_heading="List Of Solved Classical:", todo_heading="Todo List:", challenge_heading="LIST OF SOLVED CHALLENGE:", unsolved_heading="UNSOLVED PROBLEMS:", close_tag="</HTML>")]))
    suite.add("05_adversarial", "no_solved_section", make_case(make_page("me", []), [make_page("bob", solved_classical=None, todo_classical=["X"], header_extra='<a href="/status/OUTSIDE,bob/">OUTSIDE</a>')]))

    suite.random_cases(build_random, seeds=32, per_seed=20)

    for mask in range(16):
        my_s = ["A"] if mask & 1 else []
        my_t = ["B"] if mask & 2 else []
        cp_s = ["A", "B"] if mask & 4 else ["A"]
        cp_t = ["B"] if mask & 8 else []
        if not (mask & 4):
            cp_s = ["B"] if mask & 8 else []
        suite.add("07_exhaustive", f"m{mask:02d}", make_case(make_page("me", my_s, my_t), [make_page("cp", cp_s, cp_t)]))

    suite.add("08_max_input", "two_mb_99", build_max_input())
    suite.add("09_max_output", "twenty_kb_codes", build_max_output())

    suite.add("10_format", "blank_lines_count", make_case(make_page("me", ["A"]), [make_page("b", ["B"])], sep="\n\n  "))
    suite.add("10_format", "single_line_html", make_case(make_page("me", ["A"], single_line=True), [make_page("b", ["B", "C"], single_line=True)]))
    suite.add("10_format", "extra_attrs", make_case(make_page("me", [], attrs_extra=' width="100%"'), [make_page("b", ["ATT"], attrs_extra=' border="1"')]))

    suite.add("11_state", "todo_to_solved", make_case(make_page("me", []), [make_page("b1", [], ["T1"]), make_page("b2", ["S2"], [])]))
    suite.add("11_state", "solved_to_todo", make_case(make_page("me", []), [make_page("b1", ["S1"], []), make_page("b2", solved_classical=None, header_extra='<a href="/status/T2,b2/">T2</a>')]))

    suite.add("12_numeric", "lex_tiebreak", make_case(make_page("me", []), [make_page("b", ["P10", "P2", "P1", "P100", "P0", "00", "0", "01", "999"])]))
    suite.add("12_numeric", "count_11_vs_2", make_case(make_page("me", []), [make_page(f"u{i}", ["HOT"] + (["WARM"] if i < 2 else [])) for i in range(11)]))

    suite.add("13_long_run", "ninety_nine_pages", make_case(make_page("me", [f"S{i}" for i in range(10)]), [make_page(f"r{ci}", [f"L{(ci + j) % 120:03d}" for j in range(60)], [f"T{j}" for j in range(15)]) for ci in range(99)]))
    suite.add("14_extreme", "combined_max", build_extreme())

    suite.add("15_envelope", "crlf_tabs", make_case(make_page("me", ["A"], eol="\r\n"), [make_page("b", ["B", "C"], eol="\r\n")], sep="\r\n\t"))
    suite.add("15_envelope", "leading_zero_c", make_case(make_page("me", []), [make_page("b1", ["X"]), make_page("b2", ["Y"])], count_fmt=lambda c: f"0{c}"))
    suite.add("15_envelope", "no_final_close", make_case(make_page("me", []), [make_page("b1", ["X"], close_tag="")]), raw=True)
    suite.add("15_envelope", "no_trailing_nl", make_case(make_page("me", ["A"]), [make_page("b", ["B"])]), raw=True)
    suite.add("15_envelope", "zero_no_nl", make_page("me", ["A"]) + "\n0", raw=True)

    suite.skip("16_recursion", "The HTML scanning parser is purely iterative with no recursive calls or nested tree traversal required.")
    suite.add("17_memory", "max_alloc_hash", build_memory())
    suite.skip("18_precision", "The problem counts integers and sorts strings with zero floating-point or rounding arithmetic.")
    suite.add("19_collision", "clustered_prefixes", make_case(make_page("me", []), [make_page(f"c{ci}", [f"AAAAAA{j:03d}" for j in range(ci % 50, 120)]) for ci in range(99)]))
    suite.add("20_heuristic_trap", "dup_link_vs_users", make_case(make_page("me", []), [make_page("b1", ["Z", "Z", "Z", "A", "B"]), make_page("b2", ["Z", "A", "B"]), make_page("b3", ["B"])]))

    report = suite.write()
    print(f"wrote {report['case_count']} cases ({report['unique_inputs']} unique), "
          f"max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    main()
