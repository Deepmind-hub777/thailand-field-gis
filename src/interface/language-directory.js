// Language filter labels observed in the public Harvest directory, 2026-12-13.
// Only source codes, names and search aliases. No location or membership records.
const harvestLanguages = [
  [44,"Akha","阿卡语","阿克语"],
  [46,"Burmese","缅甸语","缅语 Myanmar"],
  [50,"Chinese","汉语","中文 华人 华语 华文 華語 華人 漢語"],
  [68,"English","英语","英文"],
  [43,"German","德语","德文"],
  [49,"Hmong Daw","白苗语","苗语 Hmong White"],
  [72,"Hmong Njua","青苗语","苗语 Hmong Green"],
  [51,"Iu Mien","勉语","瑶语 瑶族"],
  [74,"Kachin","克钦语","克欽"],
  [63,"Karen, Padaung","克伦语 · Padaung","克倫語 巴东 巴洞"],
  [45,"Karen, Pwo","克伦语 · Pwo","克倫語 波克伦 波克倫 普沃"],
  [64,"Karen, Sgaw","克伦语 · Sgaw","克倫語 斯高 斯高克伦语"],
  [53,"Khmer, Central","中部高棉语","柬埔寨 Central Khmer"],
  [54,"Khmu","克木语","卡木语"],
  [56,"Korean","韩语","朝鲜语 韩国"],
  [57,"Kuy","奎语","库伊语 Kui"],
  [58,"Lahu","拉祜语","拉祜族"],
  [59,"Lao","老挝语","寮语 寮國"],
  [52,"Lawa","拉瓦语 · Lawa","佤"],
  [60,"Lisu","傈僳语","傈僳族"],
  [61,"Lua","Lua 语","卢阿语"],
  [65,"Palaung, Pale","德昂语 · Pale","崩龙"],
  [47,"Shan","掸语","傣掸 撣語"],
  [66,"So","So 语","索语"],
  [75,"Swedish","瑞典语","瑞典"],
  [73,"Tai Lu","傣泐语","傣仂 Tai Lue"],
  [48,"Thai","泰语","泰文 泰国"],
  [67,"Thai, Isaan","伊森语","泰语 东北泰语 Isan Northeast"],
  [55,"Thai, Northern","北部泰语","泰北 甘勐 Northern Thai"]
];
const harvestBase = "https://thaichurches.org/church-locations";
let languageQuery = "", allLanguages = false;
function languageDirectory() {
  let root = $("language-directory");
  if (tab !== 3) { root?.remove(); return; }
  if (!root) {
    root = document.createElement("div");
    root.id = "language-directory";
    $("regions").before(root);
  }
  const t = reviewCopy;
  const title = t("按语言查找教会","Find churches by language");
  root.innerHTML = `
    <div class="ld-panel">
      <div class="ld-intro">
        <div class="ld-meta">eSTAR · HARVEST <span>${t("全国","Thailand")}</span></div>
        <h2>${title}</h2>
        <p>${t("选择语言，在新窗口查看 eSTAR 教会分布图。教会使用的语言不一定代表会众的族裔。","Choose a language to open its eSTAR map in a new tab. A language label does not identify the ethnicity of a congregation.")}</p>
        <div class="ld-field">
          <svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="10" cy="10" r="7"/><path d="M15 15L22 22"/></svg>
          <input type="search" id="ld-search" maxlength="64" autocomplete="off" aria-label="${title}" placeholder="${t("搜索语言，如克伦、华语、Isan","Search languages, e.g. Karen or Isan")}">
          <button id="ld-clear" aria-label="${t("清空搜索","Clear search")}">×</button>
        </div>
        <button id="ld-skip">${t("跳至四区研习","Skip to regional studies")} ↓</button>
      </div>
      <div class="ld-body">
        <div class="ld-head"><strong id="ld-count" role="status"></strong><button id="ld-more" aria-controls="ld-links"></button></div>
        <div id="ld-links"></div>
        <p class="ld-note">${t("部分教会因隐私或安全原因未列出。查看原站地图需要联网。","Some churches are withheld for privacy. Missing entries do not imply absence. Maps require internet access.")} ${L(harvestBase,t("原站目录","Source directory"))}</p>
      </div>
    </div>
    <div class="ld-regions" tabindex="-1" id="ld-regions"><h2>${t("四区研习","Regional studies")}</h2>
    <small>${t("选择地区阅读族群与教会记录。下图按研习区着色，不随语言搜索变化。","Select a region to read community and church records. Map colors show study areas, independent of language search.")}</small></div>`;
  const input = $("ld-search"), more = $("ld-more"), clear = $("ld-clear");
  input.value = languageQuery;
  function show() {
    const normalize = s => s.toLowerCase().replace(/[,·，]/g," ").replace(/族$/g,"").trim();
    const q = normalize(languageQuery);
    const matches = harvestLanguages.filter(row => {
      const words = normalize(row.slice(1).join(" "));
      return q.split(/\s+/).every(w => words.includes(w));
    });
    const expanded = Boolean(q) || allLanguages;
    const rows = expanded ? matches : [45,64,50,67,55,46].map(id => harvestLanguages.find(r=>r[0]===id));
    clear.hidden = !input.value;
    more.hidden = Boolean(q);
    more.setAttribute("aria-expanded",String(expanded));
    more.textContent = allLanguages ? t("收起 −","Show less −") : t("全部 "+harvestLanguages.length+" 种 ＋","All "+harvestLanguages.length+" ＋");
    $("ld-count").textContent = q ? t("匹配 "+rows.length+" 种语言",rows.length+" matches") :
      expanded ? t("全部语言","All languages") : t("快速查看","Quick links");
    $("ld-links").innerHTML = rows.map(([id,source,zh]) =>
      L(harvestBase+"?languageId="+id,en?source:zh)).join("") ||
      '<p>'+t("目录没有匹配的语言标签。试试其他拼写，或清空搜索查看全部。","No matching language label. Try another spelling or clear your search to browse all.")+'</p>';
  }
  input.addEventListener("keydown", event => {
    if (event.key === "Escape" && input.value) {
      event.preventDefault();
      clear.click();
    }
  });
  input.oninput = () => {languageQuery=input.value;show();};
  clear.onclick = () => {input.value=languageQuery="";allLanguages=true;show();input.focus();};
  more.onclick = () => {allLanguages=!allLanguages;show();};
  $("ld-skip").onclick = () => {const h=$("ld-regions");h.focus({preventScroll:true});h.scrollIntoView({block:"start"});};
  show();
}

// A shareable entry point, independent of the visitor's search and map selection.
if (location.hash === "#languages") tab = 3;
window.addEventListener("hashchange", () => {
  if (location.hash === "#languages") {
    change(3);
    window.scrollTo(0, 0);
  }
});
