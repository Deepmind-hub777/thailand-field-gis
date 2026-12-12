let layer = "forest",
  gppYear = 2023,
  showPopulation = true,
  showPermits = true,
  peer = "TH-50";
const shades = [
  "#edf3d2",
  "#cfdf9e",
  "#8ec695",
  "#4ba594",
  "#1b7577",
  "#12445a",
];
const defaults = ["TH-10", "TH-50", "TH-40", "TH-10", "TH-90"];
function comparisonPair() {
  const first = prov || defaults[reg + 1];
  if (peer === first) peer = first === "TH-10" ? "TH-50" : "TH-10";
  return [first, peer];
}
function period(k) {
  return k === "permits"
    ? "2025-03-17"
    : k === "gpp" || k === "total"
      ? String(gppYear)
      : "2024";
}
function label(k) {
  return {
    forest: tr("forestCover"),
    registered: tr("registeredResidents"),
    density: tr("densityPeopleKm"),
    municipal: tr("municipalShare"),
    gpp: tr("gppPerCapitaThb"),
    total: tr("gppMillionThb"),
    insured: tr("section33Insured"),
    permits: tr("drugSaleLicences"),
  }[k];
}
function observation(id, k) {
  return stat(id, k, Number(period(k).slice(0, 4)));
}
function formatStat(id, k) {
  const v = observation(id, k);
  return k === "forest" || k === "municipal" ? v.toFixed(2) + "%" : num(v);
}
function colorFor(id) {
  return shades[cuts[layer].filter((c) => observation(id, layer) >= c).length];
}
function compareFilters() {
  const [first, second] = comparisonPair();
  const ids = (rows) => rows.map((r) => [r[0], name(r)]);
  const flag = (txt, fn, on) =>
    '<label class=layer><input type=checkbox onchange="' +
    fn +
    '=this.checked;paintContent()" ' +
    (on ? "checked" : "") +
    ">" +
    txt +
    "</label>";
  const which = tr("areaColour");
  $("filters").innerHTML =
    pick(
      layer,
      Object.keys(cuts).map((k) => [k, label(k) + " · " + period(k)]),
      "layer=this.value;render()",
      which,
    ).replace("<select ", '<select class="metric" ') +
    flag(tr("population"), "showPopulation", showPopulation) +
    flag(tr("licences"), "showPermits", showPermits) +
    "<label class=chooseArea>A " +
    pick(first, ids(group()), "choose(this.value,false)", tr("provinceA")) +
    "</label>" +
    "<label class=chooseArea>B " +
    pick(
      second,
      ids(P.filter((r) => r[0] !== first)),
      "peer=this.value;render()",
      tr("provinceB"),
    ) +
    "</label>";
}
function compareLegend() {
  const pretty = (x) =>
    x >= 1000000 ? x / 1e6 + "M" : x >= 1000 ? x / 1000 + "k" : String(x);
  const key = shades
    .map(
      (c, i) =>
        '<span style="border-top:8px solid ' +
        c +
        '">' +
        (i
          ? "≥" + pretty(cuts[layer][i - 1])
          : "&lt;" + pretty(cuts[layer][0])) +
        "</span>",
    )
    .join("");
  return (
    "<b>" +
    region(reg) +
    " · " +
    label(layer) +
    " · " +
    period(layer) +
    "</b><div id=key>" +
    key +
    "</div><div class=symbols>" +
    (showPopulation
      ? '<b style="color:#7b3528">●</b> ' + tr("registeredResidents2024")
      : "") +
    (showPermits
      ? '<b style="color:#7c5c00">◯</b> ' + tr("licences2025")
      : "") +
    "</div>"
  );
}
function compareMarks(rows, scale) {
  const [a, b] = comparisonPair();
  const symbols = rows
    .map(([id]) => {
      const [x, y] = centers[id];
      const circle = (radius, style) =>
        '<circle r="' + radius.toFixed(3) + '" ' + style + "/>";
      const pop = 7.5 * Math.sqrt(observation(id, "registered") / 1e6);
      const permit = 9 * Math.sqrt(observation(id, "permits") / 500);
      return (
        '<g pointer-events="none" transform="translate(' +
        x +
        " " +
        y +
        ") scale(" +
        scale +
        ')">' +
        (showPopulation
          ? circle(
              pop,
              'class="population" fill="#832c21" fill-opacity=".72" stroke="white" stroke-width="1"',
            )
          : "") +
        (showPermits
          ? circle(
              permit,
              'class="permits" fill="none" stroke="#633710" stroke-width="2.8"',
            ) +
            circle(permit, 'fill="none" stroke="#ffdc65" stroke-width="1.6"')
          : "") +
        "</g>"
      );
    })
    .join("");
  const tags = [a, b].map((id, i) => {
    if (!rows.some((r) => r[0] === id)) return "";
    const [x, y] = centers[id];
    const dx =
      (i ? 1 : -1) *
      Math.min(
        40,
        Math.max(
          0,
          (i ? bounds[0] + bounds[2] - x : x - bounds[0]) / scale - 15,
        ),
      );
    const dy = y - bounds[1] > 40 * scale ? -25 : 25;
    return `<g pointer-events="none" transform="translate(${x} ${y}) scale(${scale})"><path d="M0 0 L${dx} ${dy}" stroke="#143b42" stroke-width="2"/><g transform="translate(${dx} ${dy})"><rect x="-13" y="-13" width="26" height="26" rx="7" fill="#143b42" stroke="white"/><text text-anchor="middle" y="6" font-size="17" fill="white">${i ? "B" : "A"}</text></g></g>`;
  });
  return symbols + tags.join("");
}
function compareContent() {
  const pair = comparisonPair();
  const title = (id) => name(by(id));
  const header =
    "<thead><tr><th>" +
    tr("indicator") +
    "</th>" +
    pair.map((id) => "<th scope=col>" + title(id) + "</th>").join("") +
    "</tr></thead>";
  const overview = card(
    em(tr("provinceComparison")) +
      "<h2>" +
      label(layer) +
      " · " +
      period(layer) +
      "</h2><div class=pair>" +
      pair
        .map(
          (id, i) =>
            "<div><b>" +
            "AB"[i] +
            " · " +
            title(id) +
            "</b><small>" +
            id +
            " · " +
            provinces.get(id).th +
            "</small><strong>" +
            formatStat(id, layer) +
            "</strong></div>",
        )
        .join("") +
      "</div>" +
      small(tr("selectAOnTheMapBMay")),
    "focus",
  );
  const rows = Object.keys(cuts)
    .map(
      (k) =>
        '<tr data-metric="' +
        k +
        '" class="' +
        (k === layer ? "active" : "") +
        '"><th scope=row>' +
        label(k) +
        "<br><small>" +
        period(k) +
        "</small></th>" +
        pair.map((id) => "<td>" + formatStat(id, k) + "</td>").join("") +
        "</tr>",
    )
    .join("");
  const metrics = card(
    "<table class=compare>" +
      header +
      "<tbody>" +
      rows +
      "</tbody></table><p>" +
      small(tr("municipalSharesUseRegisteredPopulation1Counts")) +
      "</p>",
  );
  const max = Math.max(...pair.flatMap(series));
  const comparison = card(
    em(tr("annualComparison")) +
      "<h3>" +
      label("gpp") +
      "</h3><p class=bar>" +
      [2021, 2022, 2023]
        .map((y) =>
          btn(
            String(y),
            "gppYear=" + y + ';layer="gpp";render()',
            gppYear === y,
          ),
        )
        .join("") +
      "</p><table class=compare>" +
      header.replace(tr("indicator"), tr("year")) +
      "<tbody>" +
      [2021, 2022, 2023]
        .map(
          (year, i) =>
            '<tr class="' +
            (year === gppYear ? "active" : "") +
            '"><th scope=row>' +
            year +
            "</th>" +
            pair
              .map((id) => {
                const value = series(id)[i];
                return (
                  '<td><span><i style="width:' +
                  (100 * value) / max +
                  '%"></i>' +
                  num(value) +
                  "</span></td>"
                );
              })
              .join("") +
            "</tr>",
        )
        .join("") +
      "<tr><th scope=row>2021 → 2023</th>" +
      pair
        .map((id) => "<td>" + nominalChange(id).toFixed(1) + "%</td>")
        .join("") +
      "</tr></tbody></table><p>" +
      small(tr("chooseAYearToMapGppPer")) +
      "</p>",
  );
  const sources = card(
    "<details><summary>" +
      tr("statisticalSourcesAndMapNotes") +
      "</summary><p>" +
      tr("statisticalYearbookThailand2025ColoursUseThe") +
      "</p>" +
      ["nso15", "nso16", "nso214", "nso510", "nso65", "nso1014"]
        .map((id) => "<p>" + sourceLink(id) + "</p>")
        .join("") +
      "</details>",
  );
  return overview + comparison + metrics + sources;
}
