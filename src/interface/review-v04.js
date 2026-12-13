/* CMI-GIS offline review layer; all data below are broad public aggregates. */
const reviewCopy=(zh,english)=>en?english:zh;
const reviewedReligion = Object.entries(reviewDb.religion.rows).map(([key,row])=>[
  ...(key==='country'?['全国','Thailand']:reviewDb.taxonomy.systems.nso2018.regions[key]), ...row
]);
const reviewedExamples = [
  ['北部 · 兰纳与地方祭仪','North · Lanna and local ritual','清迈的兰纳古寺与 Pu Sae Ya Sae 守护灵祭仪，记录了不同传统如何在同一地方延续。','Chiang Mai’s Lanna temples and the Pu Sae Ya Sae guardian-spirit ritual show different traditions enduring in the same area.','https://www.lonelyplanet.com/articles/top-things-to-do-in-chiang-mai','https://so05.tci-thaijo.org/index.php/sjss/article/download/20381/17699/'],
  ['伊森 · 佛塔与祝福仪式','Isan · Buddhist pilgrimage and blessing rituals','帕塔帕侬佛塔是这一带的佛教地标。地方田野研究也记录了与 khwan 观念有关的祝福仪式。','That Phanom is a Buddhist landmark. Local fieldwork also describes blessings associated with khwan, often understood as a vital or protective essence.','https://www.lonelyplanet.com/articles/best-thailand-itineraries','https://so05.tci-thaijo.org/index.php/spurhs/article/view/243194'],
  ['曼谷与中部 · 城市中的多种传统','Bangkok and Central Thailand · Urban traditions','曼谷的四面佛神龛和唐人街提供不同的文化入口。全泰宋干节也包含团聚、敬老和纪念祖先，不能只用一个宗教标签概括。','Bangkok’s Erawan Shrine and Chinatown offer different points of entry. Songkran, celebrated nationwide, also brings families together to honor elders and ancestors.','https://www.lonelyplanet.com/points-of-interest/erawan-shrine/1136963','https://ich.unesco.org/en/RL/songkran-in-thailand-traditional-thai-new-year-festival-01719'],
  ['南部 · 边境教育与沿海节庆','South · Border education and coastal festivals','南部边境研究记录了伊斯兰传统教育机构。甲米的华人斋节与城柱仪式属于另一处地方经验，不能由南部总体比例推断。','Research in the southern border provinces documents Islamic education. Krabi’s Chinese vegetarian festival and city-pillar rituals reflect a different local history.','https://www.unicef.org/thailand/reports/situation-analysis-alternative-care-provision','https://doi.org/10.1080/14766825.2011.637631']
];
function religionReview(){
  const pct=(n,t)=>{const p=(100*n/t).toFixed(1);return n>0&&p==='0.0'?'&lt;0.1%':p+'%';};
  return '<div class="card review-card" id="religionProfile"><h2>'+reviewCopy('宗教画像','Religious affiliation')+'</h2><p>'+reviewCopy('泰国国家统计局 · 2018 年住户抽样调查。这里采用官方统计区，曼谷与中部分列；不将大区比例套给各府。','Thailand NSO household survey, 2018. These are the survey’s regions, with Bangkok separate from Central Thailand. Regional shares do not describe individual provinces.')+'</p><table class="review-table"><thead><tr>'+[reviewCopy('统计区','Survey region'),reviewCopy('佛教','Buddhism'),reviewCopy('伊斯兰教','Islam'),reviewCopy('基督教','Christianity')].map(x=>'<th scope="col">'+x+'</th>').join('')+'</tr></thead><tbody>'+reviewedReligion.map(([zh,eng,t,...v])=>'<tr><th scope="row">'+reviewCopy(zh,eng)+'</th>'+v.map(n=>'<td>'+pct(n,t)+'</td>').join('')+'</tr>').join('')+'</tbody></table><small>'+reviewCopy('仅列三项，四舍五入，未列小类别不能视为零；民间仪式不等于调查中的「其他」。','Three categories shown, with rounded percentages. Omitted categories are not zero; folk practices are not the survey’s “Other” category.')+' · '+L(reviewDb.sources[reviewDb.religion.source].url,reviewCopy('调查表 1','Survey table 1'))+'</small><p><small>'+reviewCopy('原表全国基督教人口估计比五区合计多 1 人；保留原表。','The published national estimate for Christianity exceeds the five-region sum by one. Both source figures are retained.')+'</small></p><h3 class="review-gap">'+reviewCopy('地方信仰与节庆','Local practices and festivals')+'</h3><p>'+reviewCopy('以下是有出处的案例，不代表参与率，也不用于推断个人或社区的信仰。','These documented examples do not measure participation or imply a person’s or community’s religion.')+'</p>'+reviewedExamples.map(([z,e,zb,eb,u1,u2])=>'<details><summary>'+reviewCopy(z,e)+'</summary><p>'+reviewCopy(zb,eb)+'</p><small>'+L(u1,reviewCopy('资料一','Source 1'))+' · '+L(u2,reviewCopy('资料二','Source 2'))+'</small></details>').join('')+'</div>';
}
const healthReviewData=reviewDb.health.provinces;
function moeReview(area,selected){
  const table=reviewDb.moe;
  const count=selected.reduce((sum,row)=>sum+table.provinces[row[0]],0);
  return '<div class="moe-summary" id="moeReview"><h3>'+area+' · '+reviewCopy('教育部所属机构','MOE institutions')+
    '</h3><p><b id="moeCount">'+num(count)+'</b> '+reviewCopy('所 · 2025 学年',' · academic year 2025')+
    '</p><small>'+reviewCopy('仅计泰国教育部所属五类机构，按机构代码去重，含民办教育。所选府或研习区决定范围。','Five Ministry of Education categories, including private education. Each institution code counts once in the selected province or study area.')+
    '</small><details><summary>'+reviewCopy('核对范围及资料来源','Coverage and sources')+'</summary><p>'+
    reviewCopy('2025 年 6 月 10 日，教育部所属机构全国共 34,856 所，其中曼谷 945 所。政府目录全口径比教育部简报少 628 条，本页仅使用核对相符的教育部小计。下方 2024 年表的年份和范围不同，两者不能直接比较。','On 10 June 2025 the ministry subtotal was 34,856 nationally, including 945 in Bangkok. The government mirror is 628 records short of the all-agency publication. Only the reconciled ministry subset is shown. The 2024 table below differs in both scope and year.')+
    '</p><small>'+L(reviewDb.sources[table.source].url,reviewCopy('泰国政府数据目录','GD Catalog'))+' · '+L(reviewDb.sources[table.control].url,reviewCopy('教育部简报表 1','MOE brief, table 1'))+'</small></details></div>';
}
function publicServicesReview(){
  const province=by(prov), selected=province?[province]:group();
  const [sites,beds]=selected.reduce(([s,b],row)=>[s+healthReviewData[row[0]][0],b+healthReviewData[row[0]][1]],[0,0]);
  const area=province?name(province):region(reg);
  return '<div class="card review-card" id="officialServices"><h2>'+reviewCopy('医疗与教育 · 官方统计','Health and education · official statistics')+'</h2><h3>'+area+' · '+reviewCopy('医疗（2024）','Health (2024)')+'</h3><div class="review-numbers"><div><b>'+num(sites)+'</b><small>'+reviewCopy('有住院床位的医疗机构','Facilities with inpatient beds')+'</small></div><div><b>'+num(beds)+'</b><small>'+reviewCopy('床位','Inpatient beds')+'</small></div></div><p><small>'+reviewCopy('泰国卫生部，含表内公立与私立机构；按本地图所选府或研习区汇总。不含无住院床位诊所。','Thailand Ministry of Public Health. Includes public and private institutions in the source table; totals follow the selected province or study region. Excludes outpatient-only clinics.')+' · '+L(reviewDb.sources[reviewDb.health.source].url,reviewCopy('卫生资源报告表 2','Health Resources Report, table 2'))+'</small></p>'+moeReview(area,selected)+'<h3>'+reviewCopy('全国正规教育 · 2024 学年','National formal education · 2024')+'</h3><div class="review-numbers education"><div><b>'+num(reviewDb.education.country)+'</b><small>'+reviewCopy('全国','Nationwide')+'</small></div><div><b>'+num(reviewDb.education.bangkok)+'</b><small>'+reviewCopy('曼谷','Bangkok')+'</small></div><div><b>'+num(reviewDb.education.otherProvinces)+'</b><small>'+reviewCopy('其他各府合计','All other provinces')+'</small></div></div><p><small>'+reviewCopy('全国数为年鉴两栏相加。此表只列全国、曼谷和其余各府合计，切换地图时保持不变。','The national figure sums two yearbook columns. This national table stays fixed when the map selection changes.')+' · '+L(reviewDb.sources[reviewDb.education.source].url,reviewCopy('统计年鉴表 3.2','Statistical Yearbook, table 3.2'))+'</small></p><p><small>'+reviewCopy('下方地图标记及筛选属于教会背景机构选录，不是官方统计点位。','The map markers and filters below refer to the selected directory, not official facility locations.')+'</small></p></div>';
}
function historicalReadingReview(){
 return '<div class="card review-card" id="historyReading"><details><summary>'+reviewCopy('延伸阅读：泰国基督教与地方生活（草稿）','Further reading: Christianity and local life (draft)')+'</summary><p>'+reviewCopy('泰国天主教会的历史记载把早期道明会传教活动追溯到 1567 年的大城；1669 年暹罗宗座代牧区设立。泰国基督教会（CCT）把新教历史追溯至 1828 年；其历史记载还包括 1849 年曼谷第一长老教会成立、1867 年清迈设站，以及 1934 年当地教会组织成立。','Thai Catholic histories trace early Dominican activity in Ayutthaya to 1567. The Apostolic Vicariate of Siam was established in 1669. The Church of Christ in Thailand (CCT) traces Protestant work to 1828, the first Presbyterian church in Bangkok to 1849, the Chiang Mai mission station to 1867 and the formation of the national church organization to 1934.')+'</p><p><small>'+L('https://www.catholic.or.th/amc/amcdata/history.html',reviewCopy('泰国天主教会','Thai Catholic history'))+' · '+L('https://press.vatican.va/content/salastampa/en/bollettino/pubblico/2019/11/21/191121f.html',reviewCopy('圣座访泰记录','Holy See visit record'))+' · '+L('https://www.cct.or.th/about',reviewCopy('CCT 教会史','CCT history'))+'</small></p><p>'+reviewCopy('OMF 的医疗史记录了战后在中部和南部的麻风病照护；Lonely Planet 则提供兰纳、伊森、曼谷与泰南各地的文化入口。前者是差会自述，后者是旅行视角；宗教比例仍采用泰国官方调查，不能以差会统计、聚会人数或游客所见替代。','OMF’s medical history describes postwar leprosy care in central and southern Thailand. Lonely Planet offers starting points for exploring local life in Lanna, Isan, Bangkok and the South. One is an account of mission work and the other a traveler’s view; neither replaces official survey data on religious affiliation.')+'</p><p><small>'+L('https://omf.org/us/caring-for-body-soul-and-spirit-in-thailand-a-story-of-omf-medical-missions/',reviewCopy('OMF 医疗史','OMF medical history'))+' · '+L('https://www.lonelyplanet.com/articles/guide-to-visiting-thailand',reviewCopy('Lonely Planet 泰国概览','Lonely Planet Thailand guide'))+'</small></p><p>'+reviewCopy('在「区域对比」中，可将官方宗教归属统计与地方信仰案例分开阅读。','Open Regional Comparison to read survey figures alongside documented local practices.')+'</p></details></div>';
}
function regionalPilot(){
 const mode=prov ? reviewDb.taxonomy.links[prov].study : ['north','isan','central','south'][reg];
 if(mode && mode!=='isan')return '';
 const isan=mode==='isan';
 const points=isan?[
  [reviewCopy('地理与人口','Geography and population'),reviewCopy('地图研习区由 20 府组成。人口、密度与府际比较可在区域对比页查看。','The map’s Isan study area has 20 provinces. Regional Comparison shows population, density, and province-by-province contrasts.')],
  [reviewCopy('宗教与地方生活','Religion and community life'),reviewCopy('帕塔帕侬佛塔与地方祝福仪式可作为两个有出处的研习入口。官方东北部宗教统计另见宗教画像，不能分摊到各府。','That Phanom and local blessing rituals offer documented starting points. The northeastern survey figures are not province-level estimates.')],
  [reviewCopy('基督教与公共服务','Christianity and public services'),reviewCopy('乌隆案例须区分全府、城市行政区与市区选录；学校与神学培训分列，不进入官方教育机构统计。','The Udon case distinguishes provincial, district, and urban catalogue coverage. Schools and ministry training belong in separate listings, not the official school counts.')]
 ]:[
  [reviewCopy('地理与人口','Geography and population'),reviewCopy('77 府级实体，四个地图研习区。宗教调查保留其原始统计区，曼谷与中部分列。','The atlas uses 77 province-level entities and four study areas. The religion survey keeps its own regions, with Bangkok separate from Central Thailand.')],
  [reviewCopy('文化与教会历史','Culture and church history'),reviewCopy('历史演变页区分大城时期的天主教记载、十九世纪新教设站与本地教会发展。民间信仰案例另列。','The timeline distinguishes early Catholic records in Ayutthaya, nineteenth-century Protestant missions, and the development of local churches. Folk practices have their own case notes.')],
  [reviewCopy('经济与公共服务','Economy and public services'),reviewCopy('区域对比提供府级经济资料；医疗教育页面把官方统计与教会机构选录分开。','Regional Comparison presents provincial economic data. Health and Education separates official statistics from the selected church-background directory.')]
 ];
 return '<div id="regionalPilot" class="card review-card"><h2>'+ (isan?reviewCopy('伊森概况 · 试读','Isan profile · pilot'):reviewCopy('泰国概况 · 试读','Thailand profile · pilot'))+'</h2>'+ points.map(([h,p])=>'<h3>'+h+'</h3><p>'+p+'</p>').join('')+'<small>'+L('https://omf.org/east-asia/thailand/','OMF')+' · '+L('https://www.lonelyplanet.com/articles/guide-to-visiting-thailand','Lonely Planet')+' · '+L(reviewDb.sources[reviewDb.religion.source].url,'NSO')+'</small></div>';
}

// Return to the map without re-rendering, resetting zoom, or changing the file URL.
$("backtop").addEventListener("click", () => {
  const panel = $("map-panel");
  panel.focus({preventScroll: true});
  panel.scrollIntoView({block: "start", inline: "nearest"});
});

// The existing South filter changes the map, but the comparison is below it on phones.
function showSouthernComparison() {
  if (reg !== 3) scope(3);
  const heading = $("south-comparison");
  heading.focus({preventScroll: true});
  heading.closest(".card").scrollIntoView({block: "center", inline: "nearest"});
}
