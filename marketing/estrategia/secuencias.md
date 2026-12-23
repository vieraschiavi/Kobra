# Secuencias de captación · MV Kobra AI

Tres flujos: **(1) DM de LinkedIn**, **(2) email frío**, **(3) nurture de quien pidió demo o bajó un lead magnet**.
Variables: `{{nombre}}`, `{{empresa}}`, `{{ciudad}}`, `{{segmento}}`, `{{dato_propio}}` (algo real que viste de esa empresa: un post, una noticia, la cantidad de gestores en LinkedIn).
Reglas: una idea por mensaje, una pregunta, cero números inventados, todo link con UTM, **baja visible en TODOS los emails** (no solo el primero) y cada baja registrada en el tracker (`estado=baja`). Ley 18.331 (UY) / 25.326 (AR).

> **v2 (10/12/2026):** corregidas las afirmaciones que el código no respalda ("50 en paralelo", "registra en tu sistema", "guiones que aprobás vos", "escala a un humano si se enoja", "cada llamada grabada", "reglas de cada país"), baja en los 4 toques y links a `?tipo=fundadores` para que el pedido llegue marcado como postulación. Detalle en `ESTRATEGIA_DIGITAL.md` §0.1.

---

## 1. LinkedIn: DM en 3 toques (después de que acepta la invitación)

| # | Cuándo | Objetivo |
|---|---|---|
| DM1 | Día 0 (acepta) | Abrir conversación sin vender |
| DM2 | Día 4 sin respuesta | Dar valor (pack de mensajes o calculadora) |
| DM3 | Día 10 sin respuesta | Pregunta de cierre, deja la puerta abierta |

**DM1: estudios de cobranza**
```
Gracias por conectar, {{nombre}}.

Trabajo en BI de cobranzas y estoy armando MV Kobra AI, un gestor con IA que llama y negocia por WhatsApp para estudios como {{empresa}}.

Una pregunta de colega, sin pitch: hoy ¿qué les cuesta más, llegar al deudor o que cumpla la promesa?
```

**DM1: financieras y cooperativas**
```
Gracias por conectar, {{nombre}}.

Vi {{dato_propio}}. Estoy trabajando en priorizar carteras de mora temprana por valor esperado de recupero (probabilidad de pago × saldo), en vez de llamar por antigüedad.

¿Ustedes hoy cómo deciden a quién llama primero el equipo?
```

**DM1: servicios con cobro recurrente (colegios, mutualistas, administradoras)**
```
Gracias por conectar, {{nombre}}.

Pregunta rápida: en {{empresa}}, cuando una cuota queda impaga, ¿quién hace el seguimiento? En muchos lugares lo hace administración "cuando puede", y ahí se pierde plata sin que nadie lo note.
```

**DM2 (sin respuesta, día 4)**
```
{{nombre}}, te dejo algo útil aunque no hablemos: armé 30 mensajes de cobranza por WhatsApp que no queman la relación con el cliente (recordatorio, promesa caída, cierre de acuerdo). ¿Te lo paso por acá?
```

**DM3 (sin respuesta, día 10)**
```
Último mensaje, prometido. Estoy buscando 5 clientes fundadores para un piloto de 30 días con grupo de control: si Kobra no mejora el recupero contra la parte de la cartera que no toca, no pagás el segundo mes.

Si no es el momento, cero drama. ¿Lo charlamos en febrero?
```

**Si responde con interés** → link de postulación (llega por mail marcado como Fundadores y con el origen): `https://mvkobranzaia.com/pedir-demo?tipo=fundadores&utm_source=linkedin&utm_medium=dm&utm_campaign=fundadores-2027q1`. Si ya cargaste Cal.com en `landing/marketing-config.js`, esa página ofrece además elegir el horario.
**Si responde "no"** → agradecer, marcar en el tracker y no volver a escribir.

---

## 2. Email frío: 4 toques en 14 días

Desde el **dominio secundario**. Texto plano, sin imágenes y **sin links en el email 1**.

### Tabla general

| # | Asunto (A / B) | Propósito | Timing | CTA | Condición |
|---|---|---|---|---|---|
| 1 | "{{empresa}} y las promesas caídas" / "Pregunta sobre la cobranza en {{empresa}}" | Abrir con el dolor del segmento | Día 0 | Responder 1 pregunta | Todos |
| 2 | "Re: {{asunto 1}}" (mismo hilo) | Prueba: video de 90 s | Día 3 | Ver el video | Sin respuesta |
| 3 | "30 mensajes de cobranza por WhatsApp" | Valor sin pedir nada | Día 7 | Responder "sí" para recibirlo | Sin respuesta |
| 4 | "¿Cierro tu carpeta, {{nombre}}?" | Cierre y oferta Fundadores | Día 14 | Agendar 20 min o responder "no" | Sin respuesta |

**Salida:** responde (positivo o negativo), agenda, se da de baja o rebota. **Supresión:** clientes, pilotos activos, gente con conversación abierta por LinkedIn (no dupliques el canal) y dominios de tu empleador y sus competidores directos hasta revisar el contrato.

### Email 1 (día 0)

**Asunto A:** {{empresa}} y las promesas caídas
**Asunto B:** Pregunta sobre la cobranza en {{empresa}}
**Preview:** Una pregunta, no una demo.

*Estudios de cobranza:*
```
Hola {{nombre}},

En la mayoría de los estudios que conozco, la plata no se pierde en el primer contacto: se pierde en la promesa que nadie vuelve a llamar el día que vence.

Estoy armando MV Kobra AI, un gestor con IA que primero decide a quién llamar, sostiene hasta 50 conversaciones a la vez, negocia por WhatsApp y registra cada promesa para volver a llamarla si vence.

¿Cómo hacen hoy el seguimiento de las promesas en {{empresa}}?

Martín Viera
Fundador, MV Kobra AI

Si no corresponde, respondé "no" y no te escribo más.
```

*Financieras y cooperativas (cambiar solo el párrafo 1):*
```
La mayoría de los equipos de mora temprana llama por antigüedad. El problema es que el deudor de 15 días con alta probabilidad de pago y saldo grande queda en la misma fila que el que no va a pagar nunca.
```

*Servicios recurrentes (cambiar solo el párrafo 1):*
```
En colegios, mutualistas y administradoras la cuota impaga la persigue administración "cuando puede". No hay nadie dedicado, y ahí la mora se vuelve incobrable sin que nadie lo decida.
```

### Email 2 (día 3, mismo hilo)
**Asunto:** Re: {{asunto 1}}
**Preview:** 90 segundos, grabación real sin cortes.
```
{{nombre}}, por si sirve verlo en vez de leerlo: una llamada real del agente negociando un acuerdo en cuotas, sin cortes y con datos sintéticos (90 segundos).

{{link video con utm_source=email&utm_medium=outbound&utm_content=mail2}}

Si te hace ruido algo de cómo habla, contame. Ese feedback me sirve más que una demo.

Martín

Si no corresponde, respondé "no" y no te escribo más.
```

### Email 3 (día 7)
**Asunto:** 30 mensajes de cobranza por WhatsApp
**Preview:** Gratis, sin demo de por medio.
```
Hola {{nombre}},

Armé un pack con 30 mensajes de cobranza por WhatsApp para recordatorio, promesa caída, acuerdo en cuotas y cierre, escritos para no quemar la relación con el cliente. También van 3 guiones de llamada.

Si te sirve para el equipo de {{empresa}}, respondé "sí" y te lo mando. Sin demo ni llamada de por medio.

Martín

Si no corresponde, respondé "no" y no te escribo más.
```

### Email 4 (día 14)
**Asunto:** ¿Cierro tu carpeta, {{nombre}}?
**Preview:** Último mail, con una propuesta concreta.
```
{{nombre}}, último mail.

Busco 5 clientes fundadores para un piloto de 30 días: separamos al azar una parte de la cartera que Kobra no toca y comparamos contacto, promesas y recupero. Si no mejora contra ese control, no pagás el segundo mes.

¿Te sirven 20 minutos esta semana o la próxima? Si no es el momento, respondé "no" y cierro la carpeta.

Martín
MV Kobra AI · mvkobranzaia.com
```
(El email 4 ya ofrece responder "no": vale como baja. Registrala igual en el tracker.)

### Diagrama del flujo
```
[Prospecto en lista] --> Email 1 (día 0)
        |
   ¿Respondió? --Sí--> [SALIDA → conversación / agenda]
        | No
        v
   Email 2 (día 3, mismo hilo) --> ¿Click en el video? --Sí--> DM en LinkedIn (si están conectados) + Email 4 adelantado al día 8
        | No
        v
   Email 3 (día 7) --> ¿Respondió "sí"? --> envío del pack --> [SALIDA → Nurture §3]
        | No
        v
   Email 4 (día 14) --> [SALIDA: fin de secuencia; reintento en 90 días con otro ángulo]
```

### Benchmarks orientativos (email frío B2B, no son datos propios)
Respuesta acumulada en 4 toques: 2-6% · respuestas positivas: 30-50% de las respuestas · bajas <1% · rebote <2% (si pasás 3%, frená y limpiá la lista).
Las aperturas no son confiables (la privacidad de Apple las infla): optimizá por **respuestas**.

### Tests A/B (uno por vez, ≥100 envíos por variante)
1. **Asunto del email 1:** dolor ("promesas caídas") vs pregunta ("Pregunta sobre la cobranza en…"). Métrica: respuesta.
2. **Gancho del párrafo 1:** promesa caída vs priorización por valor esperado. Métrica: respuesta positiva.
3. **CTA del email 4:** "20 minutos" vs "¿te mando el resultado de un piloto cuando lo tenga?". Métrica: demos agendadas.

---

## 3. Nurture: pidió demo, usó la calculadora o bajó un lead magnet

Herramienta: Brevo o Resend. Disparador: alta desde un formulario con `fuente`.

| # | Asunto | Propósito | Timing | CTA | Condición |
|---|---|---|---|---|---|
| N1 | "Tu [pack/cálculo] + cómo seguimos" | Entregar lo prometido + agenda | Inmediato | Agendar demo | Todos |
| N2 | "Lo que miro primero en una cartera" | Autoridad: priorización | Día 2 | Responder con su cuello de botella | No agendó |
| N3 | "¿Y si la IA trata mal a mis clientes?" | Objeción principal | Día 5 | Ver 3 llamadas reales | No agendó |
| N4 | "Quedan {{cupos}} cupos de fundador" | Oferta | Día 9 | Agendar | No agendó |

**Salida:** agenda una demo → pasa al flujo post-demo (one-pager + propuesta de piloto en 24 h).

### N1 (inmediato)
**Asunto:** Tu {{recurso}} + cómo seguimos
**Preview:** Acá está, y una propuesta de 20 minutos.
```
Hola {{nombre}},

Acá tenés {{recurso}}: {{link}}

Si querés verlo funcionando sobre una cartera parecida a la tuya (con datos sintéticos, nunca los tuyos sin permiso), elegí un horario de 20 minutos: {{link agenda con utm_medium=nurture}}

Martín
```

### N2 (día 2)
**Asunto:** Lo que miro primero en una cartera
**Preview:** No es la antigüedad.
```
{{nombre}}, una cosa que aprendí trabajando en BI de cobranzas:

La pregunta útil no es "¿quién debe más?" ni "¿quién debe hace más tiempo?". Es "¿cuánto espero recuperar si llamo a esta persona hoy?": probabilidad de pago × saldo.

Ordenar así cambia a quién llama tu equipo a las 9 de la mañana. Es lo primero que hace Kobra antes de marcar un número.

¿Cuál es hoy tu cuello de botella: contactar, negociar o que cumplan?

Martín
```

### N3 (día 5)
**Asunto:** ¿Y si la IA trata mal a mis clientes?
**Preview:** Es la pregunta correcta. Escuchá 3 llamadas.
```
Es la objeción que más escucho, y es la correcta.

Por eso en Kobra:
- el descuento máximo y las cuotas los fijás vos: el agente nunca ofrece más,
- aplica franja horaria, feriados, topes de frecuencia y lista de No Contactar (viene configurado para Uruguay y se ajusta por país con tu asesor legal),
- si el deudor pide hablar con una persona, cierra con cortesía y te deja la gestión marcada,
- y cada gestión queda en un log de auditoría a prueba de alteraciones.

Tres llamadas reales con datos sintéticos, sin cortes: {{link}}

Martín
```

### N4 (día 9)
**Asunto:** Quedan {{cupos}} cupos de fundador
**Preview:** Piloto de 30 días con grupo de control.
```
{{nombre}}, te cuento la propuesta concreta:

Piloto de 30 días del plan Pro al precio del Básico, con setup incluido y precio fijo en pesos por 12 meses.

Medimos contra un grupo de control de tu propia cartera. Si no mejora, no pagás el segundo mes. A cambio te pido un caso de estudio con los números.

Quedan {{cupos}} de 5: {{link postulación: /pedir-demo?tipo=fundadores con utm_medium=nurture}}

Martín

Si no corresponde, respondé "no" y no te escribo más.
```

### Benchmarks orientativos (nurture B2B)
Apertura 20-30% · CTR 3-7% · conversión a demo 2-5% · bajas <0,5%.

---

## 4. Seguimiento post-demo (24 h después)

```
{{nombre}}, gracias por el tiempo de hoy.

Resumen de lo que vimos: {{3 bullets con SU problema, no con features}}.
Propuesta de piloto: {{segmento de cartera}}, 30 días, grupo de control del {{%}}, KPIs: contacto, promesas, cumplimiento y recupero.
Adjunto el one-pager y la memoria técnica.

¿Lo arrancamos el {{fecha}}?

Martín
```

---

## Checklist de configuración (sin herramienta conectada)
1. Crear la automatización en la herramienta elegida con disparador = alta en lista con `fuente`.
2. Cargar los emails con los delays de las tablas.
3. Condición de salida = agenda en Cal.com (webhook a la herramienta o marca manual).
4. Supresiones: clientes, pilotos, conversaciones abiertas, bajas.
5. UTM en cada link y registro semanal de los KPIs en el tracker.
