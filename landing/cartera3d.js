/* ============================================================================
   MV Kobra AI · «la cartera en 3D», la escena WebGL del hero de la landing
   ============================================================================
   Es una ilustración del producto, no datos: cada punto es un deudor. Los más
   probables de pagar (ámbar) quedan cerca del núcleo, que es el agente; los de
   menos chances (azul apagado), en la periferia. Del núcleo salen pulsos de
   luz hacia los deudores que se están gestionando, y cuando un pulso llega, el
   punto se pone verde: un arreglo cerrado. Es lo que hace la plataforma
   (priorizar por probabilidad de pago y negociar), contado sin palabras.

   Reglas que sigue:
   · Sin librerías: WebGL 1 directo, un solo archivo, servido desde el propio
     sitio (la CSP de la landing solo deja ejecutar scripts de 'self').
   · Decoración pura: si el navegador no tiene WebGL, o algo falla, el canvas
     se saca y el hero queda exactamente como estaba (con su fondo en CSS).
   · Con `prefers-reduced-motion` se pinta UN cuadro quieto y no se anima.
   · Fuera de pantalla o con la pestaña oculta, no dibuja: no gasta batería.
   · Un solo `requestAnimationFrame`; el mouse solo guarda el último valor.
   ========================================================================== */
(function () {
  'use strict';

  var hero = document.querySelector('.hero');
  var lienzo = hero && hero.querySelector('canvas.cartera3d');
  if (!hero || !lienzo) return;

  var quieto = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var cursorFino = window.matchMedia('(hover: hover) and (pointer: fine)').matches;

  // --- Parámetros de la escena (con nombre, nada suelto en el código) -------
  var PUNTOS_ESCRITORIO = 2200;
  var PUNTOS_CELULAR = 1000;
  var LLAMADAS = 14;            // pulsos que viajan a la vez del núcleo a un deudor
  var DURACION_LLAMADA = 2.6;   // segundos que tarda un pulso en llegar
  var DESTELLO = 1.8;           // segundos que dura el verde de un arreglo
  var DPR_MAX = 1.75;           // más resolución no se nota y cuesta el doble
  var DISTANCIA_CAMARA = 3.3;
  var ANCHO_DOS_COLUMNAS = 920; // mismo corte que el CSS del hero

  var VERT_PUNTOS = [
    'attribute vec3 aPos;',
    'attribute float aProb;',
    'attribute float aSemilla;',
    'attribute float aEvento;',
    'uniform float uTiempo, uRx, uRy, uAspecto, uDist, uEscala, uDpr, uTamano;',
    'uniform vec2 uCentro;',
    'varying float vProb, vProf, vVerde;',
    'vec3 girar(vec3 p){',
    '  float cy = cos(uRy), sy = sin(uRy);',
    '  p = vec3(cy*p.x + sy*p.z, p.y, -sy*p.x + cy*p.z);',
    '  float cx = cos(uRx), sx = sin(uRx);',
    '  return vec3(p.x, cx*p.y - sx*p.z, sx*p.y + cx*p.z);',
    '}',
    'void main(){',
    '  vec3 p = aPos * (1.0 + 0.018*sin(uTiempo*0.7 + aSemilla*6.2831));',
    '  p = girar(p);',
    '  float z = uDist - p.z;',
    '  float f = 2.414 * uEscala;',            // 1/tan(22.5°): campo de visión de 45°
    '  gl_Position = vec4(p.x*f/uAspecto/z + uCentro.x, p.y*f/z + uCentro.y, 0.0, 1.0);',
    '  float desde = uTiempo - aEvento;',
    '  vVerde = (desde >= 0.0 && desde < ' + DESTELLO.toFixed(2) + ') ? 1.0 - desde/' + DESTELLO.toFixed(2) + ' : 0.0;',
    '  vProb = aProb;',
    '  vProf = clamp((z - (uDist - 1.4)) / 2.8, 0.0, 1.0);',
    '  gl_PointSize = (uTamano * (1.4 + aProb*2.6) * (1.0 + vVerde*1.6)) * uDpr * uEscala / z;',
    '}'
  ].join('\n');

  var FRAG_PUNTOS = [
    'precision mediump float;',
    'varying float vProb, vProf, vVerde;',
    'void main(){',
    '  float d = length(gl_PointCoord - 0.5);',
    '  if (d > 0.5) discard;',
    '  float halo = pow(1.0 - d*2.0, 1.6);',
    '  vec3 bajo = vec3(0.29, 0.42, 0.58);',   // azul apagado: pocas chances
    '  vec3 medio = vec3(0.18, 0.45, 0.75);',  // azul de la marca
    '  vec3 alto = vec3(0.95, 0.71, 0.25);',   // ámbar de la marca: más probable que pague
    '  vec3 verde = vec3(0.0, 0.78, 0.59);',   // arreglo cerrado
    '  vec3 c = vProb < 0.5 ? mix(bajo, medio, vProb*2.0) : mix(medio, alto, (vProb-0.5)*2.0);',
    '  c = mix(c, verde, vVerde);',
    '  float a = halo * mix(1.0, 0.38, vProf) * (0.55 + vProb*0.75 + vVerde*0.9);',
    '  gl_FragColor = vec4(c * a, a);',
    '}'
  ].join('\n');

  // Las llamadas: un segmento del núcleo al deudor, con un pulso que lo recorre.
  var VERT_LINEAS = [
    'attribute vec3 aPos;',
    'attribute float aT;',
    'attribute float aInicio;',
    'uniform float uTiempo, uRx, uRy, uAspecto, uDist, uEscala;',
    'uniform vec2 uCentro;',
    'varying float vT, vAvance;',
    'vec3 girar(vec3 p){',
    '  float cy = cos(uRy), sy = sin(uRy);',
    '  p = vec3(cy*p.x + sy*p.z, p.y, -sy*p.x + cy*p.z);',
    '  float cx = cos(uRx), sx = sin(uRx);',
    '  return vec3(p.x, cx*p.y - sx*p.z, sx*p.y + cx*p.z);',
    '}',
    'void main(){',
    '  vec3 p = girar(aPos);',
    '  float z = uDist - p.z;',
    '  float f = 2.414 * uEscala;',
    '  gl_Position = vec4(p.x*f/uAspecto/z + uCentro.x, p.y*f/z + uCentro.y, 0.0, 1.0);',
    '  vT = aT;',
    '  vAvance = (uTiempo - aInicio) / ' + DURACION_LLAMADA.toFixed(2) + ';',
    '}'
  ].join('\n');

  var FRAG_LINEAS = [
    'precision mediump float;',
    'varying float vT, vAvance;',
    'void main(){',
    '  float cola = smoothstep(vAvance - 0.32, vAvance, vT) * (1.0 - smoothstep(vAvance, vAvance + 0.015, vT));',
    '  float rastro = 0.07 * step(vT, vAvance) * (1.0 - clamp(vAvance - 1.0, 0.0, 1.0) * 4.0);',
    '  float a = clamp(cola + rastro * 1.6, 0.0, 1.0);',
    '  gl_FragColor = vec4(vec3(1.0, 0.82, 0.45) * a, a);',
    '}'
  ].join('\n');

  // --- Datos de la «cartera» (sintéticos, con semilla fija) ----------------
  // Con semilla fija la escena es siempre la misma: una captura de la landing
  // no cambia de un día al otro y las pruebas visuales comparan lo mismo.
  function azar(semilla) {
    var s = semilla >>> 0;
    return function () {
      s = (s + 0x6D2B79F5) >>> 0;
      var t = Math.imul(s ^ (s >>> 15), 1 | s);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function armarCartera(n) {
    var r = azar(42);
    var pos = new Float32Array(n * 3), prob = new Float32Array(n), semilla = new Float32Array(n);
    for (var i = 0; i < n; i++) {
      // La mayoría de una cartera tiene pocas chances; unos pocos, muchas.
      var p = Math.pow(r(), 1.55);
      // Los más probables, cerca del agente (el núcleo): es la priorización.
      var radio = 0.42 + (1 - p) * 0.82 + (r() - 0.5) * 0.14;
      var u = r() * 2 - 1, fi = r() * Math.PI * 2, s = Math.sqrt(1 - u * u);
      pos[i * 3] = Math.cos(fi) * s * radio;
      pos[i * 3 + 1] = u * radio * 0.6;       // achatada: se lee como un disco en perspectiva
      pos[i * 3 + 2] = Math.sin(fi) * s * radio;
      prob[i] = p;
      semilla[i] = r();
    }
    return { n: n, pos: pos, prob: prob, semilla: semilla, evento: new Float32Array(n).fill(-99) };
  }

  // --- WebGL ---------------------------------------------------------------
  function compilar(gl, tipo, fuente) {
    var sh = gl.createShader(tipo);
    gl.shaderSource(sh, fuente);
    gl.compileShader(sh);
    if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) {
      throw new Error('shader: ' + gl.getShaderInfoLog(sh));
    }
    return sh;
  }

  function programa(gl, vs, fs) {
    var pr = gl.createProgram();
    gl.attachShader(pr, compilar(gl, gl.VERTEX_SHADER, vs));
    gl.attachShader(pr, compilar(gl, gl.FRAGMENT_SHADER, fs));
    gl.linkProgram(pr);
    if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) {
      throw new Error('programa: ' + gl.getProgramInfoLog(pr));
    }
    return pr;
  }

  function buffer(gl, datos, uso) {
    var b = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, b);
    gl.bufferData(gl.ARRAY_BUFFER, datos, uso || gl.STATIC_DRAW);
    return b;
  }

  function atributo(gl, pr, nombre, buf, tam) {
    var loc = gl.getAttribLocation(pr, nombre);
    if (loc < 0) return;
    gl.bindBuffer(gl.ARRAY_BUFFER, buf);
    gl.enableVertexAttribArray(loc);
    gl.vertexAttribPointer(loc, tam, gl.FLOAT, false, 0, 0);
  }

  function desactivarAtributos(gl, pr, nombres) {
    nombres.forEach(function (n) {
      var loc = gl.getAttribLocation(pr, n);
      if (loc >= 0) gl.disableVertexAttribArray(loc);
    });
  }

  var gl, prPuntos, prLineas, bufs = {}, cartera, llamadas = [], lineasPos, lineasInicio;
  var ancho = 0, alto = 0, dpr = 1, enPantalla = true, visible = !document.hidden;
  var mxObj = 0, myObj = 0, mx = 0, my = 0, frame = 0, t0 = performance.now();

  function candidatos() {
    // Se llama a los de probabilidad alta: es lo que hace la priorización.
    var lista = [];
    for (var i = 0; i < cartera.n; i++) if (cartera.prob[i] > 0.55) lista.push(i);
    return lista;
  }

  function iniciar() {
    gl = lienzo.getContext('webgl', { alpha: true, antialias: true, premultipliedAlpha: true, powerPreference: 'low-power' });
    if (!gl) throw new Error('sin WebGL');

    var angosto = window.innerWidth < ANCHO_DOS_COLUMNAS;
    cartera = armarCartera(angosto ? PUNTOS_CELULAR : PUNTOS_ESCRITORIO);

    prPuntos = programa(gl, VERT_PUNTOS, FRAG_PUNTOS);
    prLineas = programa(gl, VERT_LINEAS, FRAG_LINEAS);
    bufs.pos = buffer(gl, cartera.pos);
    bufs.prob = buffer(gl, cartera.prob);
    bufs.semilla = buffer(gl, cartera.semilla);
    bufs.evento = buffer(gl, cartera.evento, gl.DYNAMIC_DRAW);

    // El núcleo (el agente): un punto más, grande, en el origen.
    bufs.nucleo = buffer(gl, new Float32Array([0, 0, 0]));
    bufs.nucleoProb = buffer(gl, new Float32Array([1]));
    bufs.nucleoSem = buffer(gl, new Float32Array([0.25]));
    bufs.nucleoEvt = buffer(gl, new Float32Array([-99]));

    var lista = candidatos();
    var r = azar(7);
    lineasPos = new Float32Array(LLAMADAS * 6);
    lineasInicio = new Float32Array(LLAMADAS * 2);
    var lineasT = new Float32Array(LLAMADAS * 2);
    for (var k = 0; k < LLAMADAS; k++) {
      // Escalonadas: no salen todas juntas.
      llamadas.push({ destino: lista[Math.floor(r() * lista.length)], inicio: -k * (DURACION_LLAMADA / LLAMADAS) * 2.2 });
      lineasT[k * 2] = 0;
      lineasT[k * 2 + 1] = 1;
    }
    llamadas.lista = lista;
    llamadas.azar = r;
    bufs.lineasPos = buffer(gl, lineasPos, gl.DYNAMIC_DRAW);
    bufs.lineasT = buffer(gl, lineasT);
    bufs.lineasInicio = buffer(gl, lineasInicio, gl.DYNAMIC_DRAW);

    gl.disable(gl.DEPTH_TEST);
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.ONE, gl.ONE);   // aditivo: donde se juntan puntos, brilla más
    medir();
    hero.classList.add('con-3d');
  }

  function medir() {
    var caja = hero.getBoundingClientRect();
    dpr = Math.min(window.devicePixelRatio || 1, DPR_MAX);
    ancho = Math.max(1, Math.round(caja.width));
    alto = Math.max(1, Math.round(caja.height));
    lienzo.width = Math.round(ancho * dpr);
    lienzo.height = Math.round(alto * dpr);
    if (gl) gl.viewport(0, 0, lienzo.width, lienzo.height);
  }

  function actualizarLlamadas(t) {
    var cambio = false;
    for (var k = 0; k < llamadas.length; k++) {
      var c = llamadas[k];
      if (t - c.inicio > DURACION_LLAMADA * 1.25) {
        // Llegó: arreglo cerrado (verde) y el agente pasa al próximo deudor.
        cartera.evento[c.destino] = c.inicio + DURACION_LLAMADA;
        c.destino = llamadas.lista[Math.floor(llamadas.azar() * llamadas.lista.length)];
        c.inicio = t + llamadas.azar() * 0.6;
        cambio = true;
      }
      var d = c.destino * 3;
      lineasPos.set([0, 0, 0, cartera.pos[d], cartera.pos[d + 1], cartera.pos[d + 2]], k * 6);
      lineasInicio[k * 2] = c.inicio;
      lineasInicio[k * 2 + 1] = c.inicio;
    }
    gl.bindBuffer(gl.ARRAY_BUFFER, bufs.lineasPos);
    gl.bufferSubData(gl.ARRAY_BUFFER, 0, lineasPos);
    gl.bindBuffer(gl.ARRAY_BUFFER, bufs.lineasInicio);
    gl.bufferSubData(gl.ARRAY_BUFFER, 0, lineasInicio);
    if (cambio) {
      gl.bindBuffer(gl.ARRAY_BUFFER, bufs.evento);
      gl.bufferSubData(gl.ARRAY_BUFFER, 0, cartera.evento);
    }
  }

  function uniformes(pr, t) {
    var dos = ancho >= ANCHO_DOS_COLUMNAS;
    // En escritorio la escena va a la derecha (detrás de la conversación) y
    // deja libre el titular; en el celular, más chica y abajo.
    // La escena es más grande que la tarjeta de la conversación, así se ve
    // alrededor de ella en vez de quedar tapada.
    var centro = dos ? [0.5, 0.0] : [0.0, -0.5];
    var escala = dos ? 1.55 : 1.2;
    gl.uniform1f(gl.getUniformLocation(pr, 'uTiempo'), t);
    gl.uniform1f(gl.getUniformLocation(pr, 'uRy'), t * 0.055 + mx * 0.32);
    gl.uniform1f(gl.getUniformLocation(pr, 'uRx'), -0.42 + my * 0.16);
    gl.uniform1f(gl.getUniformLocation(pr, 'uAspecto'), ancho / alto);
    gl.uniform1f(gl.getUniformLocation(pr, 'uDist'), DISTANCIA_CAMARA);
    gl.uniform1f(gl.getUniformLocation(pr, 'uEscala'), escala * Math.min(1.25, Math.max(0.75, alto / 560)));
    gl.uniform2f(gl.getUniformLocation(pr, 'uCentro'), centro[0], centro[1]);
    var uDpr = gl.getUniformLocation(pr, 'uDpr');
    if (uDpr) gl.uniform1f(uDpr, dpr);
  }

  function dibujar(t) {
    gl.clearColor(0, 0, 0, 0);
    gl.clear(gl.COLOR_BUFFER_BIT);

    actualizarLlamadas(t);

    gl.useProgram(prLineas);
    uniformes(prLineas, t);
    atributo(gl, prLineas, 'aPos', bufs.lineasPos, 3);
    atributo(gl, prLineas, 'aT', bufs.lineasT, 1);
    atributo(gl, prLineas, 'aInicio', bufs.lineasInicio, 1);
    gl.drawArrays(gl.LINES, 0, LLAMADAS * 2);
    desactivarAtributos(gl, prLineas, ['aPos', 'aT', 'aInicio']);

    gl.useProgram(prPuntos);
    uniformes(prPuntos, t);
    gl.uniform1f(gl.getUniformLocation(prPuntos, 'uTamano'), 14.0);
    atributo(gl, prPuntos, 'aPos', bufs.pos, 3);
    atributo(gl, prPuntos, 'aProb', bufs.prob, 1);
    atributo(gl, prPuntos, 'aSemilla', bufs.semilla, 1);
    atributo(gl, prPuntos, 'aEvento', bufs.evento, 1);
    gl.drawArrays(gl.POINTS, 0, cartera.n);

    // El núcleo, con un latido lento.
    gl.uniform1f(gl.getUniformLocation(prPuntos, 'uTamano'), 44.0 + 6.0 * Math.sin(t * 1.6));
    atributo(gl, prPuntos, 'aPos', bufs.nucleo, 3);
    atributo(gl, prPuntos, 'aProb', bufs.nucleoProb, 1);
    atributo(gl, prPuntos, 'aSemilla', bufs.nucleoSem, 1);
    atributo(gl, prPuntos, 'aEvento', bufs.nucleoEvt, 1);
    gl.drawArrays(gl.POINTS, 0, 1);
    desactivarAtributos(gl, prPuntos, ['aPos', 'aProb', 'aSemilla', 'aEvento']);
  }

  function cuadro() {
    frame = 0;
    if (!enPantalla || !visible) return;
    mx += (mxObj - mx) * 0.05;
    my += (myObj - my) * 0.05;
    dibujar((performance.now() - t0) / 1000);
    frame = requestAnimationFrame(cuadro);
  }

  function seguir() {
    if (!quieto && !frame && enPantalla && visible) frame = requestAnimationFrame(cuadro);
  }

  function apagar(motivo) {
    if (frame) cancelAnimationFrame(frame);
    frame = 0;
    hero.classList.remove('con-3d');
    if (lienzo.parentNode) lienzo.parentNode.removeChild(lienzo);
    if (motivo && window.console) console.warn('[cartera3d] sin escena 3D: ' + motivo);
  }

  try {
    iniciar();
  } catch (e) {
    apagar(e && e.message);
    return;
  }

  if (quieto) {
    // Un cuadro quieto, con algunos arreglos ya cerrados para que se entienda.
    for (var k = 0; k < llamadas.length; k++) llamadas[k].inicio = 8 - k * 0.35;
    dibujar(8);
  } else {
    seguir();
  }

  if ('ResizeObserver' in window) {
    new ResizeObserver(function () {
      medir();
      if (quieto) dibujar(8);
    }).observe(hero);
  }

  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (entradas) {
      enPantalla = entradas[0].isIntersecting;
      seguir();
    }).observe(hero);
  }

  document.addEventListener('visibilitychange', function () {
    visible = !document.hidden;
    seguir();
  });

  if (cursorFino && !quieto) {
    hero.addEventListener('mousemove', function (e) {
      var caja = hero.getBoundingClientRect();
      mxObj = (e.clientX - caja.left) / caja.width - 0.5;
      myObj = (e.clientY - caja.top) / caja.height - 0.5;
    }, { passive: true });
    hero.addEventListener('mouseleave', function () { mxObj = 0; myObj = 0; }, { passive: true });
  }

  lienzo.addEventListener('webglcontextlost', function (e) {
    e.preventDefault();
    if (frame) cancelAnimationFrame(frame);
    frame = 0;
  });
  lienzo.addEventListener('webglcontextrestored', function () {
    try {
      llamadas = [];
      iniciar();
      if (quieto) dibujar(8); else seguir();
    } catch (e) {
      apagar(e && e.message);
    }
  });
})();
