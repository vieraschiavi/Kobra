// Escena mínima de React Three Fiber (módulo 29). Anda igual con React 18 + fiber 8 y React 19 + fiber 9.
import { useMemo, useRef } from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import type { Mesh } from 'three';

const VUELTAS_POR_SEGUNDO = 0.08;

function hayWebGL(): boolean {
  try {
    return Boolean(document.createElement('canvas').getContext('webgl2'));
  } catch {
    return false;
  }
}

function Pieza({ color, quieta }: { color: string; quieta: boolean }) {
  const malla = useRef<Mesh>(null);
  // Se mueve la malla por ref: un setState por cuadro volvería a renderizar React 60 veces por segundo.
  useFrame((_, delta) => {
    if (malla.current && !quieta) malla.current.rotation.y += delta * VUELTAS_POR_SEGUNDO * Math.PI * 2;
  });
  return (
    <mesh ref={malla} rotation={[0.4, 0.6, 0]}>
      <torusKnotGeometry args={[1, 0.32, 160, 24]} />
      <meshStandardMaterial color={color} roughness={0.35} metalness={0.2} />
    </mesh>
  );
}

export interface Escena3DProps {
  /** Qué muestra la escena, para lectores de pantalla y para cuando no hay WebGL. */
  descripcion: string;
  color?: string;
  alto?: number | string;
}

export function Escena3D({ descripcion, color = '#2f6fed', alto = 420 }: Escena3DProps) {
  const webgl = useMemo(hayWebGL, []);
  const quieta = useMemo(() => window.matchMedia('(prefers-reduced-motion: reduce)').matches, []);
  if (!webgl) return <p role="note">{descripcion}</p>;
  return (
    <div role="img" aria-label={descripcion} style={{ height: alto }}>
      <Canvas dpr={[1, 2]} camera={{ position: [0, 0, 5], fov: 45 }} frameloop={quieta ? 'demand' : 'always'}>
        <ambientLight intensity={0.6} />
        <directionalLight position={[4, 5, 3]} intensity={2.2} />
        <Pieza color={color} quieta={quieta} />
      </Canvas>
    </div>
  );
}
