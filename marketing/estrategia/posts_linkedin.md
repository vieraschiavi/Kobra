# Primeros 5 posts de LinkedIn · MV Kobra AI

Generados con `motor-contenido-mv` (Línea B Kobra + 1 de Línea A) y las fórmulas de gancho de `li-post`.

> **v2 (10/12/2026):** corregidas las afirmaciones que el código no respalda (50 en paralelo, ERP automático, "tus datos no salen"). Detalle en `ESTRATEGIA_DIGITAL.md` §0.1.

**Antes de publicar:**
- ⚠️ **Voz sin calibrar:** no existe `~/.claude/linkedin/voice.md`. Son borradores en rioplatense neutro. Pasame 3 posts tuyos y los reescribo con tu voz (`li-post` lo exige y tiene razón: un post con la voz equivocada es peor que ningún post).
- ⚠️ **Sin pasada de `li-human`:** el sistema de permisos de esta sesión bloqueó el humanizador, así que no hay puntaje. Están escritos sin rayas largas, sin comillas curvas, sin emojis y con largo de oración variado, pero leelos en voz alta antes de publicar.
- Completá `{{años}}` con tu dato real. No lo inventé.
- **El link siempre va en el primer comentario**, nunca en el cuerpo (LinkedIn le baja el alcance a los posts con links salientes).
- Todos los números de ejemplo son de **carteras sintéticas** y lo dicen. Cero datos de CASH.

| # | Línea | Gancho | Publicar | Primer comentario |
|---|---|---|---|---|
| 1 | B | #14 Pattern Interrupt (lanzamiento) | **Mar 15/12, 8:30 (UY)** | Video "La película" + `https://mvkobranzaia.com/pedir-demo?tipo=fundadores&utm_source=linkedin&utm_medium=organic&utm_campaign=fundadores-2027q1&utm_content=li-post-01` |
| 2 | A | #6 Insider Secret (grupo de control) | Vie 18/12, 8:30 | `https://mvkobranzaia.com/?utm_source=linkedin&utm_medium=organic&utm_campaign=fundadores-2027q1&utm_content=li-post-02#fundadores` |
| 3 | B | #15 Warning (promesa caída) | Mar 22/12, 8:30 | Pack de 30 mensajes de WhatsApp (cuando esté) |
| 4 | B | #11 Myth Bust (priorización) | Lun 4/1, 8:30 | Clip de 60 s de la priorización |
| 5 | B | #21 Direct Value (calculadora) | Mié 6/1, 8:30, **solo si la calculadora ya está en vivo** | Link a la calculadora con UTM |

UTM del primer comentario: `?utm_source=linkedin&utm_medium=organic&utm_campaign=fundadores-2027q1&utm_content=li-post-0N`

---

## Post 1 · Lanzamiento (Línea B)

```
Tengo un producto terminado, cero clientes y 5 cupos.

Durante {{años}} años trabajé en BI de cobranzas mirando el mismo problema desde adentro: la plata no se pierde en la primera llamada. Se pierde en la promesa que nadie vuelve a llamar el día que vence.

Así que construí MV Kobra AI.

Es un gestor de cobranza con IA que:
- primero decide a quién llamar, por probabilidad de pago × saldo
- sostiene hasta 50 conversaciones a la vez y negocia por WhatsApp
- registra cada promesa y, si vence sin pago, la pone primera para volver a llamarla
- se instala en tu propia máquina: el análisis de tu cartera no sale de tu empresa

Lo que todavía no tengo es un caso de estudio con nombre y apellido.

Por eso abro el Programa Clientes Fundadores: 5 estudios de cobranza, financieras o empresas con cobro recurrente, con un piloto de 30 días. Y la parte que más me importa: medimos contra un grupo de control de tu propia cartera. Si no mejora contra el control, no pagás el segundo mes.

Prefiero un piloto bien medido a diez testimonios lindos.

Si gestionás una cartera en Uruguay, Argentina o la región y querés uno de los cupos, escribime por privado. La demo grabada y la postulación están en el primer comentario.

#cobranzas #inteligenciaartificial #fintech
```

**Ganchos alternativos:**
1. #14 Pattern Interrupt: *Tengo un producto terminado, cero clientes y 5 cupos.* ← **el elegido:** es verdad, es raro de leer y explica la oferta.
2. #20 Walk-Away: *Dejé de esperar a tener clientes para mostrar lo que construí.*
3. #4 Before/After: *Hace {{N}} meses esto era una planilla. Hoy llama a 50 deudores a la vez.*

---

## Post 2 · El grupo de control (Línea A, marca personal)

```
Después de {{años}} años en BI de cobranzas, esto es lo que nadie pone en la propuesta de un proveedor de IA: contra qué te van a medir.

"Subimos el recupero un X%" no significa nada si no sabés contra qué.

Enero cobra distinto que diciembre. Una campaña de refinanciación mueve todo, y un cambio de tasa también. Si comparás antes contra después, le vas a dar al bot el crédito de cosas que hizo el calendario.

La forma honesta es aburrida.

Separás al azar una parte de la cartera que la herramienta no toca. Mismo período, mismo tramo de mora, mismo mix de saldos. Comparás contacto, promesas, cumplimiento y recupero. Y fijás esos KPIs por escrito antes de arrancar, no después de ver los números.

Es lo mismo que hacemos con cualquier modelo en producción: si no hay holdout, no hay resultado.

Por eso los pilotos de MV Kobra AI arrancan con grupo de control. Si no le gana al control, el cliente no paga el segundo mes.

Si estás evaluando un proveedor de IA para cobranza, el mío o cualquier otro, hacele primero esta pregunta: ¿cuál es el grupo de control?

#cobranzas #machinelearning #analytics
```

---

## Post 3 · La promesa caída (Línea B)

```
La promesa de pago es el momento más caro de la cobranza. Y casi nadie la mide.

Un ejemplo con números inventados (cartera sintética, como todas las que uso):

Un equipo consigue 100 promesas en la semana.
Se cumplen 60.
De las 40 que se caen, el gestor vuelve a llamar a tiempo a menos de la mitad, porque el lunes ya tiene la cola nueva encima.

Esa plata no está perdida. Está olvidada, que es peor, porque en el reporte aparece como "deudor que no paga".

Lo que funciona, con o sin IA:

1. Recordatorio el día anterior al vencimiento, no el día después.
2. Volver a gestionar la promesa caída dentro de las 24 horas.
3. Medir el cumplimiento de promesas por gestor, no solo las promesas conseguidas.

El punto 3 es el que más duele. Hay gestores que consiguen muchas promesas y cumplen pocas, y el ranking los premia igual.

En Kobra la promesa queda registrada y, si vence sin pago, pasa primera en la cola de recontacto. Pero aunque nunca uses Kobra, empezá por medirla.

En tu equipo, ¿quién es dueño de la promesa caída: el gestor que la consiguió o el que tiene la cola ese día?

#cobranzas #gestióndecobranza #datos
```

---

## Post 4 · Priorizar antes de llamar (Línea B)

```
Un bot que llama a toda la cartera por orden de antigüedad no es cobranza con IA. Es un discador más caro.

La IA que importa en cobranza decide antes de marcar.

Dos deudores con 20 días de atraso:
A debe $U 8.000 y tiene alta probabilidad de pagar si lo llamás esta semana.
B debe $U 3.000 y lleva tres promesas caídas.

Por antigüedad son iguales. Por valor esperado de recupero (probabilidad de pago × saldo), A va primero, por lejos. Y B quizá no necesita otra llamada: necesita un acuerdo en cuotas por WhatsApp que pueda cumplir.

Eso hace MV Kobra AI antes de llamar:
1. Estima la probabilidad de pago de cada deudor.
2. Ordena la cartera por valor esperado, no por días de mora.
3. Gestiona esa lista por voz o WhatsApp, y deja los casos difíciles a un gestor humano con copiloto.

Recién ahí llama: hasta 50 conversaciones a la vez.

Velocidad sin prioridad es gastar minutos más rápido.

¿Tu equipo hoy arranca el día por la cola más vieja o por la que más plata deja?

#cobranzas #inteligenciaartificial #riesgocrediticio
```

---

## Post 5 · La cuenta del costo por peso recuperado (Línea B, lead magnet)

```
Acá está la cuenta exacta para saber cuánto te cuesta cada peso que recuperás. Copiala.

Costo por peso recuperado = costo mensual del equipo de cobranza / pesos recuperados en el mes

En el costo del equipo van sueldos con cargas sociales, telefonía, sistema y supervisión. No solo el sueldo.

Ejemplo con una cartera sintética:
Equipo: $U 400.000 por mes
Recuperado: $U 2.000.000 por mes
Costo por peso recuperado: $U 0,20

Ahora la parte que casi nadie calcula: abrilo por tramo de mora.

En el tramo de 1 a 30 días ese número suele ser bajo. En el de más de 90 se dispara, porque cada peso pide muchas más gestiones. Si tu equipo reparte el tiempo parejo entre tramos, estás pagando caro justo donde menos rinde.

Con el número abierto por tramo ya podés decidir qué tramo automatizar primero, cuál derivar a un estudio y cuánto pagar por una herramienta sin perder plata.

Armé una calculadora que hace la cuenta por tramo y la compara con el costo de Kobra. Está en el primer comentario, sin registro.

¿Cuánto te da en el tramo de más de 90 días?

#cobranzas #finanzas #pymes
```

---

## Próximas semanas
Seguí con `/BATCH` del motor cada domingo. Pilares de la Línea B que todavía no se usaron: contactabilidad (horarios y canal), copiloto vs sin copiloto, ley y trato digno por país (Ley 2300 en CO, trato digno en AR), CxC y DSO para PyMEs B2B, "cómo instalamos Kobra sin que tus datos salgan de tu empresa".
