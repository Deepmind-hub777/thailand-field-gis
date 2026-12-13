// A complete NSO REG/CWT reference has its own vintage and never joins survey rates.
let regionReference = false;
const regColours = {
  1: "#ad5353",
  2: "#d29745",
  3: "#358474",
  4: "#566ca4",
  5: "#8a6499",
};
const reference = reviewDb.taxonomy.systems.nsoReg2020;
const provinceLinks = reviewDb.taxonomy.links;
const regCode = (id) => provinceLinks[id].nsoReg2020;
const regTitle = (code) => reference.regions[code][en ? 1 : 0];

function switchRegionReference() {
  regionReference = !regionReference;
  reset();
  render();
}
function refButton() {
  return (
    '<button id="toggleRegions" aria-pressed="' +
    regionReference +
    '" onclick="switchRegionReference()">' +
    (regionReference
      ? reviewCopy("返回指标对比", "Back to indicators")
      : reviewCopy("查看统计区 · NSO 2020", "Statistical regions · NSO 2020")) +
    "</button>"
  );
}
function refFilters() {
  $("filters").innerHTML =
    refButton() +
    pick(
      prov,
      [["", tr("allProvinces")], ...group().map((r) => [r[0], name(r)])],
      "choose(this.value,false)",
      tr("province"),
    );
}
function swatch(code) {
  return (
    '<i aria-hidden="true" class="reg-dot" style="background:' +
    regColours[code] +
    '"></i>'
  );
}
function refLegend() {
  return (
    "<b>" +
    reviewCopy("统计区", "Statistical regions") +
    " · NSO 2020</b> · " +
    reviewCopy("研习区筛选", "Study filter") +
    " · " +
    region(reg) +
    '<div class="reg-legend">' +
    Object.keys(regColours)
      .map((code) => "<span>" + swatch(code) + regTitle(code) + "</span>")
      .join("") +
    "</div>"
  );
}
function refMarker(scale) {
  if (!prov) return "";
  const [x, y] = centers[prov];
  return (
    '<g pointer-events="none" transform="translate(' +
    x +
    " " +
    y +
    ") scale(" +
    scale +
    ')">' +
    '<circle r="10" stroke="white" stroke-width="2" fill="#153d3c"/>' +
    '<text fill="white" text-anchor="middle" font-size="13" y="4">' +
    regCode(prov) +
    "</text></g>"
  );
}
function refPanel() {
  const selected = prov ? by(prov) : null;
  const title = selected ? name(selected) : region(reg);
  const detail = selected
    ? "<p>" +
      prov +
      " · " +
      provinces.get(prov).th +
      '</p><h3 id="regResult">' +
      "REG " +
      regCode(prov) +
      " · " +
      regTitle(regCode(prov)) +
      "</h3><small>" +
      reviewCopy("地图研习区", "Study area") +
      " · " +
      region(selected[7]) +
      "</small>"
    : "<p>" +
      reviewCopy(
        "点选府区，核对两套分区。上方四区按钮只筛选地图范围。",
        "Select a province to compare classifications. The four study buttons only filter the map.",
      ) +
      "</p>";
  const list = Object.keys(regColours)
    .map((code) => {
      const members = group().filter((r) => regCode(r[0]) === code);
      if (!members.length) return "";
      return (
        '<details class="reg-list" ' +
        (selected && regCode(prov) === code ? "open" : "") +
        "><summary>" +
        swatch(code) +
        "REG " +
        code +
        " · " +
        regTitle(code) +
        " (" +
        members.length +
        ")</summary>" +
        "<div>" +
        members
          .map((r) =>
            btn(name(r), 'choose("' + r[0] + '",false)', r[0] === prov),
          )
          .join("") +
        "</div></details>"
      );
    })
    .join("");
  return (
    card(
      em("NSO · REG / CWT · 2020") + "<h2>" + title + "</h2>" + detail,
      "focus",
    ) +
    card(
      "<h3>" +
        reviewCopy("当前范围内的统计区", "Regions in the current view") +
        "</h3>" +
        list +
        "<p>" +
        reviewCopy(
          "采用泰国国家统计局 2020 年商业与服务业调查的府码表。曼谷单列，周边五府归中部。2018 年宗教调查的逐府对照仍待核，这里不显示或推算各府信仰比例。",
          "This layer uses the 2020 NSO business trade and services code table. Bangkok stands alone. Five surrounding provinces belong to Central. The 2018 religion survey crosswalk remains unverified. No province-level religious shares are shown or estimated.",
        ) +
        "</p>" +
        small(
          L(
            reviewDb.sources["nso-reg-2020"].url,
            reviewCopy("统计局原表 · 第 58 页", "NSO code table · p. 58"),
          ),
        ),
    )
  );
}
