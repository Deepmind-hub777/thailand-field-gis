// Limit comparison to enumerated public statistical fields. No generic layer join.
function indicators({ land, population, services, economy }) {
  const forest = indexById(land);
  const service = indexById(services);
  const byYear = new Map(
    [2021, 2022, 2023].map((y) => [
      y,
      indexById(economy.filter((r) => r.year === y)),
    ]),
  );
  const results = new Map(
    population.map(({ id, registered, municipal, density }) => {
      const { licensedSales2025, insured332024 } = service.get(id);
      return [
        id,
        {
          forest: forest.get(id).forestPct,
          registered,
          density,
          municipal: (municipal * 100) / registered,
          permits: licensedSales2025,
          insured: insured332024,
        },
      ];
    }),
  );
  return function stat(id, field, year) {
    const timeSeries = field === "total" || field === "gpp";
    if (
      !results.has(id) ||
      (timeSeries
        ? !byYear.has(year)
        : year !== (field === "permits" ? 2025 : 2024))
    )
      throw new RangeError("Unknown area or year");
    if (field === "gpp") return byYear.get(year).get(id).perCapitaBaht;
    if (field === "total") return byYear.get(year).get(id).gppMillionBaht;
    if (!Object.hasOwn(results.get(id), field))
      throw new RangeError("Metric outside public comparison");
    return results.get(id)[field];
  };
}
const stat = indicators({
  land: db.land,
  population: db.population,
  services: db.services,
  economy: db.economy,
});
const cuts = {
  forest: [5, 15, 30, 50, 70],
  registered: [300000, 500000, 750000, 1000000, 1500000],
  density: [50, 100, 150, 250, 500],
  municipal: [10, 20, 30, 50, 70],
  permits: [50, 100, 200, 400, 800],
  insured: [10000, 25000, 50000, 100000, 250000],
  gpp: [75000, 100000, 150000, 250000, 500000],
  total: [25000, 50000, 100000, 200000, 500000],
};
function series(id) {
  return [2021, 2022, 2023].map((year) => stat(id, "gpp", year));
}
function nominalChange(id) {
  const [first, , last] = series(id);
  return 100 * (last / first - 1);
}
