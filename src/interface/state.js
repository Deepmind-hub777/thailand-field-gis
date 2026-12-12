let cath = false;
let en = false,
  tab = 0,
  reg = -1,
  prov = "",
  den = 2,
  cat = "A",
  q = "",
  metric = 5,
  era = 7,
  cum = true,
  timer,
  zoom = 1,
  bounds,
  px,
  py,
  drag,
  moved;
const $ = (s) => document.getElementById(s),
  tr = (key) => messages[en ? "en" : "zh"][key],
  num = (x) => (typeof x === "number" ? x.toLocaleString("en-US") : x),
  name = (r) => r[en ? 1 : 6],
  by = (id) => P.find((r) => r[0] === id),
  region = (i) => tr("thailandNorthIsanCentralSouth")[i + 1],
  group = () => P.filter((r) => reg < 0 || r[7] === reg),
  C = (j) => (j ? tr("protestant") : tr("catholic")),
  L = (url, n) =>
    '<a href="' +
    url.replaceAll("&", "&amp;") +
    '" target="_blank" rel="noopener noreferrer">' +
    n +
    " ↗</a>",
  refs = (urls) =>
    urls.map((url, i) => L(url, tr("source") + " " + (i + 1))).join("　"),
  src = (i) => sourceLink(S[i]),
  histCity = (e) => (en ? loc[e[2]][4] : e[2]),
  kind = (k) =>
    ({
      A: tr("allInstitutions"),
      H: tr("hospitals"),
      P: tr("primary"),
      S: tr("secondary"),
      PS: tr("primarySecondary"),
      K: tr("schoolLevelsPending"),
      B: tr("allSchools"),
      U: tr("universities"),
      T: tr("seminaries"),
      C: tr("localChurches"),
    })[k],
  mt = (i) =>
    ({ 3: tr("churches"), 4: tr("attenders"), 5: tr("attendanceRate") })[i],
  pick = (v, opts, fn, label) =>
    '<select aria-label="' +
    label +
    '" onchange="' +
    fn +
    '">' +
    opts
      .map(
        ([k, n]) =>
          '<option value="' +
          k +
          '" ' +
          (k == v ? "selected" : "") +
          ">" +
          n +
          "</option>",
      )
      .join("") +
    "</select>",
  btn = (label, fn, on = false) =>
    '<button class="' +
    (on ? "on" : "") +
    '" onclick="' +
    fn.replaceAll('"', "&quot;") +
    '">' +
    label +
    "</button>",
  card = (body, f = "") => '<div class="card ' + f + '">' + body + "</div>",
  em = (x) => "<div class=eyebrow>" + x + "</div>",
  small = (x) => "<small>" + x + "</small>",
  dot = (d) =>
    '<b class="' + (d ? "blue" : "red") + '">' + (d ? "◆" : "●") + "</b>",
  clr = ["#eff3c9", "#c1e2ae", "#7ac6ad", "#37988e", "#1c6876", "#153954"],
  rc = ["#a1c6b0", "#e7ba80", "#b5b8d7", "#80bdcd"];
function diocName(r) {
  let n = r[0] === "TH-47" ? tr("tharNonseng") : name(r),
    arch = isArch(r[0]);
  return en
    ? (arch ? tr("archPrefix") : tr("diocesePrefix")) + n
    : n + (arch ? tr("archSuffix") : tr("dioceseSuffix"));
}
function totals(a) {
  let sum = (i) => a.reduce((s, r) => s + r[i], 0);
  return [
    "",
    "",
    sum(2),
    sum(3),
    sum(4),
    ((sum(4) * 100) / sum(2)).toFixed(2) + "%",
  ];
}
function stats(r) {
  return (
    "<div class=stats>" +
    [3, 4, 5]
      .map((i) => "<div><b>" + num(r[i]) + "</b>" + small(mt(i)) + "</div>")
      .join("") +
    "</div>"
  );
}
function match(r) {
  return reg < 0 || r[7] === reg;
}
function inst() {
  return I.filter(
    (e) =>
      match(by(e[0])) &&
      (den === 2 || e[1] === den) &&
      (cat === "A" ||
        (cat === "B" ? /[PSK]/.test(e[2]) : e[2].includes(cat))) &&
      [e[3], e[4], by(e[0])[6], by(e[0])[1], provinces.get(e[0]).th]
        .join(" ")
        .toLowerCase()
        .includes(q.trim().toLowerCase()),
  );
}
function historyList() {
  return data
    .filter(
      (e) =>
        match(by(e[6])) &&
        (den === 2 || e[1] === den) &&
        e[0] < years[era + 1] &&
        (cum || e[0] >= years[era]),
    )
    .reverse();
}
function reset() {
  zoom = 1;
  bounds = null;
}
function halt() {
  clearInterval(timer);
  timer = null;
}
