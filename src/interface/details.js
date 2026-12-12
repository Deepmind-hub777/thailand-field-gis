function listDioc(ds) {
  return (
    "<div class=entries>" +
    ds
      .map(
        (v) =>
          '<button class="entry ' +
          (prov === v[0] ? "selected" : "") +
          '" data-id="' +
          v[0] +
          '" onclick="choose(this.dataset.id,false)"><span class=red>' +
          diocName(v) +
          "</span>" +
          small(name(v)) +
          "</button>",
      )
      .join("") +
    "</div>"
  );
}
function paintContent() {
  if (tab === 4) {
    draw([]);
    $("aside").innerHTML = compareContent();
    return;
  }
  let a = group(),
    r = by(prov),
    base = r ? [r] : a,
    title = r ? name(r) : region(reg),
    total = totals(base),
    ev = tab === 1 ? inst() : tab === 2 ? historyList() : [],
    filtered = ev.filter((e) => !r || e[tab === 1 ? 0 : 6] === r[0]),
    html = "";
  draw(ev);
  let profile = card(
    em(tr("protestantAttendanceEstarSnapshot")) +
      "<h2>" +
      title +
      "</h2>" +
      stats(total) +
      small(
        tr("populationWithIdCards") +
          num(total[2]) +
          " · " +
          L(
            db.sources.estar.url +
              (r ? "?locationId1=" + provinces.get(prov).legacyId : ""),
            "eSTAR · 2026-12-12",
          ),
      ),
    "focus",
  );
  let gov = card(
    "<h3>" +
      tr("churchBuildingsNationwide2024") +
      "</h3><p>" +
      dot(0) +
      " " +
      C(0) +
      " " +
      num(db.national.catholicBuildings) +
      "　 " +
      dot(1) +
      " " +
      C(1) +
      " " +
      num(db.national.protestantBuildings) +
      "</p>" +
      small(
        tr("theMinistryOfEducationCountsChurchesDifferently") +
          " " +
          sourceLink(db.national.source),
      ),
  );
  let clear = r ? btn(tr("clearProvince"), 'choose("",false)') : "";
  let jump = card(
    "<div class=flex><h3>" +
      title +
      "</h3>" +
      clear +
      '</div><div class=bar style="flex-wrap:wrap;margin-top:7px">' +
      [1, 2, 3]
        .map((i) =>
          btn(
            tr("institutionsHistoryPeoples")[i] +
              (i === 3
                ? ""
                : " · " +
                  (i === 1 ? I : data).filter((e) =>
                    base.some((v) => v[0] === e[i === 1 ? 0 : 6]),
                  ).length),
            "change(" + i + ")",
          ),
        )
        .join("") +
      "</div>",
  );
  const list = (ar) =>
    "<div class=entries>" +
    ar
      .map(
        (v) =>
          '<button class="entry ' +
          (v === r ? "selected" : "") +
          '" onclick="choose(this.dataset.id,false)" data-id="' +
          v[0] +
          '"><span>' +
          name(v) +
          "</span><b>" +
          num(v[metric]) +
          "</b></button>",
      )
      .join("") +
    "</div>";
  if (tab === 0 && cath) {
    let ds = dioc.map(by).filter(match);
    html =
      card(
        em(tr("catholicDiocesanSeats")) +
          "<h2>" +
          title +
          "</h2><p>" +
          (r
            ? dioc.includes(r[0])
              ? diocName(r)
              : tr("noDiocesanSeatIsMarkedHere")
            : ds.length + tr("diocesanSeats")) +
          "</p>" +
          small(tr("twoArchdiocesesAndNineDiocesesDoubleCircles")),
        "focus",
      ) +
      card(
        "<h3>" +
          region(reg) +
          "</h3>" +
          listDioc(ds) +
          small(L(db.sources.seats.url, tr("catholicHierarchyDirectory"))),
      ) +
      card(
        "<div class=flex>" +
          btn(tr("catholicInstitutions"), 'tab=1;den=0;cat="A";q="";render()') +
          btn(tr("catholicHistory"), "tab=2;den=0;era=7;cum=true;render()") +
          "</div>",
      ) +
      gov;
  } else if (tab === 0) {
    html =
      profile +
      jump +
      (reg === 3 || reg < 0
        ? card(
            "<h3>" +
              tr("fiveSouthernProvinces") +
              " · " +
              mt(metric) +
              "</h3>" +
              list(["TH-90", "TH-91", "TH-94", "TH-95", "TH-96"].map(by)),
          )
        : "") +
      card(
        "<h3>" +
          region(reg) +
          " · " +
          mt(metric) +
          "</h3>" +
          list(
            [...a].sort(
              (x, y) => parseFloat(y[metric]) - parseFloat(x[metric]),
            ),
          ),
      ) +
      gov;
  } else if (tab === 1) {
    html = card(
      em(tr("directoryProvincialTotals")) +
        "<div class=flex><h2>" +
        title +
        " · " +
        filtered.length +
        "</h2>" +
        clear +
        "</div>" +
        small(tr("selectedEntriesOnlyCirclesRepresentProvincesNot")),
      "focus",
    );
    let order = [...filtered].sort((x, y) => x[1] - y[1]);
    html +=
      card(
        "<h3>" +
          kind(cat) +
          "</h3>" +
          (order.length
            ? '<div class=entries style="max-height:530px">' +
              order
                .map(
                  (e) =>
                    '<div style="border-top:1px solid #e0e8e4;padding:10px 0"><b>' +
                    dot(e[1]) +
                    " " +
                    e[en ? 4 : 3] +
                    "</b><br>" +
                    small(
                      name(by(e[0])) + " · " + C(e[1]) + " · " + kind(e[2]),
                    ) +
                    "<div>" +
                    small(refs(e[5])) +
                    "</div></div>",
                )
                .join("") +
              "</div>"
            : tr("noMatchingEntriesInThisEditionTry")),
      ) + card(small(tr("universitiesAndTheirSeminariesAreListedSeparately")));
  } else if (tab === 2) {
    let hd = tr("ayutthayaAndEarlyCatholicMissionsMigrationTo")[era];
    html = card(
      em(title + " · " + filtered.length + tr("events")) +
        "<h2>" +
        hd +
        "</h2>" +
        small(tr("fadedMarkersIndicateEarlierPeriodsDatesRefer")) +
        clear,
      "focus",
    );
    html += card(
      filtered.length
        ? '<div class=entries style="max-height:540px">' +
            filtered
              .map(
                (e, i) =>
                  "<details " +
                  (i === 0 ? "open" : "") +
                  "><summary>" +
                  dot(e[1]) +
                  " " +
                  e[0] +
                  " · " +
                  histCity(e) +
                  " · " +
                  e[en ? 7 : 3] +
                  "</summary><p>" +
                  e[en ? 8 : 4] +
                  "</p>" +
                  small(e[5].map(sourceLink).join(" · ")) +
                  "</details>",
              )
              .join("") +
            "</div>"
        : tr("noMatchingEventsInThisPeriod"),
    );
  } else {
    let zone = r ? r[7] : reg;
    html = card(
      em(tr("regionalStudies")) +
        "<h2>" +
        tr("communitiesLanguagesAndChurches") +
        "</h2>" +
        small(tr("theseRegionalExamplesDoNotEstablishThe")),
      "focus",
    );
    for (let i = 0; i < 4; i++)
      if (zone < 0 || zone === i) {
        let e = E[i];
        html += card(
          em(region(i)) +
            "<h2>" +
            e[en ? 1 : 0] +
            "</h2><p>" +
            e[en ? 3 : 2] +
            "</p><h3>" +
            tr("churchRecords") +
            "</h3><p>" +
            e[en ? 5 : 4] +
            "</p>" +
            small(refs(e[6])) +
            '<hr style="border:0;border-top:1px solid #e3ebe5">' +
            small(region(i) + tr("protestantTotalsForTheEntireRegion")) +
            stats(totals(P.filter((v) => v[7] === i))) +
            btn(
              zone < 0 ? tr("exploreRegion") : tr("viewProvincialData"),
              zone < 0 ? "scope(" + i + ")" : "reg=" + i + ";change(0)",
            ),
        );
      }
  }
  $("aside").innerHTML = html;
}
function footer() {
  $("foot").innerHTML =
    "<details><summary>" +
    tr("mapGuideCoverageAndSources") +
    "</summary><p>" +
    tr("thisStudyUsesFourRegionsTheNorth") +
    "</p><p>" +
    tr("allMapsUseModernBoundariesHistoricalMarkers") +
    "</p><ol>" +
    S.map((s, i) => "<li>" + src(i) + "</li>").join("") +
    "</ol>" +
    L("https://thaichurches.org/", "eSTAR · Harvest") +
    " · " +
    sourceLink("gb") +
    " · " +
    sourceLink("cwt") +
    "</details>" +
    tr("cmiThailandFieldGis03Works");
}
