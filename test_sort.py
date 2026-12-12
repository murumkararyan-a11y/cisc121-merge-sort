"""Run with:  python test_sort.py
sorted() is used ONLY here, to check the hand-written Merge Sort."""
import random

from app import merge_sort_with_frames, parse_input, generate_random_text


def expected(records):
    # stable sort by count, descending (built-in used only for validation)
    return sorted(records, key=lambda r: -r[1])


def check(name, records):
    result, frames = merge_sort_with_frames(records)
    assert result == expected(records), f"FAIL {name}: {result}"
    assert len(frames) >= 2
    print(f"PASS {name}")


check("typical", [("A", 120), ("B", 85), ("C", 210), ("D", 45)])
check("single item", [("A", 5)])
check("two items", [("A", 1), ("B", 9)])
check("already sorted (desc)", [("A", 9), ("B", 5), ("C", 1)])
check("reverse sorted", [("A", 1), ("B", 5), ("C", 9)])
check("all equal (stability)", [("A", 7), ("B", 7), ("C", 7), ("D", 7)])
check("duplicates mixed", [("A", 5), ("B", 9), ("C", 5), ("D", 9), ("E", 1)])
check("zeros", [("A", 0), ("B", 0), ("C", 3)])

rng = random.Random(1)
for t in range(300):
    n = rng.randint(1, 20)
    recs = [(f"S{i}", rng.randint(0, 30)) for i in range(n)]
    assert merge_sort_with_frames(recs)[0] == expected(recs)
print("PASS 300 random lists")

# input must not be modified
data = [("A", 1), ("B", 2)]
merge_sort_with_frames(data)
assert data == [("A", 1), ("B", 2)]
print("PASS input list not mutated")

# validation
assert parse_input("")[1], "empty input should error"
assert parse_input("Library 120")[1], "missing comma should error"
assert parse_input("Library, abc")[1], "non-number should error"
assert parse_input("Library, -5")[1], "negative should error"
assert parse_input(", 5")[1], "empty name should error"
assert parse_input("\n".join(f"S{i}, 1" for i in range(21)))[1], "too many stops should error"
assert parse_input("Hall, East, 40")[0] == [("Hall, East", 40)], "comma in name"
assert parse_input("  A , 3 \n\n B,4 ")[0] == [("A", 3), ("B", 4)], "whitespace/blank lines"
print("PASS input validation")

assert len(parse_input(generate_random_text(8, 3))[0]) == 8
print("PASS random generator")
print("ALL TESTS PASSED")
