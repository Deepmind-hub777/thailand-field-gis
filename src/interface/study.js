// Compatibility adapters for the original study panels. Join by province ID throughout.
const counts = indexById(db.attendance);
const P = db.provinces.map((p) => {
  const s = counts.get(p.id);
  return [
    p.id,
    p.en,
    s.idCardPopulation,
    s.churches,
    s.attenders,
    s.ratePct.toFixed(2) + "%",
    p.zh,
    regionIds.indexOf(p.region),
  ];
});
const dioc = db.seats.map((s) => s.id);
const isArch = (id) => db.seats.some((s) => s.id === id && s.archdiocese);
const S = Object.keys(db.sources)
  .filter((id) => /^ref\d\d$/.test(id))
  .sort();
function sourceLink(id) {
  const s = db.sources[id];
  return L(s.url, s[en ? "en" : "zh"]);
}
const links = (ids) => ids.map((id) => db.sources[id].url);
const I = db.institutions.map((e) => [
  e.province,
  Number(e.tradition === "protestant"),
  e.category,
  e.zh,
  e.en,
  links(e.sources),
]);
const loc = Object.fromEntries(
  db.towns.map((t) => [t.id, [t.lon, t.lat, t.dx, t.dy, t.en]]),
);
const years = [1567, 1700, 1828, 1880, 1911, 1946, 1980, 2020, 2026];
const data = db.events
  .map((e) => [
    e.year,
    Number(e.tradition === "protestant"),
    e.city,
    e.zh.title,
    e.zh.body,
    e.sources,
    e.province,
    e.en.title,
    e.en.body,
  ])
  .sort((a, b) => a[0] - b[0]);
const E = regionIds.map((id) => {
  const r = db.regions.find((row) => row.id === id);
  return [
    r.zh.title,
    r.en.title,
    r.zh.context,
    r.en.context,
    r.zh.record,
    r.en.record,
    links(r.sources),
  ];
});
