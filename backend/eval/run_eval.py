"""Measure the triage, instead of having an opinion about it.

    python eval/run_eval.py              # whatever TRIAGE_MODE says
    python eval/run_eval.py rules model  # compare two modes side by side

Nothing here touches the database or the API. It calls the triager straight,
so the numbers are about the triage logic and nothing else.
"""
import sys
from collections import defaultdict

sys.path.insert(0, ".")

from app.seed_data import CATEGORIES, HELD_OUT, TRAINING  # noqa: E402
from app.triage import ModelTriager, RulesTriager  # noqa: E402

MODES = {"rules": RulesTriager, "model": ModelTriager}


def score(triager, rows):
    """Returns overall accuracy plus a confusion count per true category."""
    confusion = defaultdict(lambda: defaultdict(int))
    correct = 0
    for title, body, truth in rows:
        guess = triager.categorise(title, body)
        confusion[truth][guess] += 1
        correct += guess == truth
    return correct / len(rows), confusion


def print_confusion(confusion, title):
    labels = CATEGORIES + ["unsorted"]
    print(f"\n{title}")
    print("  truth \\ guess   " + "".join(f"{c[:8]:>10}" for c in labels))
    for truth in CATEGORIES:
        row = "".join(f"{confusion[truth][g] or '.':>10}" for g in labels)
        print(f"  {truth:<15}" + row)


def report(name):
    triager = MODES[name]()
    seen, _ = score(triager, TRAINING)
    unseen, confusion = score(triager, HELD_OUT)
    print(f"\n{'=' * 62}\n  {name}\n{'=' * 62}")
    print(f"  on tickets it was built from : {seen:6.1%}  ({len(TRAINING)} tickets)")
    print(f"  on tickets it has never seen : {unseen:6.1%}  ({len(HELD_OUT)} tickets)")
    gap = seen - unseen
    print(f"  gap                          : {gap:6.1%}")
    if gap > 0.15:
        print("  A gap this wide means it has partly memorised rather than learned.")
    print_confusion(confusion, "  where it goes wrong on unseen tickets")

    worst = min(CATEGORIES, key=lambda c: confusion[c][c])
    hits = confusion[worst][worst]
    total = sum(confusion[worst].values())
    print(f"\n  weakest category: {worst} ({hits}/{total} right)")
    return unseen


if __name__ == "__main__":
    names = sys.argv[1:] or ["rules"]
    unknown = [n for n in names if n not in MODES]
    if unknown:
        print(f"Unknown mode(s): {unknown}. Choose from {list(MODES)}.")
        raise SystemExit(1)
    results = {n: report(n) for n in names}
    if len(results) > 1:
        print(f"\n{'=' * 62}\n  side by side, on unseen tickets\n{'=' * 62}")
        for n, v in sorted(results.items(), key=lambda kv: -kv[1]):
            print(f"  {n:<10} {v:6.1%}")
        best, second = sorted(results.values(), reverse=True)[:2]
        print(f"\n  difference: {best - second:.1%} on {len(HELD_OUT)} tickets, "
              f"which is {round((best - second) * len(HELD_OUT))} ticket(s).")
        print("  Ask yourself whether that is a real improvement or noise.")
