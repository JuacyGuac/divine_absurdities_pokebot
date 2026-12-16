const readline = require("readline");
const {
  calculate,
  Generations,
  Pokemon,
  Move,
  Field,
} = require("@smogon/calc");
const gen = Generations.get(5);

const toID = (s) =>
  String(s)
    .toLowerCase()
    .replace(/[^a-z0-9]/g, "");
const idx = (coll) => {
  const m = {};
  for (const x of coll) m[toID(x.name)] = x.name;
  return m;
};
const ITEMS = idx(gen.items),
  ABILITIES = idx(gen.abilities);
function fix(o) {
  const r = { ...(o || {}) };
  if (r.item) r.item = ITEMS[toID(r.item)] || r.item;
  if (r.ability) r.ability = ABILITIES[toID(r.ability)] || r.ability;
  return r;
}

readline.createInterface({ input: process.stdin }).on("line", (line) => {
  try {
    const q = JSON.parse(line);
    const atk = new Pokemon(gen, q.atk.name, fix(q.atk.opts));
    if (q.op === "speed") {
      console.log(JSON.stringify({ spe: atk.rawStats.spe }));
      return;
    }
    const def = new Pokemon(gen, q.def.name, fix(q.def.opts));
    const move = new Move(gen, q.move, q.moveOpts || {});
    const r = calculate(gen, atk, def, move, new Field(q.field || {}));
    const [lo, hi] = r.range();
    console.log(JSON.stringify({ avg: (lo + hi) / 2, maxhp: def.maxHP() }));
  } catch (e) {
    console.log(JSON.stringify({ error: String(e) }));
  }
});
