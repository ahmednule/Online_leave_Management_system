import json
import sys

STATS = "mutants/mutmut-cicd-stats.json"
if len(sys.argv) != 2:
    sys.exit("usage: python scripts/check_mutation.py <minimum score in percent>")
minimum = float(sys.argv[1])
try:
    stats = json.load(open(STATS, encoding="utf-8"))
except FileNotFoundError:
    sys.exit(f"{STATS} not found")
killed, survived = stats["killed"], stats["survived"]
if killed + survived == 0:
    sys.exit("no mutants were checked")
score = 100 * killed / (killed + survived)
print(f"killed {killed}, survived {survived}, score {score:.1f}% (minimum {minimum}%)")
sys.exit(0 if score >= minimum else 1)