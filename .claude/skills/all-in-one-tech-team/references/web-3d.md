# Módulo 29 — Web 3D con Three.js y React Three Fiber

**Objetivo:** una escena 3D en vivo dentro de una web o app, que ande en un celular común y no rompa el
proyecto donde entra. Para un video con 3D va el módulo 27; para una película que avanza con el scroll,
el 28 (que a su vez puede usar Three.js).

## 1. Instalar la versión que corresponde

`npm install three @types/three @react-three/fiber` baja fiber 9, que pide React 19. En un proyecto con
React 18, npm corta con `ERESOLVE`. No se tapa con `--force` ni `--legacy-peer-deps`: quedaría un fiber
que no corresponde al React instalado.

| React del proyecto | Fiber | Además |
|---|---|---|
| 19 (hasta 19.3 con fiber 9.8) | `@react-three/fiber@9` | — |
| 18 | `@react-three/fiber@8` | `@types/offscreencanvas` (sin él, `tsc` corta con TS2688) |
| Sin React | no va: Three.js solo | `--con-react` si se quiere sumar React 19 |

`node scripts/instalar_3d.mjs <carpeta> --dry-run` muestra el comando y sin `--dry-run` lo corre. Lee el
React instalado y usa npm, pnpm, yarn o bun según el lockfile. Se instala solo en el proyecto que va a
tener la escena, nunca en todos por las dudas. Versiones verificadas el 23-dic-2026: three 0.188.0,
fiber 9.8.2 y 8.18.0; antes de asumirlas, `npm view <paquete> version`.

## 2. Armar la escena

1. Decidir qué comunica el 3D. Si una imagen dice lo mismo, va la imagen: la escena de partida pesa
   alrededor de 1 MB de JavaScript minificado (medido con esbuild, sin comprimir).
2. Partir de `assets/web-3d/Escena3D.tsx`: luz, cámara, movimiento, texto alternativo y salida sin WebGL.
3. Modelos en `.glb` comprimido, servidos desde el propio proyecto. Licencia del modelo anotada.
4. Cargarla con `React.lazy` si no está en la primera pantalla.

## 3. Reglas

- El movimiento se hace en `useFrame` sobre un `ref` y multiplicado por `delta`; nunca `setState` por cuadro.
- `dpr={[1, 2]}`: sin tope, un celular de densidad 3 dibuja más del doble de píxeles que con 2.
- Escena quieta: `frameloop="demand"`. Con `prefers-reduced-motion`, sin animación.
- Geometrías y materiales afuera del render o en `useMemo`. Con Three.js solo, `dispose()` al desmontar.
- Siempre `role="img"` con descripción, y algo útil cuando no hay WebGL.

## 4. Gate

- El build y el chequeo de tipos del proyecto, con exit 0 y la salida pegada.
- La página abierta con Playwright: hay un `canvas`, cero errores de consola, dos capturas separadas en el
  tiempo son distintas (se mueve) y con `reducedMotion: 'reduce'` son iguales. En un entorno sin GPU,
  Chromium con `--use-gl=swiftshader --enable-unsafe-swiftshader`.
- La captura mirada, en escritorio y en celular. Los cuadros por segundo se miden en un celular real: sin
  eso, el rendimiento queda PARCIAL.
