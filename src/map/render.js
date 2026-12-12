function setView() {
  let [x, y, w, h] = bounds;
  let a = w / zoom,
    b = h / zoom;
  px = Math.min(x + w - a / 2, Math.max(x + a / 2, px));
  py = Math.min(y + h - b / 2, Math.max(y + b / 2, py));
  $("map").setAttribute("viewBox", [px - a / 2, py - b / 2, a, b].join(" "));
  $("map").style.touchAction = zoom > 1 ? "none" : "pan-y";
}
function draw(events) {
  let a = group(),
    br = {
      5: [0.1, 0.25, 0.5, 1, 5],
      3: [10, 30, 100, 300, 1000],
      4: [500, 1000, 3000, 10000, 30000],
    }[metric],
    key = clr
      .map(
        (c, i) =>
          '<span style="border-top:8px solid ' +
          c +
          '">' +
          (i === 0
            ? "&lt;" + br[0]
            : i === 5
              ? "≥" + br[4]
              : br[i - 1] + "–" + (metric === 5 ? "&lt;" + br[i] : br[i] - 1)) +
          "</span>",
      )
      .join("");
  $("legend").innerHTML =
    "<b>" +
    region(reg) +
    "</b>　" +
    [
      cath
        ? tr("catholicDiocesanSeatsByProvince")
        : mt(metric) +
          (metric === 5 ? " (%)" : "") +
          " · eSTAR<div id=key>" +
          key +
          "</div>",
      tr("directoryEntriesPerProvince"),
      dot(0) +
        " " +
        C(0) +
        "　" +
        dot(1) +
        " " +
        C(1) +
        "　" +
        tr("eventLocations"),
      tr("studyRegionsNotEthnicBoundaries"),
    ][tab];
  $("hint").textContent = tr("selectAProvinceForDetailsDragAfter");
  if (tab === 4) {
    $("legend").innerHTML = compareLegend();
    $("hint").textContent = tr("selectAOnTheMapPickB");
  }
  let svg = $("map");
  svg.innerHTML =
    '<g id=polys fill-rule="evenodd">' +
    [...a]
      .sort((r, s) => +(r[0] === prov) - +(s[0] === prov))
      .map((r) => {
        let n = events.filter((e) => e[tab === 1 ? 0 : 6] === r[0]).length,
          fill =
            tab === 4
              ? colorFor(r[0])
              : tab === 0 && cath
                ? dioc.includes(r[0])
                  ? "#ecb695"
                  : "#faf5e9"
                : tab === 0
                  ? clr[br.filter((z) => parseFloat(r[metric]) >= z).length]
                  : tab === 3
                    ? rc[r[7]]
                    : n
                      ? "#bed6ba"
                      : "#f9f6e8";
        return (
          '<path data-id="' +
          r[0] +
          '" d="' +
          paths[r[0]] +
          '" fill="' +
          fill +
          '" stroke="' +
          (prov === r[0] ? "#f27626" : "#fff") +
          '" stroke-width="' +
          (prov === r[0] ? 3 : 1) +
          '" vector-effect="non-scaling-stroke"><title>' +
          name(r) +
          (tab === 4
            ? " · " + formatStat(r[0], layer)
            : tab === 0 && !cath
              ? " · " + num(r[metric])
              : "") +
          "</title></path>"
        );
      })
      .join("") +
    "</g>";
  if (!bounds) {
    let box = $("polys").getBBox(),
      pad = reg < 0 ? 17 : 23;
    bounds = [
      box.x - pad,
      box.y - pad,
      box.width + pad * 2,
      box.height + pad * 2,
    ];
    px = box.x + box.width / 2;
    py = box.y + box.height / 2;
  }
  setView();
  let scale = Math.max(bounds[2] / 520, bounds[3] / 690),
    marks = tab === 4 ? compareMarks(a, scale) : "";
  if (tab === 0 && cath)
    for (let r of a.filter((v) => dioc.includes(v[0]))) {
      let [x, y] = centers[r[0]],
        big = isArch(r[0]);
      marks +=
        '<g data-id="' +
        r[0] +
        '" transform="translate(' +
        x +
        " " +
        y +
        ") scale(" +
        scale +
        ')"><title>' +
        diocName(r) +
        '</title><circle r="' +
        (big ? 12 : 8) +
        '" fill="#ac442c" stroke="white" stroke-width="2"/>' +
        (big ? '<circle r="4" fill="#ffdf90"/>' : "") +
        "</g>";
    }
  if (tab === 1)
    for (let r of a) {
      let ev = events.filter((e) => e[0] === r[0]);
      if (!ev.length) continue;
      let [x, y] = centers[r[0]];
      marks +=
        '<g data-id="' +
        r[0] +
        '" transform="translate(' +
        x +
        " " +
        y +
        ") scale(" +
        scale +
        ')"><circle r="12" fill="' +
        (r[0] === prov ? "#bc5029" : "#124e50") +
        '" stroke="white"/><text text-anchor="middle" y="5" font-size="15" fill="white">' +
        ev.length +
        "</text></g>";
    }
  if (tab === 2)
    for (let c of new Set(events.map((e) => e[2]))) {
      let ev = events.filter((e) => e[2] === c),
        r = by(ev[0][6]),
        [lon, lat, dx, dy] = loc[c],
        x = (lon - 95) * 43,
        y = (21 - lat) * 44;
      marks +=
        '<g data-id="' +
        r[0] +
        '" transform="translate(' +
        x +
        " " +
        y +
        ") scale(" +
        scale +
        ')"><title>' +
        histCity(ev[0]) +
        '</title><circle r="11" fill="transparent"/>' +
        [0, 1]
          .map((j) =>
            ev.some((e) => e[1] === j)
              ? '<g stroke="white" opacity="' +
                (ev.some((e) => e[1] === j && e[0] >= years[era]) ? 1 : 0.55) +
                '" transform="translate(' +
                (new Set(ev.map((e) => e[1])).size === 2 ? (j ? 5 : -5) : 0) +
                ' 0)">' +
                (j
                  ? '<path d="M0 -8L8 0 0 8 -8 0Z" fill="#165897"/>'
                  : '<circle r="7" fill="#bd4a30"/>') +
                "</g>"
              : "",
          )
          .join("") +
        "</g>";
    }
  if (tab === 2 && !prov) {
    let printed = [];
    for (let c of new Set(events.map((e) => e[2]))) {
      let [lon, lat, dx, dy] = loc[c],
        x = (lon - 95) * 43 + dx * scale,
        y = (21 - lat) * 44 + dy * scale,
        txt = en ? loc[c][4].split(" · ")[0] : c,
        width = txt.length * (en ? 7.6 : 16) * scale;
      let left = dx < 0 ? x - width : x;
      if (
        left < bounds[0] ||
        left + width > bounds[0] + bounds[2] ||
        printed.some(
          ([a, b, z]) =>
            Math.abs(y - z) < 17 * scale && left < b && left + width > a,
        )
      )
        continue;
      printed.push([left, left + width, y]);
      marks +=
        '<text pointer-events="none" text-anchor="' +
        (dx < 0 ? "end" : "start") +
        '" font-size="' +
        (en ? 13 : 16) * scale +
        '" font-weight="600" fill="#133d40" style="paint-order:stroke;stroke:white;stroke-width:3" x="' +
        x +
        '" y="' +
        (y + 5 * scale) +
        '">' +
        txt +
        "</text>";
    }
  }
  if (tab === 3 && reg < 0)
    for (let i = 0; i < 4; i++) {
      let [x, y] = [
        [188, 151],
        [379, 213],
        [217, 347],
        [195, 539],
      ][i];
      marks +=
        '<g data-zone="' +
        i +
        '" style="cursor:pointer" transform="translate(' +
        x +
        " " +
        y +
        ')"><rect x="-48" y="-17" rx="10" width="96" height="34" fill="#123d40"/><text y="6" text-anchor="middle" fill="white" font-size="17">' +
        region(i) +
        "</text></g>";
    }
  if (prov && tab !== 4) {
    let [x, y] = centers[prov],
      left = x > bounds[0] + bounds[2] / 2,
      txt = name(by(prov)),
      w = Math.max(68, txt.length * (en ? 8 : 17) + 17),
      delta =
        Math.min(
          bounds[0] + bounds[2] - (w * scale) / 2,
          Math.max(
            bounds[0] + (w * scale) / 2,
            x + (left ? -1 : 1) * 93 * scale,
          ),
        ) - x;
    marks +=
      '<g pointer-events="none"><path stroke="#d76b29" stroke-width="2" d="M' +
      x +
      " " +
      y +
      "h" +
      delta +
      '"/><g transform="translate(' +
      (x + delta) +
      " " +
      y +
      ") scale(" +
      scale +
      ')"><rect x="' +
      -w / 2 +
      '" y="-16" width="' +
      w +
      '" height="32" rx="7" fill="#113d40"/><text text-anchor="middle" y="6" fill="white" font-size="16">' +
      txt +
      "</text></g></g>";
  }
  svg.insertAdjacentHTML("beforeend", marks);
}
