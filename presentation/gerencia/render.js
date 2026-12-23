// © 2026 Martín Viera. Todos los derechos reservados.
//
// Renderiza presentation/gerencia/deck.html: una imagen por diapositiva, el
// PDF (texto seleccionable) y las notas del orador en JSON. Lo llama
// build_deck.py, que antes levanta un servidor local sobre la raíz del repo
// (la portada importa /landing/hero3d.js).
//
// Uso: node presentation/gerencia/render.js <url-del-deck> <carpeta-salida>

const { chromium } = require("playwright");
const fs = require("fs");
const path = require("path");

async function main() {
  const [url, salida] = process.argv.slice(2);
  if (!url || !salida) {
    console.error("uso: node render.js <url> <carpeta-salida>");
    process.exit(2);
  }
  fs.mkdirSync(salida, { recursive: true });
  // Sin GPU (CI, contenedor): WebGL por software para la portada 3D.
  const navegador = await chromium.launch({
    args: ["--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"],
  });
  try {
    const pagina = await navegador.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
    const errores = [];
    pagina.on("pageerror", (e) => errores.push(e.message));
    pagina.on("requestfailed", (r) => errores.push("no cargó: " + r.url()));
    await pagina.goto(url, { waitUntil: "load" });
    await pagina.waitForFunction(() => document.body.dataset.listo, null, { timeout: 15000 });
    await pagina.evaluate(() => document.fonts.ready);
    if (errores.length) throw new Error(errores.join("\n"));
    if ((await pagina.evaluate(() => document.body.dataset.listo)) !== "1") {
      throw new Error("la portada no pudo dibujar la escena 3D");
    }

    const diapositivas = pagina.locator("section.slide");
    const total = await diapositivas.count();
    const notas = [];
    for (let i = 0; i < total; i++) {
      const d = diapositivas.nth(i);
      const archivo = path.join(salida, `slide_${String(i + 1).padStart(2, "0")}.png`);
      await d.screenshot({ path: archivo });
      notas.push((await d.locator("aside.notas").textContent() || "").trim());
    }
    fs.writeFileSync(path.join(salida, "notas.json"), JSON.stringify(notas, null, 2));
    await pagina.pdf({
      path: path.join(salida, "deck.pdf"),
      width: "1920px",
      height: "1080px",
      printBackground: true,
      preferCSSPageSize: true,
    });
    console.log(`diapositivas: ${total}`);
  } finally {
    await navegador.close();
  }
}

main().catch((e) => {
  console.error(e.message || e);
  process.exit(1);
});
