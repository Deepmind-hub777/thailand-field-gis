function scope(i) {
  halt();
  reg = i;
  prov = "";
  reset();
  render();
}
function choose(id, scroll = true) {
  halt();
  prov = id;
  if (tab === 3 && id) {
    reg = by(id)[7];
    reset();
  }
  render();
  if (scroll && innerWidth < 761)
    $("aside").firstElementChild.scrollIntoView({ block: "nearest" });
}
function change(i) {
  halt();
  tab = i;
  den = 2;
  cat = "A";
  q = "";
  reset();
  render();
}
function tick(i) {
  halt();
  era = i;
  prov = "";
  render();
}
function play() {
  if (timer) {
    halt();
    render();
    return;
  }
  prov = "";
  if (era === 7) era = 0;
  timer = setInterval(() => {
    era++;
    if (era === 7) halt();
    render();
  }, 3600);
  render();
}
function filters() {
  $("filters").classList.toggle("comparing", tab === 4);
  if (tab === 4) {
    compareFilters();
    return;
  }
  let p = pick(
    prov,
    [["", tr("allProvinces")], ...group().map((r) => [r[0], name(r)])],
    "choose(this.value,false)",
    tr("province"),
  );
  let d = pick(
    den,
    [
      [2, tr("bothTraditions")],
      [0, C(0)],
      [1, C(1)],
    ],
    "den=+this.value;prov='';render()",
    tr("tradition"),
  );
  $("filters").innerHTML =
    tab === 0
      ? pick(
          +cath,
          [
            [0, tr("protestantEstar")],
            [1, tr("catholicDioceses")],
          ],
          "cath=!!+this.value;render()",
          tr("traditionAlt"),
        ) +
        (cath
          ? p
          : pick(
              metric,
              [3, 4, 5].map((i) => [i, mt(i)]),
              "metric=+this.value;render()",
              tr("metric"),
            ) +
            p +
            btn(tr("southernFocus"), "scope(3)"))
      : tab === 1
        ? d +
          pick(
            cat,
            ["A", "H", "B", "P", "S", "U", "T", "C", "K"].map((i) => [
              i,
              kind(i),
            ]),
            "cat=this.value;prov='';render()",
            tr("institutionType"),
          ) +
          p +
          '<input type=search id=query placeholder="' +
          tr("findASchoolHospitalOrProvince") +
          '">'
        : tab === 2
          ? btn(timer ? tr("pause") : tr("play"), "play()") +
            '<input type=range aria-label="' +
            tr("era") +
            '" min=0 max=7 value="' +
            era +
            '" oninput="halt();era=+this.value;prov=\'\';this.nextElementSibling.textContent=years[era]+\'–\'+(years[era+1]-1);paintContent()" onchange="filters()"><b>' +
            years[era] +
            "–" +
            (years[era + 1] - 1) +
            "</b>" +
            d +
            "<label><input type=checkbox " +
            (cum ? "checked" : "") +
            ' onchange="cum=this.checked;tick(era)">' +
            tr("cumulative") +
            "</label>" +
            p
          : p;
  if (tab === 1) {
    $("query").value = q;
    $("query").oninput = (e) => {
      q = e.target.value;
      prov = "";
      $("filters").querySelectorAll("select")[2].value = "";
      paintContent();
    };
  }
}
function render() {
  document.documentElement.lang = en ? "en" : "zh-CN";
  document.title = $("title").textContent = tr("thailandMissionAtlas");
  $("brand").textContent = tr("cmiFieldGis03");
  $("lang").textContent = tr("languageSwitch");
  $("north").innerHTML = tr("n") + "<br><b>▲</b>";
  $("tabs").innerHTML = tr("churchesInstitutionsHistoryPeoplesChurchesCompare")
    .map((n, i) => btn(n, "change(" + i + ")", i === tab))
    .join("");
  $("regions").innerHTML = [-1, 0, 1, 2, 3]
    .map((i) =>
      btn(
        "<b>" +
          region(i) +
          "</b><span>" +
          P.filter((r) => i < 0 || r[7] === i).length +
          tr("areas") +
          "</span>",
        "scope(" + i + ")",
        i === reg,
      ),
    )
    .join("");
  $("backtop").textContent = tr("backToMap");
  ["plus", "minus", "fit"].forEach((id, i) =>
    $(id).setAttribute("aria-label", tr("zoomInZoomOutFitRegion")[i]),
  );
  filters();
  paintContent();
  footer();
}
