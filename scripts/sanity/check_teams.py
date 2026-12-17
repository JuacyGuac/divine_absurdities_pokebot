from pokebot.teams import read_team_urls, load_team_texts, parse_team, _Parser

urls = read_team_urls()
texts = load_team_texts()
print(len(urls), "urls,", len(texts), "texts")
for u, t in zip(urls, texts):
    mons = parse_team(t)
    packed = _Parser().join_team(mons)
    species = [p.species or p.nickname for p in mons]
    flag = "" if len(mons) == 6 and packed else "   <-- PROBLEM"
    print(f"{u.split('/')[-1]}  chars={len(t):5d}  mons={len(mons)}  packed={len(packed):5d}  {species}{flag}")