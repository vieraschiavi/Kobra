#!/usr/bin/env node
// Instala Three.js y React Three Fiber con la versión que corresponde al React del proyecto (módulo 29).
//
//   node instalar_3d.mjs [carpeta]              instala en la carpeta (por defecto, la actual)
//   node instalar_3d.mjs [carpeta] --dry-run    muestra el comando y no instala nada
//   node instalar_3d.mjs [carpeta] --con-react  el proyecto no tiene React: lo agrega (React 19 + fiber 9)
//   node instalar_3d.mjs --demo                 autotest (no instala nada)
//
// Por qué no alcanza con «npm install three @types/three @react-three/fiber»: ese comando baja
// fiber 9, que pide React 19. En un proyecto con React 18 npm corta con ERESOLVE; ahí va fiber 8.
import { spawnSync } from 'node:child_process';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import process from 'node:process';

const BASE = ['three', '@types/three'];
// fiber 8 usa los tipos de offscreencanvas y no los trae: sin ese paquete, tsc corta con TS2688.
const FIBER_POR_REACT = {
  18: ['@react-three/fiber@8', '@types/offscreencanvas'],
  19: ['@react-three/fiber@9'],
};
const GESTORES = [
  ['pnpm-lock.yaml', ['pnpm', 'add']],
  ['yarn.lock', ['yarn', 'add']],
  ['bun.lock', ['bun', 'add']],
  ['bun.lockb', ['bun', 'add']],
];

const leerJson = (ruta) => JSON.parse(readFileSync(ruta, 'utf8'));

/** Mayor de React: primero el instalado; si no, el que declara package.json. null = no hay React. */
export function reactDe(carpeta) {
  const instalado = join(carpeta, 'node_modules', 'react', 'package.json');
  if (existsSync(instalado)) return Number(leerJson(instalado).version.split('.')[0]);
  const pkg = leerJson(join(carpeta, 'package.json'));
  const rango = pkg.dependencies?.react ?? pkg.devDependencies?.react ?? pkg.peerDependencies?.react;
  if (!rango) return null;
  const mayor = rango.match(/\d+/);
  if (!mayor) throw new Error(`No puedo leer la versión de React en «${rango}»: instalá las dependencias del proyecto y volvé a correr.`);
  return Number(mayor[0]);
}

export function comandoPara(carpeta, conReact = false) {
  if (!existsSync(join(carpeta, 'package.json'))) {
    throw new Error(`No hay package.json en ${carpeta}: corré esto en la carpeta del frontend.`);
  }
  const react = reactDe(carpeta);
  let paquetes = [...BASE];
  if (react === null) {
    if (conReact) paquetes = ['react@19', 'react-dom@19', ...BASE, ...FIBER_POR_REACT[19]];
  } else if (FIBER_POR_REACT[react]) {
    paquetes.push(...FIBER_POR_REACT[react]);
  } else {
    throw new Error(`React ${react}: este script cubre React 18 (fiber 8) y 19 (fiber 9). Mirá qué fiber le corresponde antes de instalar.`);
  }
  const gestor = GESTORES.find(([lock]) => existsSync(join(carpeta, lock)))?.[1] ?? ['npm', 'install'];
  return { react, comando: [...gestor, ...paquetes] };
}

function autotest() {
  const raiz = mkdtempSync(join(tmpdir(), 'instalar3d-'));
  let fallas = 0;
  const caso = (nombre, archivos, esperado, conReact = false) => {
    const carpeta = join(raiz, nombre.replace(/\W+/g, '-'));
    mkdirSync(carpeta, { recursive: true });
    for (const [ruta, texto] of Object.entries(archivos)) {
      mkdirSync(join(carpeta, ruta, '..'), { recursive: true });
      writeFileSync(join(carpeta, ruta), texto);
    }
    let salida;
    try {
      salida = comandoPara(carpeta, conReact).comando.join(' ');
    } catch (e) {
      salida = `ERROR ${e.message}`;
    }
    const ok = esperado instanceof RegExp ? esperado.test(salida) : salida === esperado;
    fallas += ok ? 0 : 1;
    console.log(`  ${ok ? 'OK   ' : 'FALLA'} ${nombre}${ok ? '' : ` -> ${salida}`}`);
  };
  const pkg = (react) => JSON.stringify(react ? { dependencies: { react } } : {});
  console.log('AUTOTEST instalar_3d.mjs');
  caso('React 18 lleva fiber 8', { 'package.json': pkg('^18.3.1') }, 'npm install three @types/three @react-three/fiber@8 @types/offscreencanvas');
  caso('React 19 lleva fiber 9', { 'package.json': pkg('^19.0.0') }, 'npm install three @types/three @react-three/fiber@9');
  caso('manda el React instalado', { 'package.json': pkg('>=18'), 'node_modules/react/package.json': '{"version":"19.1.0"}' }, /fiber@9$/);
  caso('sin React, solo three', { 'package.json': pkg() }, 'npm install three @types/three');
  caso('sin React con --con-react', { 'package.json': pkg() }, /react@19 react-dom@19 .*fiber@9$/, true);
  caso('pnpm', { 'package.json': pkg('18.2.0'), 'pnpm-lock.yaml': '' }, /^pnpm add .*fiber@8 /);
  caso('React 17 frena', { 'package.json': pkg('^17.0.2') }, /^ERROR React 17/);
  caso('rango ilegible frena', { 'package.json': pkg('latest') }, /^ERROR No puedo leer/);
  caso('sin package.json frena', {}, /^ERROR No hay package\.json/);
  rmSync(raiz, { recursive: true, force: true });
  console.log(fallas ? `AUTOTEST: ${fallas} FALLA(S)` : 'AUTOTEST: OK');
  return fallas ? 1 : 0;
}

function main(args) {
  if (args.includes('--demo')) return autotest();
  const carpeta = resolve(args.find((a) => !a.startsWith('--')) ?? '.');
  let plan;
  try {
    plan = comandoPara(carpeta, args.includes('--con-react'));
  } catch (e) {
    console.error(`ERROR: ${e.message}`);
    return 1;
  }
  console.log(`Carpeta: ${carpeta}\nReact: ${plan.react ?? 'no tiene'}\nComando: ${plan.comando.join(' ')}`);
  if (args.includes('--dry-run')) return 0;
  // En Windows npm es un .cmd y necesita shell; los argumentos son todos fijos de este archivo.
  const r = spawnSync(plan.comando[0], plan.comando.slice(1), { cwd: carpeta, stdio: 'inherit', shell: process.platform === 'win32' });
  if (r.error) console.error(`ERROR: no pude correr ${plan.comando[0]}: ${r.error.message}`);
  return r.status ?? 1;
}

process.exit(main(process.argv.slice(2)));
