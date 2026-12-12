$("lang").onclick = () => {
  en = !en;
  render();
};
$("map").onclick = (e) => {
  if (moved) return;
  let z = e.target.closest("[data-zone]"),
    g = e.target.closest("[data-id]");
  if (z) scope(+z.dataset.zone);
  else if (g) choose(g.dataset.id);
};
$("plus").onclick = () => {
  zoom = Math.min(5, zoom * 1.45);
  setView();
};
$("minus").onclick = () => {
  zoom = Math.max(1, zoom / 1.45);
  setView();
};
$("fit").onclick = () => {
  reset();
  paintContent();
};
$("map").onpointerdown = (e) => {
  moved = false;
  if (zoom > 1) drag = [e.clientX, e.clientY, px, py];
};
$("map").onpointermove = (e) => {
  if (!drag) return;
  let dx = e.clientX - drag[0],
    dy = e.clientY - drag[1];
  if (Math.abs(dx) + Math.abs(dy) > 6) {
    moved = true;
    $("map").setPointerCapture(e.pointerId);
    px = drag[2] - dx / $("map").getScreenCTM().a;
    py = drag[3] - dy / $("map").getScreenCTM().d;
    setView();
  }
};
$("map").onpointerup = $("map").onpointercancel = () => (drag = null);
render();
