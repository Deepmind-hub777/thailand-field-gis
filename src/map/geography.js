// Draw all rings in a shared display projection. Never measure area from the SVG.
function project([lon, lat]) {
  return [+(43 * (lon - 95)).toFixed(3), +(44 * (21 - lat)).toFixed(3)];
}
function outline({ type, coordinates }) {
  const polygons = type === "Polygon" ? [coordinates] : coordinates;
  return polygons
    .flatMap((polygon) =>
      polygon.map(
        (ring) =>
          "M" + ring.map((point) => project(point).join(",")).join("L") + "Z",
      ),
    )
    .join("");
}
const indexById = (rows) => new Map(rows.map((row) => [row.id, row]));
const provinces = indexById(db.provinces);
const features = indexById(db.boundary.features);
const paths = {},
  centers = {};
for (const [id, feature] of features) {
  paths[id] = outline(feature.geometry);
  centers[id] = project(feature.properties.anchor);
}
const regionIds = ["north", "isan", "central", "south"];
