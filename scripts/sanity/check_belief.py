from collections import Counter
from pokebot.belief import UsageDB
from pokebot.paths import stats_file

db = UsageDB(stats_file("2026-10"))
for _ in range(5):
    print(db.sample_set("latios"))

print(db.sample_set("latios", revealed_moves=["dracometeor"]))  # must contain dracometeor

# frequency sanity check: should roughly match the usage in the JSON
c = Counter(m for _ in range(5000) for m in db.sample_set("latios")["moves"])
print(c.most_common(8))