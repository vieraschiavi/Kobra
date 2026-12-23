// © 2026 Martín Viera. Todos los derechos reservados.
//
// Escena 3D del hero: la cartera como una nube de deudores.
//
// Qué comunica (si no comunicara nada, iría una imagen): cada punto es un
// deudor; el tamaño es su saldo y el color, lo que deja esperado hoy
// (probabilidad de pago × saldo). Los que más dejan brillan en ámbar y se
// unen, en orden, en la "ruta de llamado" que se va dibujando: es la frase
// del hero —primero decide a quién llamar— hecha imagen.
//
// WebGL directo, sin librería: con Three.js la escena pesaba 540 KB
// (138 KB comprimida), casi todo el presupuesto de JavaScript de una
// landing para un fondo. Así pesa unos 10 KB y no necesita build. La CSP
// del sitio solo deja cargar scripts propios, y este lo es.
//
// Datos: sintéticos, generados con semilla fija. No hay ninguna cartera real.

const AZUL_TENUE = [0.29, 0.42, 0.62];     // azul apagado, visible sobre el navy
const AZUL = [0.43, 0.66, 0.95];           // celeste de la marca, aclarado
const VERDE = [0.0, 0.784, 0.588];         // #00c896
const AMBAR = [0.949, 0.706, 0.255];       // #f2b441

function mezclar(a, b, t) {
  const u = Math.max(0, Math.min(1, t));
  return [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u];
}

// Generador con semilla: la misma nube en cada visita y en cada captura.
function azar(semilla) {
  let a = semilla >>> 0;
  return function () {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// Cartera sintética: probabilidad de pago sesgada (la mayoría paga poco,
// unos pocos mucho) y saldo log-normal (muchos chicos, pocos grandes),
// dispuesta como una galaxia de tres brazos.
export function cartera(n, semilla = 42) {
  const r = azar(semilla);
  const deudores = [];
  for (let i = 0; i < n; i++) {
    const p = Math.pow(r(), 1.8);
    const z = Math.sqrt(-2 * Math.log(r() || 1e-9)) * Math.cos(2 * Math.PI * r());
    const saldo = Math.exp(8.6 + 0.85 * z);
    const brazo = (i % 3) * ((2 * Math.PI) / 3);
    const radio = 0.35 + Math.pow(r(), 0.7) * 2.4;
    const giro = radio * 1.9 + brazo + (r() - 0.5) * 0.55;
    deudores.push({
      p,
      saldo,
      esperado: p * saldo,
      x: Math.cos(giro) * radio + (r() - 0.5) * 0.22,
      y: (r() - 0.5) * 0.5 * (1.2 - radio / 3),
      z: Math.sin(giro) * radio + (r() - 0.5) * 0.22,
    });
  }
  return deudores;
}

// Los `k` que más plata esperada dejan, en el orden en que se llamarían.
export function rutaDeLlamado(deudores, k) {
  return deudores
    .map((d, i) => ({ i, e: d.esperado }))
    .sort((a, b) => b.e - a.e)
    .slice(0, k)
    .map((x) => x.i);
}

// --- Matrices 4x4 por columnas (lo mínimo para una cámara) ----------------
function perspectiva(fovy, aspecto, cerca, lejos) {
  const f = 1 / Math.tan(fovy / 2);
  const nf = 1 / (cerca - lejos);
  return new Float32Array([f / aspecto, 0, 0, 0, 0, f, 0, 0, 0, 0, (lejos + cerca) * nf, -1,
    0, 0, 2 * lejos * cerca * nf, 0]);
}
function multiplicar(a, b) {
  const o = new Float32Array(16);
  for (let c = 0; c < 4; c++) {
    for (let f = 0; f < 4; f++) {
      let s = 0;
      for (let k = 0; k < 4; k++) s += a[k * 4 + f] * b[c * 4 + k];
      o[c * 4 + f] = s;
    }
  }
  return o;
}
function rotX(a) {
  const c = Math.cos(a), s = Math.sin(a);
  return new Float32Array([1, 0, 0, 0, 0, c, s, 0, 0, -s, c, 0, 0, 0, 0, 1]);
}
function rotY(a) {
  const c = Math.cos(a), s = Math.sin(a);
  return new Float32Array([c, 0, -s, 0, 0, 1, 0, 0, s, 0, c, 0, 0, 0, 0, 1]);
}
function mover(x, y, z) {
  return new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, x, y, z, 1]);
}

// Los puntos de la ruta tienen dos lugares: su lugar en la nube (aPos, en
// coordenadas del modelo, que gira) y su lugar en la fila de llamado (aDest,
// ya en coordenadas de cámara, así la fila queda derecha aunque la nube gire).
// uSube va de 0 a 1 y los lleva de uno al otro.
const VERTICE_PUNTOS = `
  attribute vec3 aPos; attribute vec3 aDest; attribute float aRuta;
  attribute vec3 aColor; attribute float aTam; attribute float aBrillo;
  uniform mat4 uMV; uniform mat4 uP; uniform float uTiempo; uniform float uDpr; uniform float uSube;
  varying vec3 vColor; varying float vBrillo;
  void main(){
    vec4 mv = mix(uMV * vec4(aPos, 1.0), vec4(aDest, 1.0), uSube * aRuta);
    float pulso = 1.0 + aBrillo * 0.3 * sin(uTiempo * 2.4 + aPos.x * 3.0);
    gl_PointSize = aTam * pulso * uDpr * (7.5 / -mv.z);
    gl_Position = uP * mv;
    vColor = aColor; vBrillo = aBrillo;
  }`;
const FRAGMENTO_PUNTOS = `
  precision mediump float;
  varying vec3 vColor; varying float vBrillo;
  void main(){
    float d = length(gl_PointCoord - 0.5);
    if (d > 0.5) discard;
    float nucleo = smoothstep(0.5, 0.0, d);
    float halo = mix(pow(nucleo, 1.25), pow(nucleo, 0.7), vBrillo);
    gl_FragColor = vec4(vColor, halo * (0.8 + vBrillo * 0.2));
  }`;
const VERTICE_LINEA = `
  attribute vec3 aPos; attribute vec3 aDest; uniform mat4 uMV; uniform mat4 uP; uniform float uSube;
  void main(){ gl_Position = uP * mix(uMV * vec4(aPos, 1.0), vec4(aDest, 1.0), uSube); }`;
const FRAGMENTO_LINEA = `
  precision mediump float; uniform vec4 uColor;
  void main(){ gl_FragColor = uColor; }`;

// Suavizado de entrada y salida para que la fila suba sin tirones.
function suave(x) {
  const u = Math.max(0, Math.min(1, x));
  return u * u * (3 - 2 * u);
}

function programa(gl, vs, fs) {
  function sombreador(tipo, src) {
    const s = gl.createShader(tipo);
    gl.shaderSource(s, src);
    gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s));
    return s;
  }
  const p = gl.createProgram();
  gl.attachShader(p, sombreador(gl.VERTEX_SHADER, vs));
  gl.attachShader(p, sombreador(gl.FRAGMENT_SHADER, fs));
  gl.linkProgram(p);
  if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
  return p;
}

function bufer(gl, datos) {
  const b = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, b);
  gl.bufferData(gl.ARRAY_BUFFER, datos, gl.STATIC_DRAW);
  return b;
}

function atributo(gl, prog, nombre, b, tam) {
  const loc = gl.getAttribLocation(prog, nombre);
  if (loc < 0) return;
  gl.bindBuffer(gl.ARRAY_BUFFER, b);
  gl.enableVertexAttribArray(loc);
  gl.vertexAttribPointer(loc, tam, gl.FLOAT, false, 0, 0);
}

/**
 * Monta la escena en un <canvas>.
 * @param {HTMLCanvasElement} canvas
 * @param {{n?:number, ruta?:number, quieto?:boolean, t?:number, escala?:number}} [op]
 *   quieto: dibuja un solo cuadro (reduced-motion, capturas, presentación).
 *   t: segundo de la animación a dibujar cuando está quieto. escala: tamaño
 *   de los puntos (la portada de la presentación, a 1920 px, usa más).
 * @returns {{detener: () => void}}
 */
export function montar(canvas, op = {}) {
  const quieto = Boolean(op.quieto);
  const gl = canvas.getContext("webgl", {
    alpha: true, antialias: true, premultipliedAlpha: false, preserveDrawingBuffer: quieto,
  });
  if (!gl) throw new Error("WebGL no disponible");

  const chico = window.matchMedia("(max-width: 720px)").matches;
  const n = op.n || (chico ? 1700 : 2400);
  const k = op.ruta || 12;
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  const escala = op.escala || 1;

  const deudores = cartera(n);
  const ruta = rutaDeLlamado(deudores, k);
  const orden = new Map(ruta.map((i, j) => [i, j]));
  const maxE = deudores[ruta[0]].esperado;

  const pos = new Float32Array(n * 3);
  const col = new Float32Array(n * 3);
  const tam = new Float32Array(n);
  const brillo = new Float32Array(n);
  const enRuta = new Float32Array(n);
  deudores.forEach((d, i) => {
    pos.set([d.x, d.y, d.z], i * 3);
    const s = Math.min(1, Math.sqrt(d.esperado / maxE) * 1.6);
    const esRuta = orden.has(i);
    let c;
    if (esRuta) c = AMBAR;
    else if (s > 0.5) c = mezclar(VERDE, AMBAR, (s - 0.5) * 1.2);
    else c = mezclar(AZUL_TENUE, AZUL, s / 0.5);
    col.set(c, i * 3);
    const porSaldo = Math.max(0, Math.min(8, Math.log(d.saldo) - 6.5));
    tam[i] = esRuta ? 15 + (k - orden.get(i)) * 0.5 : 3 + porSaldo * 1.1;
    brillo[i] = esRuta ? 1 : s * 0.5;
    enRuta[i] = esRuta ? 1 : 0;
  });
  const rutaPos = new Float32Array(k * 3);
  ruta.forEach((i, j) => rutaPos.set(pos.subarray(i * 3, i * 3 + 3), j * 3));
  const dest = new Float32Array(n * 3);      // fila de llamado, por deudor
  const rutaDest = new Float32Array(k * 3);  // la misma fila, en orden

  const pPuntos = programa(gl, VERTICE_PUNTOS, FRAGMENTO_PUNTOS);
  const pLinea = programa(gl, VERTICE_LINEA, FRAGMENTO_LINEA);
  const bPos = bufer(gl, pos), bCol = bufer(gl, col), bTam = bufer(gl, tam);
  const bBrillo = bufer(gl, brillo), bRutaFlag = bufer(gl, enRuta);
  const bRuta = bufer(gl, rutaPos);
  const bDest = bufer(gl, dest), bRutaDest = bufer(gl, rutaDest);
  const u = (p, nombre) => gl.getUniformLocation(p, nombre);

  gl.enable(gl.BLEND);
  gl.blendFunc(gl.SRC_ALPHA, gl.ONE);   // aditivo: los puntos se suman como luz
  gl.disable(gl.DEPTH_TEST);
  gl.clearColor(0, 0, 0, 0);

  const FOV = 0.73;
  let proy = perspectiva(FOV, 1, 0.1, 50);
  let distancia = 5.4;
  let corrimiento = 1.45;   // la galaxia se corre a la derecha, detrás del mockup
  let altura = -0.35;       // y en celular, abajo: arriba está el texto

  // La fila se arma en coordenadas de cámara, sobre el tercio derecho y
  // arriba del mockup en escritorio; abajo y a lo ancho en pantallas angostas.
  function armarFila(aspecto) {
    const prof = distancia - 0.9;
    const medioAlto = Math.tan(FOV / 2) * prof;
    const angosta = aspecto < 1;
    const [x0, x1] = angosta ? [0.1, 0.9] : [0.5, 0.94];
    const yFila = angosta ? 0.72 : 0.13;      // fracción de la altura, desde arriba
    ruta.forEach((i, j) => {
      const f = x0 + ((x1 - x0) * j) / (k - 1);
      const x = (2 * f - 1) * medioAlto * aspecto;
      const y = (1 - 2 * yFila) * medioAlto + 0.1 * Math.sin((Math.PI * j) / (k - 1));
      dest.set([x, y, -prof], i * 3);
      rutaDest.set([x, y, -prof], j * 3);
    });
    gl.bindBuffer(gl.ARRAY_BUFFER, bDest);
    gl.bufferData(gl.ARRAY_BUFFER, dest, gl.STATIC_DRAW);
    gl.bindBuffer(gl.ARRAY_BUFFER, bRutaDest);
    gl.bufferData(gl.ARRAY_BUFFER, rutaDest, gl.STATIC_DRAW);
  }

  function medir() {
    const w = Math.max(1, Math.round(canvas.clientWidth * dpr));
    const h = Math.max(1, Math.round(canvas.clientHeight * dpr));
    if (canvas.width !== w || canvas.height !== h) {
      canvas.width = w;
      canvas.height = h;
    }
    gl.viewport(0, 0, w, h);
    proy = perspectiva(FOV, w / h, 0.1, 50);
    const angosta = w / h < 1;
    distancia = angosta ? 6.6 : 5.4;
    corrimiento = angosta ? 0 : 1.45;
    altura = angosta ? -1.2 : -0.35;
    armarFila(w / h);
  }

  // Ciclo de 8 s: la nube sola → los que más dejan suben y se ordenan → la
  // ruta los une en el orden de llamado → se sostiene → vuelven a la nube.
  const CICLO = 8;
  let mx = 0, my = 0;
  function cuadro(t) {
    const f = (t % CICLO) / CICLO;
    const sube = f < 0.8 ? suave((f - 0.1) / 0.25) : 1 - suave((f - 0.8) / 0.16);
    const avance = suave((f - 0.35) / 0.3);
    const tramos = Math.round(avance * (k - 1)) + 1;

    const modelo = multiplicar(rotX(0.34 + my * 0.12), rotY(t * 0.06 + mx * 0.35));
    const vista = multiplicar(mover(corrimiento, altura, -distancia), rotX(0.3));
    const mv = multiplicar(vista, modelo);

    gl.clear(gl.COLOR_BUFFER_BIT);
    if (tramos > 1 && sube > 0.02) {
      gl.useProgram(pLinea);
      atributo(gl, pLinea, "aPos", bRuta, 3);
      atributo(gl, pLinea, "aDest", bRutaDest, 3);
      gl.uniformMatrix4fv(u(pLinea, "uMV"), false, mv);
      gl.uniformMatrix4fv(u(pLinea, "uP"), false, proy);
      gl.uniform1f(u(pLinea, "uSube"), sube);
      gl.uniform4f(u(pLinea, "uColor"), AMBAR[0], AMBAR[1], AMBAR[2], 0.75 * sube);
      gl.drawArrays(gl.LINE_STRIP, 0, tramos);
    }

    gl.useProgram(pPuntos);
    atributo(gl, pPuntos, "aPos", bPos, 3);
    atributo(gl, pPuntos, "aDest", bDest, 3);
    atributo(gl, pPuntos, "aRuta", bRutaFlag, 1);
    atributo(gl, pPuntos, "aColor", bCol, 3);
    atributo(gl, pPuntos, "aTam", bTam, 1);
    atributo(gl, pPuntos, "aBrillo", bBrillo, 1);
    gl.uniformMatrix4fv(u(pPuntos, "uMV"), false, mv);
    gl.uniformMatrix4fv(u(pPuntos, "uP"), false, proy);
    gl.uniform1f(u(pPuntos, "uTiempo"), t);
    gl.uniform1f(u(pPuntos, "uDpr"), dpr * escala);
    gl.uniform1f(u(pPuntos, "uSube"), sube);
    gl.drawArrays(gl.POINTS, 0, n);
  }

  medir();
  if (quieto) {
    // El cuadro quieto por defecto es el de la fila armada: es el que cuenta la idea.
    cuadro(op.t == null ? 5.6 : op.t);
    return { detener() {} };
  }

  function alMover(ev) {
    mx = ev.clientX / window.innerWidth - 0.5;
    my = ev.clientY / window.innerHeight - 0.5;
  }
  let visible = true, id = 0, previo = 0, t = 0;
  function bucle(ahora) {
    // El tiempo avanza por delta, topeado: al volver de otra pestaña no salta.
    t += Math.min(0.05, (ahora - previo) / 1000);
    previo = ahora;
    cuadro(t);
    id = requestAnimationFrame(bucle);
  }
  function arrancar() {
    if (id || !visible || document.hidden) return;
    previo = performance.now();
    id = requestAnimationFrame(bucle);
  }
  function parar() {
    cancelAnimationFrame(id);
    id = 0;
  }
  // Fuera de pantalla o en otra pestaña no se dibuja: batería y CPU.
  const ojo = new IntersectionObserver((e) => {
    visible = e[0].isIntersecting;
    if (visible) arrancar();
    else parar();
  });
  ojo.observe(canvas);
  const alVisibilidad = () => (document.hidden ? parar() : arrancar());
  document.addEventListener("visibilitychange", alVisibilidad);
  window.addEventListener("resize", medir, { passive: true });
  window.addEventListener("pointermove", alMover, { passive: true });
  arrancar();

  return {
    detener() {
      parar();
      ojo.disconnect();
      document.removeEventListener("visibilitychange", alVisibilidad);
      window.removeEventListener("resize", medir);
      window.removeEventListener("pointermove", alMover);
      [bPos, bCol, bTam, bBrillo, bRutaFlag, bRuta, bDest, bRutaDest].forEach((b) => gl.deleteBuffer(b));
      gl.deleteProgram(pPuntos);
      gl.deleteProgram(pLinea);
    },
  };
}

// Montaje automático en la landing: si hay un canvas #hero3d lo toma.
const lienzo = typeof document !== "undefined" && document.getElementById("hero3d");
if (lienzo && !lienzo.dataset.manual) {
  const quieto = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  try {
    montar(lienzo, { quieto });
    lienzo.classList.add("listo");
  } catch (err) {
    // Sin WebGL utilizable la escena no está y el hero queda como siempre.
    console.warn("hero3d: sin escena 3D", err);
  }
}
