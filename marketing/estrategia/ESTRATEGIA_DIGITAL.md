# Estrategia digital MV Kobra AI · mvkobranzaia.com

**Ventana:** 90 días, lunes 14/12/2026 → domingo 14/03/2027 (termina antes de Semana de Turismo, 22-26/3).
**Objetivo:** pasar de "cero clientes públicos" a **7 pilotos iniciados y 2 clientes pagos** con casos de estudio publicables.
**Canales:** LinkedIn (motor principal), email (outbound + nurture), WhatsApp, web/SEO, alianzas. Pago recién en el mes 3.
**Base:** pack de marketing (`campaign-plan`, `email-sequence`, `seo-audit`, `competitive-brief`) + tu `motor-contenido-mv` (Línea B Kobra), que manda en el contenido.

> **Versión 2 (10/12/2026).** Revisada contra el código de Kobra, contra la web y con las herramientas de MV Cliente IA. Lo que cambió y por qué está en la sección **0.1**. Lo que ya está hecho en la web está marcado ✅ en §1.1 y §12.

## 0.1 Qué cambió en la v2

**1. Once afirmaciones del material no son ciertas tal como están escritas, y seis estaban publicadas en la web.** Se verificó cada afirmación de los posts, los mails y la web contra el código. Las que fallan:

| Se decía | Qué hace el producto hoy | Cómo decirlo |
|---|---|---|
| "24/7", "sin dormir nunca" | La campaña automática bloquea fuera de la franja horaria (por defecto lun-sáb 9-20), feriados y topes | "Todo el horario que permite tu política de contacto" |
| "Llama hasta 50 deudores en paralelo" | 50 conversaciones simultáneas **por servidor** (configurable); la campaña automática dispara hasta 50 contactos por corrida, una corrida por hora | "Hasta 50 conversaciones a la vez por servidor" |
| "Se conecta a Avaya, Genesys, Cisco, Asterisk/3CX" | El agente llama **solo por Twilio**. Avaya es un puente SIPREC **de escucha** para el copiloto. Genesys/Cisco/Asterisk/3CX: no hay código | "El agente llama por Twilio; el copiloto escucha centrales con SIPREC (Avaya incluido)" |
| "Tus datos no salen de tu empresa", "sin internet", "¿y si se cae internet? corre en tu máquina" | Scoring, priorización y registro corren offline. **Voz, WhatsApp y la IA que redacta usan internet** y la conversación pasa por Twilio y por el proveedor de IA (con cuentas a nombre del cliente) | "El análisis de la cartera corre en tu máquina; voz, WhatsApp e IA usan internet con cuentas a tu nombre" |
| "Registra cada promesa en tu sistema y la vuelve a gestionar a tiempo" | Registra la promesa; si **vence** sin pago, la pone primera en la agenda. No hay recordatorio **antes** del vencimiento. La fecha de compromiso es hoy + 3 días. El envío al ERP es manual (salvo los pagos del portal) | "Registra cada promesa y, si vence sin pago, la pone primera para volver a llamarla" |
| "Manda el link de pago" | El agente lo **dice**, pero el link sale del portal de pagos, no de la conversación | "El deudor paga desde el portal, con link o QR" |
| "Escala a un humano cuando lo pide o se enoja" | Si lo **pide**: cierra con cortesía y deja la gestión marcada. Con enojo: se disculpa y sigue. No transfiere en vivo | "Si pide una persona, cierra y te deja la gestión marcada" |
| "Cada llamada queda grabada" | No graba (no pide grabación a Twilio). Sí hay log de auditoría inalterable | "Cada gestión queda en un log de auditoría a prueba de alteraciones" |
| "Los guiones los aprobás vos" | Los guiones están en el código; con IA la frase se reescribe y solo se controlan los números | "El descuento máximo y las cuotas los fijás vos: nunca ofrece más" |
| "Respeta las reglas de cada país", "Ley 2300 (CO)" | Franja, feriados, topes y No Contactar con la **política de Uruguay**; los otros países tienen feriados fijos, sin traslados ni Ley 2300 | "Viene configurado para Uruguay y se ajusta por país con tu asesor legal" |
| Grupo de control, Abitab/Redpagos, demo interactiva pública | **No existen en el producto** | El control se hace a mano (el grupo de control no se carga en Kobra); los otros dos, no mencionarlos |

Ya corregido en la web (esta rama) y en los posts y mails v2. **Regla nueva:** antes de publicar una capacidad, que esté en el código.

**2. Los cuatro puntos del pricing que no coincidían con el cobro: decididos y resueltos (10/12/2026).**
- **La IA la pone cada cliente, a elección** (decisión del 10/12/2026, para que tu factura no dependa de cuánto use cada uno). En Configuración elige Claude, ChatGPT, Gemini o Grok, carga su clave, elige el modelo y actualiza la lista de modelos vigentes. El consumo lo paga directo a su proveedor, sin recargo tuyo. La web lo dice en la tarjeta del Pro y bajo los planes. La transcripción de audio (Whisper) usa una clave de OpenAI.
  - El circuito de "IA puesta por vos" (`/gateway/llm`, `/gateway/transcribir`) quedó construido y **apagado para todos los planes**. Solo se prende para un cliente puntual emitiéndole a mano una licencia con `apis_incluidas`, con presupuesto mensual y ritmo por licencia. Sirve si algún día lo vendés aparte, con precio.
- **Voz:** la voz neural (Polly vía Twilio) está lista, pero minutos y voz los cobra Twilio en la cuenta del cliente. La tarjeta ahora lo dice así, en vez de "incluida".
- **Starter cobra el soporte:** la compra son US$690 de licencia + US$49 del primer mes; los meses siguientes se pagan con el botón "Pagá el mes de soporte" (US$49, 30 días). Ese pago no emite licencia: avisa al dueño y le manda el comprobante al cliente. Si usás links de pago en vez del Access Token, el de Starter tiene que ser por US$739 y hace falta uno nuevo para `soporte_starter`.
- **"/mes" es un pago único por 30 días** (MercadoPago, sin débito automático). La FAQ lo dice así.
- **No hay excedente por gestión:** al llegar al cupo, el plan corta (Pro incluido). El que necesita más pasa a Enterprise.

**3. La web dejó de perder leads y empezó a medir** (✅ hecho en esta rama, ver §1.1). Auditor de marketing de MV Cliente IA sobre mvkobranzaia.com: **45/100 hoy → 57/100 con esta rama** (SEO 80→100, técnica 60→100). Los 43 puntos que faltan son medición, píxel, redes y WhatsApp: dependen de datos que solo tenés vos y se cargan en un solo archivo (`landing/marketing-config.js`).

**4. Atribución sin depender de GA4.** Cada formulario (pedir demo, Fundadores, consulta) manda la UTM con la que llegó el visitante (se guarda 30 días): llega en el mail ("Origen: linkedin/dm/fundadores-2027q1 · pieza li-post-03") y queda en el registro de pedidos. Sin UTM, el origen sale del sitio del que vino la visita (`google/organic`, `linkedin/social`, `gmail/email`, `{dominio}/referral`); "directo" queda solo para el que tecleó la dirección. El tablero semanal de §9 puede contar demos por canal desde el día 1.

**5. El tiempo no alcanza para el volumen de email asumido.** Armar a mano un prospecto verificado (empresa, decisor, mail corporativo) lleva del orden de 5-10 minutos (estimación). 150 prospectos por semana son 12-25 h, más que las 7-8 h de toda la rutina. Opciones: (a) subir a 10-12 h por semana durante enero, (b) bajar el email frío a ~50 nuevos por semana y priorizar LinkedIn, o (c) las dos. Recalibrar el funnel en la semana 4 con este dato real. Las **búsquedas por segmento ya armadas** (`busquedas_prospectos.md`) recortan la parte de buscar, no la de verificar.

**6. Horarios de demo.** Martes y jueves de 18 a 20 h deja afuera al decisor de un estudio o una financiera, que trabaja de 9 a 18. Sumar 8:30 y 13:00 en Cal.com.

**7. Baja en todos los mails, no solo en el primero.** Ley 18.331 (UY) y 25.326 (AR): mecanismo explícito para darse de baja **y registrarlo** (columna `estado=baja` del tracker). Ya agregado en la v2 de las secuencias.

**8. Herramientas de MV Cliente IA: cuáles sí y cuáles no.**
- ✅ **Auditor de marketing** (`cliente_ia/marketing.py`): correrlo cada mes contra la web y contra 2 competidores.
- ✅ **Búsquedas por segmento** (`cliente_ia/busqueda_social.py`): links de LinkedIn, Facebook, buscador y foros por sector y país. Ya generadas en `busquedas_prospectos.md`.
- ⚠️ **Pipeline de mensajes** (`cliente_ia/pipeline.py`): sin clave de IA los prospectos son **inventados**; sirve solo como borrador de plantillas. Nunca escribirle a un contacto que salió de ahí sin verificarlo.
- ❌ **Envío automático por LinkedIn (Unipile) y `/api/automatizar`** (500 mails sin pausa ni baja): viola los términos de LinkedIn y la regla de "todo manual" de esta estrategia. No usar.

**9. El post 5 depende de una calculadora que todavía no existe.** Se mantiene condicionado ("solo si la calculadora ya está en vivo"); para el 6/1 hay que construirla en las semanas 3-4.

**10. Para que el grupo de control no dependa de una planilla**, el producto necesita un módulo de piloto (asignación aleatoria con semilla y estratificada por tramo y saldo, exclusión automática del grupo de control en la campaña y reporte comparativo con intervalo de confianza). Hasta que exista, el control se hace **no cargando** ese grupo en Kobra. Prioridad alta antes del 2.º piloto.

> Reglas que se mantienen de tu motor: una sola identidad (vos, Martín, como fundador), **cero datos reales de CASH**, demos con data 100% sintética, español rioplatense, nada de automatizaciones que violen las reglas de LinkedIn.

---

## 0. Resumen ejecutivo (leé solo esto si tenés 2 minutos)

1. **El producto está; la máquina comercial no.** El sitio vendía bien la idea, pero no medía nada, el buzón terminaba en `mailto` y prometía cosas que el producto no hace (ver §0.1). ✅ En esta rama: buzón y Fundadores por API con UTM, FAQ, Programa Fundadores, robots/sitemap/JSON-LD, analítica, WhatsApp y agenda listos para prender. Falta lo que solo vos tenés: IDs, número de WhatsApp, link de agenda y email de dominio.
2. **El hueco de mercado es real.** Los competidores con plata (Colektia, Altur, Domu, Belvo, InDebted) apuntan a bancos y fintechs grandes; los horizontales no-code (Dapta) no son de cobranza. **En Uruguay casi no hay nadie** (hiSofi nació acá y se fue a Brasil). Kobra se posiciona como **el gestor de cobranza con IA para PyMEs, estudios de cobranza y servicios con cobro recurrente del Río de la Plata**: precio público desde US$99, se instala en tu máquina, llama por Twilio con una cuenta a tu nombre y **primero decide a quién llamar, después llama**.
3. **La palanca más fuerte es el fundador.** Sos coordinador de BI en cobranzas: hablás el idioma del comprador mejor que cualquier vendedor de voicebots. LinkedIn personal + outbound manual + email frío desde un dominio secundario, con la oferta **"5 Clientes Fundadores"** (piloto de 30 días **con grupo de control** a cambio de caso de estudio).
4. **Metas salidas de un modelo, no inventadas** (`modelo/funnel.py`, ver §9): escenario base 24 demos → 7 pilotos → 2 pagos dentro de la ventana; pesimista 7 → 1 → 0,2. Se recalibra con datos reales en la semana 4.
5. **Costo mínimo:** ~US$30-60/mes en herramientas. Pago (Google Ads) recién en la semana 10, si la medición y la landing ya convierten.

---

## 1. Diagnóstico

### 1.1 El sitio (relevado el 10/12/2026 con fetch + `curl` del HTML)

| Qué | Estado | Impacto en captación |
|---|---|---|
| Title, meta description, Open Graph, Twitter card, canonical, hreflang ES/PT/EN | ✅ Bien resueltos | Base SEO sana; los links se ven bien compartidos en LinkedIn/WhatsApp |
| Hero "Tu cobranza gestionando 24/7, sin sumar gestores" + métricas 24/7 · 50× · 3 canales | ⚠️ Claro, pero "24/7" contradice la franja horaria del producto | ✅ Cambiado a "Cobrá más sin sumar gestores" + métricas 50 conversaciones · P×$ · 3 canales |
| Precios públicos (Básico US$99, Starter US$690+49, Pro US$349, Enterprise desde US$1.500) | ✅ Diferencial | Casi ningún competidor publica precio. Explotarlo |
| "La película" (demo grabada sin cortes) | ✅ Activo valioso | Cortarla en clips (§5.E) |
| **Analítica** (GA4, GTM, pixel LinkedIn/Meta, Clarity) | ✅ Lista para prender en `landing/marketing-config.js` (vacío = no carga) + UTM propia en cada lead | Falta cargar los IDs |
| `robots.txt` y `sitemap.xml` | ✅ Hechos (con /pt/ y /en/) | Dar de alta el sitemap en Search Console |
| Datos estructurados (JSON-LD) | ✅ Organization + SoftwareApplication con precios + FAQPage, en 3 idiomas, generados del FAQ visible | — |
| Formulario de contacto | ✅ Va por `/api/solicitar-demo`: llega por mail con la UTM de origen y queda registrado | — |
| Email de contacto | ⚠️ Gmail personal | Resta credibilidad frente a financieras y estudios grandes |
| WhatsApp, agenda online (Cal.com/Calendly), teléfono | ✅ Botón flotante de WhatsApp y links de agenda (con UTM) listos; aparecen al cargar el número y el link | Falta el número y el link |
| Redes (LinkedIn, YouTube) | ✅ Links en el pie, aparecen al cargar las URLs | Falta cargar las URLs |
| Reseñas: "Todavía no tenemos clientes públicos" | ✅ Sección **Programa Clientes Fundadores** con cupos reales ("quedan X de 5") y postulación propia | Confirmar la oferta (§6) antes de mergear |
| Mensaje partido | ✅ Unificado: "Cobrá más sin sumar gestores. Primero decide a quién llamar…"; descripción en 147 caracteres | — |
| Plan Pro "US$349/mes + uso" | ⚠️ El costo por uso no está visible | Publicar la tarifa por gestión extra |
| Cobro en pesos "al tipo de cambio del día" | ⚠️ Fricción | Ofrecer precio fijo en $U por 12 meses a fundadores |
| Lead magnet, blog, casos, FAQ | ⚠️ FAQ ✅ (8 preguntas verificadas). Lead magnets y calculadora: pendientes | Calculadora para las semanas 3-4 (la necesita el post 5) |

### 1.2 Competencia (brief rápido)

| Jugador | Foco | Lo que hace bien | Por dónde le gana Kobra |
|---|---|---|---|
| **Colektia** (Chile, 11 países, ronda de US$9M) | Omnicanal para financieras medianas/grandes | Escala, marca regional | Precio público y entrada PyME; on-prem; Río de la Plata |
| **Altur** (YC S25, México) | Agentes de voz/texto para bancos | Tracción en MX | No compite en PyME ni en UY/AR |
| **Domu** (YC) | Grandes bancos y aseguradoras | Logos enterprise | Ídem: segmento distinto |
| **Belvo AI Collections** | Voz + WhatsApp sobre su red open finance (BR/MX) | Datos bancarios | Kobra no depende de open finance; funciona con tu ERP |
| **InDebted** | Agencia digital (reemplaza al estudio) | Modelo "te cobramos nosotros" | Kobra **potencia** al estudio de cobranza en vez de reemplazarlo: el estudio es cliente, no competidor |
| **Dapta** | Plataforma no-code de agentes (ventas, cobranza, etc.) | SEO agresivo en español, muchos artículos | Kobra es vertical: priorización por valor esperado, ley local, CxC, imputación |
| **Recordia** (Colombia) | Voicebots de cobranza | Foco CO | Sin presencia en UY/AR |
| **hiSofi** (origen UY, hoy Brasil) | Cobranza corporativa conversacional | Historia local | Ya no opera desde UY |

**Diferenciales a repetir en todo el contenido:**
1. **Prioriza antes de llamar:** probabilidad de pago × saldo, neto del descuento = valor esperado de recupero (columna `valor_esperado_recupero`). Los voicebots llaman a todos por igual.
2. **El análisis de tu cartera se queda en tu casa:** instalador Windows o carpeta portable; scoring y priorización sin internet. Voz, WhatsApp e IA usan internet con cuentas a tu nombre (Twilio y el proveedor de IA que elijas).
3. **Habla con lo que ya tenés:** el agente llama por Twilio; el copiloto escucha centrales con SIPREC (Avaya incluido); ERP por CSV, Excel, API o SQL.
4. **Precio público y sin permanencia**, pago directo y sin reventa de minutos.
5. **Medición honesta:** piloto con grupo de control (ningún competidor lo ofrece de entrada).
6. **A sumar (roadmap, no existe hoy):** imputación de pagos por **Abitab/Redpagos**. En Uruguay mucho deudor paga en efectivo por red de cobranza, y ningún competidor lo menciona. **No mencionarlo en el material** hasta que esté construido.

---

## 2. Objetivo y metas

**Objetivo SMART:** al 14/03/2027, **7 pilotos iniciados y 2 clientes pagos** (escenario base) de los segmentos P1/P2, con al menos **2 casos de estudio** publicables con permiso del cliente.

| Meta (90 días) | Pesimista | **Base** | Optimista |
|---|---|---|---|
| Demos realizadas | 7 | **24** | 50 |
| Pilotos iniciados | 1 | **7** | 19 |
| Clientes pagos dentro de la ventana* | 0,2 | **2** | 8 |
| MRR al cierre (ref. plan Pro US$349) | ~US$74 | **~US$775** | ~US$2.783 |

\* Solo cuentan los pilotos que terminan sus 30 días antes del 14/03. Los iniciados en marzo convierten en abril.

**Lectura de BI:** con estas tasas, el cuello de botella es **demo → piloto (30%)**. Subirlo a 45% con la oferta de fundadores rinde más que duplicar el volumen de mails. Por eso la oferta (§6) pesa tanto como los canales.

**Metas secundarias:** 1.000 seguidores en tu perfil + 200 en la página de empresa, 150 contactos en la lista de email (opt-in), 1.500 visitas/mes al sitio en marzo, 5 alianzas firmadas.

---

## 3. Público objetivo (ICP) y prioridades

| Prioridad | Segmento | Decisor | Dolor principal | Plan de entrada | Dónde encontrarlo |
|---|---|---|---|---|---|
| **P1** | **Estudios de cobranza / recupero tercerizado** (UY, AR, después CO/MX) | Socio o dueño | Cada gestor nuevo es costo fijo; baja contactabilidad; comisión por recupero | Pro | Google Maps ("estudio de cobranza Montevideo/Córdoba/Rosario"), LinkedIn, cámaras |
| **P1** | **Financieras chicas, cooperativas de ahorro y crédito, casas de crédito retail** | Gerente de créditos y cobranzas | Mora temprana que se pudre; equipo chico; promesas que nadie re-llama | Pro → Enterprise | Registro de empresas administradoras de crédito del BCU, padrón de cooperativas (INACOOP), LinkedIn ⚠️ ver riesgo §11.1 |
| **P2** | **Servicios con cobro recurrente:** colegios privados, emergencias móviles y mutualistas, clubes, administradoras de edificios y alquileres, ISP y cable chicos, gimnasios | Gerente administrativo o financiero | No tienen equipo de cobranza; la administración llama "cuando puede" | Básico → Pro | Listados públicos (MEC, MSP), LinkedIn, contadores |
| **P2** | **Distribuidoras y PyMEs B2B con cuentas por cobrar** | CFO o contador | DSO alto, antigüedad de saldos en Excel, pagos duplicados | Básico + módulo CxC | Estudios contables, integradores de ERP |
| **P3** | Fintech / BNPL en MX, CO, PE | Head of Collections | Escala | Pro/Enterprise | Solo inbound: ahí la competencia está financiada |
| Fuera por ahora | Bancos y organismos públicos | — | — | — | Licitaciones piden antigüedad (p. ej. un pliego del BHU exige más de 3 años en gestión de cobranzas) |

**Perfil en una línea (formato campaign-plan):**
> *Socio de un estudio de cobranza de 5-30 gestores en Uruguay/Argentina que quiere recuperar más sin sumar sueldos y teme que la IA le queme la relación con el deudor. Descubre soluciones por recomendación, LinkedIn y WhatsApp, y le importa más el recupero neto por gestor que la tecnología.*

---

## 4. Mensajes

**Mensaje central:** *"Cobrá más sin sumar gestores. Primero decide a quién llamar; después llama, negocia y registra cada promesa."* (sin "24/7": el producto respeta la franja horaria de tu política de contacto).

| Mensaje de apoyo | Prueba (solo lo verificable hoy) |
|---|---|
| **Capacidad sin costo fijo:** hasta 50 conversaciones a la vez por servidor, todo el horario que permite tu política de contacto | Dato de producto + video "La película" |
| **Prioriza por plata, no por orden alfabético:** valor esperado de recupero por deudor | Demo con cartera sintética; proyección validada con tramo ciego |
| **El análisis se queda en tu casa:** instalación local o portable, scoring sin internet, sin intermediario de pagos | Ley 18.331 / LGPD; memoria técnica exportable |
| **Empezás con US$99 y sin permanencia** | Precios públicos en la web |
| **Lo hizo alguien que vive la cobranza por dentro** | Tu trayectoria en BI de cobranzas: `{{años}}` años (completar, no inventar) |

**Objeciones y respuestas**

| Objeción | Respuesta |
|---|---|
| "La IA me va a maltratar a los clientes" | El descuento máximo y las cuotas los fijás vos; franja horaria, feriados, topes y No Contactar; si el deudor pide una persona, cierra y te deja la gestión marcada. Mirá la película antes de decidir. |
| "No tienen clientes de referencia" | Correcto, y por eso existe el Programa Fundadores: piloto con grupo de control, y si no mejora contra el control, no pagás el segundo mes. |
| "Mi central es vieja" / "Mi sistema es un Excel" | El agente llama por Twilio, sin tocar tu central; el copiloto escucha centrales con SIPREC. CSV y Excel están soportados. |
| "Precio en dólares" | Precio fijo en pesos por 12 meses para fundadores. |
| "¿Y si se cae internet?" | El análisis y la cartera siguen andando en tu máquina; las llamadas y el WhatsApp esperan a que vuelva la conexión. |

**Tono por canal:** LinkedIn = colega que sabe de cobranza (datos, sin hype); email = corto, 1 idea, 1 pregunta; WhatsApp = directo, con audio si el prospecto lo usa.

---

## 5. Canales

### A. LinkedIn: motor principal (esfuerzo alto, costo ~0)

**A1. Perfil personal (semana 1):**
- Titular: `Fundador de MV Kobra AI · Cobranza con IA para PyMEs y estudios · BI y ML aplicado a cobranzas`
- Banner con la frase del hero + "Programa Clientes Fundadores: 5 cupos".
- Sección *Destacado*: (1) video de "La película" de 60-90 s, (2) calculadora de ROI, (3) link a pedir demo.
- Modo creador activado; botón de perfil "Visitar sitio web" → `mvkobranzaia.com/?utm_source=linkedin&utm_medium=perfil`.

**A2. Página de empresa "MV Kobra AI":** crearla, que tu cargo apunte ahí y repostear desde ella. Activar la newsletter de LinkedIn "Cobranza en datos" (mensual).

**A3. Contenido:** usa la cadencia de tu `motor-contenido-mv`, sin agregar carga:

| Día | Pieza | Línea |
|---|---|---|
| Lun | Post LinkedIn (cobranza + ML, perfil BI) | A |
| Mié | Post LinkedIn B2B Kobra (problema → insight → CTA suave) | B |
| Vie | Alternar A/B; 1 de cada 3 es un clip de video nativo | A/B |

Pilares de la Línea B: promesas caídas · contactabilidad · priorización por valor esperado · copiloto vs sin copiloto · ley y trato digno por país · CxC y DSO. **Link siempre en el primer comentario**, nunca en el cuerpo. Los 5 primeros posts ya están escritos en `contenido/posts_linkedin.md`.

**A4. Social selling (outbound manual):**
- **15-20 invitaciones por día hábil (≤100/semana).** Sin Premium, las notas personalizadas en invitaciones están muy limitadas: invitá sin nota y escribí el DM cuando acepten.
- Cadencia de 3 toques por DM (textos en `contenido/secuencias.md`).
- **15 minutos por día comentando** posts de gerentes de cobranza y créditos de la región. Comentarios con dato o experiencia, nunca "¡Excelente aporte!".
- Opcional: **Sales Navigator** en prueba gratis de 30 días desde la semana 4, para filtrar por cargo, rubro y país.
- ❌ **Nada de Expandi, Dux-Soup, scrapers ni bots de autoconexión**: violan los términos y arriesgan la cuenta, que es tu activo principal.

### B. Email (esfuerzo medio, costo bajo)

**B1. Infraestructura (semana 1, arranque en la semana 4):**
- **Dominio secundario** para el frío (p. ej. una variante de `mvkobra…`), así no quemás la reputación de `mvkobranzaia.com`. Que redirija al sitio principal.
- 1-2 casillas en Google Workspace con SPF, DKIM y DMARC; **3 semanas de warm-up**; tope de 30 envíos nuevos por día por casilla.
- Mails en texto plano, sin imágenes ni links en el primer toque, con línea de baja ("si no corresponde, respondé 'no' y no te escribo más").
- Herramienta: arrancá con Gmail + una planilla (gratis). Si pasás de 150 mails por semana, una herramienta de secuencias (Instantly, Smartlead, lemlist).
- **Listas:** construidas a mano desde fuentes públicas (BCU, INACOOP, Google Maps, webs de cada empresa) y LinkedIn. **No comprar bases.** Solo direcciones corporativas, identificándote y con baja fácil (Ley 18.331 en UY; LGPD en BR; cada país tiene la suya). Esto no es asesoramiento legal: validalo con un abogado antes de escalar.

**B2. Tres flujos** (copys completos en `contenido/secuencias.md`):
1. **Outbound frío**, 4 toques en 14 días, por segmento.
2. **Nurture para quien pidió demo o bajó un lead magnet**, 4 toques: agenda → caso → objeción → oferta fundadores.
3. **Newsletter mensual "Cobranza en datos"** (email + LinkedIn): 1 insight, 1 plantilla, 1 novedad de Kobra.

Herramienta para 2 y 3: Brevo o Resend (tenés Resend conectado en esta sesión; se puede automatizar más adelante si lo pedís).

### C. WhatsApp (esfuerzo bajo, impacto alto en LATAM)

- Botón flotante "Hablá con nosotros" (`wa.me/…` con mensaje precargado y UTM) en la web y en la firma de email.
- WhatsApp Business con catálogo (los 4 planes), respuestas rápidas y mensaje de ausencia.
- **Demo interactiva, tu arma secreta (hay que construirla: hoy no existe, los endpoints de demo son solo para el administrador):** *"Negociá con Kobra"*. El prospecto le escribe al agente, que hace de gestor con una deuda **sintética**. Y su versión de voz, *"Recibí la llamada"*: deja su número y en 60 segundos lo llama el agente. Eso resuelve el "no hay demo abierta", demuestra el producto en vez de describirlo y deja el lead registrado. Ponele límite de uso por número y consentimiento explícito.

### D. Web y SEO

**D1. Arreglos rápidos (semana 1, por orden de impacto).** ✅ Hechos en esta rama: 1 (lista para prender), 2, 4 (listos para prender), 5, 6, 7, 8 (FAQ; sin excedente por gestión, decidido) y 9 (listos para prender). Falta 3 (email de dominio) y cargar los datos en `landing/marketing-config.js`:
1. GA4 + Google Search Console + LinkedIn Insight Tag (+ Microsoft Clarity, gratis, para ver grabaciones de sesión). Eventos: `pedir_demo`, `click_whatsapp`, `calculadora_uso`, `click_plan_{nombre}`.
2. Formularios reales (Tally o Formspree, o un endpoint propio en Vercel) que caigan en el CRM o en una planilla, más aviso por email.
3. Email de dominio (`hola@…`, `martin@…`) en lugar del Gmail.
4. Botón de WhatsApp + link de agenda (Cal.com, gratis) en "Pedir demo".
5. `robots.txt` + `sitemap.xml` (incluyendo /pt/ y /en/) y alta en Search Console.
6. JSON-LD: `Organization`, `SoftwareApplication` (con `offers` de cada plan) y `FAQPage`.
7. Reescribir "Reseñas" como **"Programa Clientes Fundadores: quedan X de 5 cupos"**.
8. Publicar la tarifa por gestión extra del Pro y una FAQ de 8 preguntas (las objeciones de §4).
9. Links a LinkedIn (perfil + empresa) y YouTube en el footer.

**D2. Landings por segmento (semanas 5-7):** `/estudios-de-cobranza`, `/colegios-y-servicios`, `/financieras-y-cooperativas`, `/cuentas-por-cobrar`. Misma estructura: dolor del segmento → cómo lo resuelve Kobra → plan sugerido → CTA. El outbound apunta a la landing de su segmento, no a la home.

**D3. Lead magnets (escalón entre "mirar" y "comprar"):**

| Activo | Para quién | Semana |
|---|---|---|
| **Calculadora "¿Cuánto te cuesta cada peso recuperado?"** (costo de gestor, gestiones por día, tasa de contacto, recupero → costo por $ recuperado actual vs con Kobra) | Todos | 4 |
| **Pack "30 mensajes de cobranza por WhatsApp que no queman al cliente"** + guiones de llamada (PDF, a cambio del email) | P1/P2 | 2-3 |
| **Plantilla Excel de antigüedad de saldos + DSO** | P2 B2B / contadores | 6 |
| Demo interactiva WhatsApp / voz | Todos | 5-6 |

**D4. Contenido SEO (2 artículos por mes desde enero, reciclando los posts de LinkedIn).**
⚠️ Semrush no tiene unidades de API en tu cuenta, así que **los volúmenes no están validados**. Priorizá con Google Keyword Planner (gratis con una cuenta de Ads) antes de escribir.

| Cluster | Keywords candidatas | Intención | Pieza |
|---|---|---|---|
| Transaccional | software de cobranza · sistema de cobranza · software para estudios de cobranza · cobranza automatizada · bot de cobranza · cobranza por WhatsApp | Compra | Landings D2 |
| Plantillas (alto volumen probable) | mensaje de cobranza por WhatsApp ejemplo · carta de cobranza modelo · guion de llamada de cobranza | Info → lead | Lead magnet 2 |
| CxC | cómo calcular el DSO · antigüedad de saldos Excel | Info → lead | Lead magnet 3 |
| Regulación por país | Ley 2300 cobranza horarios (CO) · trato digno al deudor (AR) · protección de datos en cobranza (UY) | Info | Artículos de autoridad |
| Comparativas | alternativas a [competidor] · mejor software de cobranza con IA | Comparación | Página "Kobra vs voicebots genéricos" (honesta) |

**D5. Directorios:** perfiles gratuitos en Capterra/GetApp (aparecen en las búsquedas de "software de cobranza") y Google Business Profile si tenés dirección comercial.

### E. Video (reusar lo que ya existe)
"La película" partida en **6-8 clips de 30-60 s** (una función por clip, subtitulados): video nativo en LinkedIn, YouTube Shorts y canal de YouTube. Línea C del motor para los Shorts educativos ("datos e IA aplicada en criollo"), con CTA a la calculadora.

### F. Alianzas (esfuerzo medio, alto apalancamiento)
- **Integradores de ERP** (en UY: partners de Odoo y proveedores locales de ERP para PyMEs; en AR: partners de Tango; en CO: Siigo; en MX: CONTPAQi). Kobra les agrega un módulo de cobranza a su cartera de clientes.
- **Integradores de telefonía** (Asterisk/3CX): les das un caso de uso nuevo para sus centrales.
- **Estudios contables**: son los que ven la morosidad de las PyMEs todos los meses.
- Oferta: **15-20% del primer año** por cliente referido, más una demo conjunta para su cartera.
- Meta: 20 contactados → 5 acuerdos en 90 días.

### G. Demo en vivo mensual (webinar de 30 min)
*"Una cartera sintética de 1.000 deudores gestionada en vivo en 30 minutos"*: 1° jueves de febrero y 1° de marzo. Se registra con email (alimenta la lista); la grabación se usa en el nurture.

### H. Pago (fase 2, semana 10 en adelante, solo si D1 está hecho)
- **Google Ads de búsqueda** en UY y AR con el cluster transaccional (concordancia de frase), US$10-15 por día, directo a la landing del segmento. Es el canal de mayor intención.
- **Retargeting** en Meta y LinkedIn sobre visitantes de la web (barato con audiencias chicas).
- ❌ LinkedIn Ads de prospección en frío: CPC alto para este ticket. No por ahora.

---

## 6. Oferta de entrada: "5 Clientes Fundadores" (la pieza que mueve demo → piloto)

| Elemento | Propuesta (la decisión es tuya) |
|---|---|
| Qué recibe | Piloto de 30 días del plan **Pro al precio del Básico** + setup e integración incluidos + **precio fijo en pesos por 12 meses** |
| Qué da a cambio | Caso de estudio con números, testimonio en video (o texto), logo en la web y una llamada de referencia |
| Cómo se mide | **Grupo de control:** se separa al azar una parte de la cartera que Kobra no toca y se comparan tasa de contacto, promesas, cumplimiento y recupero a 30 días. KPIs firmados **antes** de arrancar |
| Garantía | Si no mejora contra el control, no paga el segundo mes |
| Escasez real | 5 cupos, se publica cuántos quedan |

Encaja con tu sello de BI y ML honesto: medir contra un control es exactamente lo que ningún proveedor de voicebots ofrece, y además te da casos de estudio defendibles.

---

## 7. Calendario de 13 semanas

Detalle pieza por pieza en `calendario_90dias.csv`.

| Sem. | Fechas | Foco | Hitos |
|---|---|---|---|
| 1 | 14-18 dic | **Cimientos** | Arreglos web D1 · perfil y página de LinkedIn · dominio secundario + warm-up · oferta Fundadores publicada · **post de lanzamiento** · lista de 100 prospectos P1 UY |
| 2 | 21-23 dic | Fiestas (capacidad 25%) | Invitaciones a tu red cálida · pack de 30 mensajes de WhatsApp (borrador) · 1 post |
| 3 | 28-30 dic | Fiestas (25%) | Listas MX/CO/PE para enero · pack WhatsApp publicado · 1 post |
| 4 | 4-8 ene | **Arranca el email** | Outbound MX/CO/PE + UY/AR activos · calculadora ROI en vivo · tracking de UTMs |
| 5-7 | 11-29 ene | Enero (60%: UY/AR de vacaciones) | Landings por segmento · demo interactiva WhatsApp/voz · clips de video · Capterra · contacto con integradores · **recalibrar el funnel en la semana 4-5** |
| 8 | 1-5 feb | **Vuelve UY/AR: empuje total** | Demo en vivo #1 (jue 4/2) · outbound P1 UY/AR al 100% |
| 9 | 8-12 feb | Carnaval (lun 8 y mar 9) | Post con resultados intermedios del primer piloto (anonimizado, con permiso) |
| 10-11 | 15-26 feb | Escalar lo que funciona | Google Ads test · 5 alianzas · artículo SEO #3 y #4 |
| 12 | 1-5 mar | Prueba social | Demo en vivo #2 · primer caso de estudio publicado |
| 13 | 8-12 mar | **Revisión de 90 días** | Funnel real vs modelo · matar lo que no rindió · plan para el segundo trimestre antes de Turismo |

**Tu rutina semanal (~7-8 h, compatible con tu trabajo):**
- Lun-vie, 45 min por día: 15-20 invitaciones + DMs de seguimiento + 15 min de comentarios + respuestas.
- Domingo, 2 h: `/BATCH` semanal del motor (3 posts LinkedIn + piezas de X y video).
- Demos: bloques fijos martes y jueves, 18-20 h (Cal.com).
- Viernes, 30 min: tablero de KPIs y ajustes.

---

## 8. Activos a producir

| # | Activo | Tipo | Prioridad | Semana |
|---|---|---|---|---|
| 1 | Arreglos web D1 (tracking, formulario, WhatsApp, agenda, sitemap, schema, email de dominio) | Web | **Imprescindible** | 1 |
| 2 | Perfil + página de LinkedIn + banner | Social | **Imprescindible** | 1 |
| 3 | Página "Programa Clientes Fundadores" | Web | **Imprescindible** | 1 |
| 4 | 5 posts iniciales ✅ (`contenido/posts_linkedin.md`) | Social | **Imprescindible** | 1-3 |
| 5 | Secuencias DM + email ✅ (`contenido/secuencias.md`) | Email/Social | **Imprescindible** | 1-4 |
| 6 | Dominio secundario + casillas + warm-up | Infra | **Imprescindible** | 1 |
| 7 | Pack de 30 mensajes de WhatsApp + guiones (PDF) | Lead magnet | Alta | 2-3 |
| 8 | Calculadora ROI | Web | Alta | 4 |
| 9 | Demo interactiva WhatsApp/voz con caso sintético (no existe: construir endpoint público con límites y consentimiento) | Producto | Alta | 5-6 |
| 10 | 4 landings por segmento | Web | Alta | 5-7 |
| 11 | 6-8 clips de "La película" | Video | Media | 5-7 |
| 12 | One-pager PDF por segmento (para adjuntar después de la demo) | Ventas | Media | 6 |
| 13 | Plantilla Excel de antigüedad de saldos + DSO | Lead magnet | Media | 6 |
| 14 | Plantilla de caso de estudio (problema → piloto → control → resultado) | Ventas | Media | 8 |
| 16 | Módulo de piloto en Kobra: grupo de control aleatorio, exclusión en la campaña y reporte con intervalo de confianza | Producto | **Alta** | 3-6 |
| 17 | ✅ Pricing web ↔ checkout alineado (IA a elección del cliente, US$49 de Starter, sin excedente) | Ventas | **Imprescindible antes de vender Pro** | 1-2 |
| 15 | Kit para socios (pitch de 1 página + condiciones de referido) | Alianzas | Baja | 7 |

---

## 9. KPIs y medición (tu terreno)

**Funnel (revisión semanal):**

| Etapa | KPI | Supuesto del modelo | Fuente |
|---|---|---|---|
| LinkedIn | Aceptación de invitaciones | 35% | LinkedIn (manual en el tracker) |
| LinkedIn | Respuesta a DM (sobre aceptadas) | 15% | Tracker |
| LinkedIn | Conversación → demo | 30% | Tracker / Cal.com |
| Email | Respuesta acumulada en la secuencia | 4% | Herramienta de email |
| Email | Respuestas positivas | 40% de las respuestas | Tracker |
| Email | Positiva → demo | 50% | Cal.com |
| Todos | **Demo → piloto** | **30% (meta: 45%)** | CRM |
| Todos | Piloto → pago | 60% | CRM |
| Web | Visitas, tasa de conversión a demo por fuente (UTM) | — | GA4 |
| Contenido | Impresiones, % de interacción, visitas al perfil, DMs entrantes | — | LinkedIn Analytics |
| Email | Apertura (orientativa), respuesta, bajas <0,5%, rebote <2% | — | Herramienta de email |

**Convención de UTM** (obligatoria en todo link):
`utm_source` = linkedin | email | whatsapp | google | partner-{nombre} · `utm_medium` = organic | dm | outbound | nurture | newsletter | cpc · `utm_campaign` = fundadores-2027q1 · `utm_content` = id de la pieza (p. ej. `li-post-03`).

**Leads sin UTM:** la web deduce el origen del sitio del que vino la visita. `google/organic` (o bing, duckduckgo…) es búsqueda orgánica: es el número que tiene que crecer con §D (SEO). `linkedin/social`, `gmail/email` u `outlook/email` son links **sin UTM**: si aparecen seguido, hay un link en el perfil, en un comentario o en una firma que hay que etiquetar. `{dominio}/referral` es otro sitio que te enlaza (directorio, partner, nota de prensa). Una campaña con UTM sigue mandando 30 días aunque el visitante vuelva desde el buscador.

**Stack:** GA4 + Search Console + LinkedIn Insight + **origen UTM en cada lead** (llega en el mail y queda en el registro de pedidos) + **CRM** (HubSpot gratis o una copia local de `marketing/estrategia/tracker_prospectos.plantilla.csv`, que no se commitea: tiene PII) + **tablero semanal** en Looker Studio o Power BI sobre el CRM y GA4.

**Modelo:** `modelo/funnel.py` (tests en `modelo/test_funnel.py`). En la semana 4-5, reemplazá los supuestos de `Tasas()` por tus tasas reales y volvé a correr `python3 funnel.py` para tener metas honestas. Regla de tu motor: duplicar lo que funcionó, matar lo que no, un experimento nuevo por mes.

---

## 10. Presupuesto

| Concepto | Mínimo (recomendado para arrancar) | Acelerado (desde la semana 10, si hay señal) |
|---|---|---|
| Dominio secundario | ~US$12 por año | Ídem |
| Casillas Google Workspace (1-2) | ~US$7-14 por mes | Ídem |
| Cal.com, Tally, HubSpot CRM, Brevo, GA4, Clarity, Search Console | US$0 (planes gratis) | — |
| Herramienta de secuencias de email | US$0 (Gmail + planilla) | ~US$40-100 por mes |
| LinkedIn Sales Navigator | Prueba gratis de 30 días | ~US$100 por mes |
| Google Ads de búsqueda (UY + AR) | — | US$300-450 por mes |
| Diseño (banner, PDFs, clips) | Canva gratis o Pro | — |
| **Total** | **~US$20-30 por mes** | **~US$450-700 por mes** |

Precios aproximados: verificalos al contratar. Regla: no se gasta en pago hasta que GA4 mida conversiones y la landing convierta más del 2% del tráfico frío.

---

## 11. Riesgos y mitigaciones

1. **Conflicto de interés con tu empleo actual (el más importante).** Trabajás en cobranzas y Kobra vende a ese mismo mercado. Revisá tu contrato (cláusulas de no competencia, confidencialidad y propiedad intelectual) **antes** de prospectar financieras del mismo rubro que tu empleador. Mientras tanto, arrancá por estudios de cobranza, servicios recurrentes y B2B (P1 estudios + P2), con cero datos, nombres o resultados de CASH (tu regla ya vigente), y siempre en tu tiempo y con tus equipos.
2. **Pérdida de la cuenta de LinkedIn** por automatización → todo manual, ≤100 invitaciones por semana.
3. **Reputación del dominio principal** por el mail frío → dominio secundario, warm-up, ≤30 envíos por día por casilla, baja visible.
4. **Regulación de cobranza por país** (horarios, trato digno, datos: Ley 18.331 en UY, defensa del consumidor en AR, Ley 2300 en CO, CONDUSEF en MX) → que Kobra traiga plantillas de cumplimiento por país y convertirlo en contenido. Validar con un abogado por país antes de vender fuera de UY.
5. **Sin prueba social** → Programa Fundadores con grupo de control + demo interactiva + transparencia ("somos nuevos, por eso medimos contra un control").
6. **Tiempo del fundador** → rutina de 7-8 h por semana; el motor en batch los domingos; nada de canales extra hasta dominar LinkedIn y email.
7. **Enero muerto en UY/AR** → enero se usa para MX/CO/PE + construir activos; el empuje fuerte en UY/AR es en febrero.

---

## 12. Próximos pasos: esta semana (10-19/12)

- [ ] Decidir la oferta Fundadores (precio, garantía, cupos) y publicarla en la web.
- [x] Analítica lista para prender: cargar en `landing/marketing-config.js` el ID de GA4, el de Clarity y el Partner ID de LinkedIn (o activar Vercel Analytics), y dar de alta `https://mvkobranzaia.com/sitemap.xml` en Search Console.
- [x] Formularios a un endpoint real con UTM. Falta: email de dominio.
- [ ] Cargar en `landing/marketing-config.js` el número de WhatsApp, el link de Cal.com y las URLs de LinkedIn y YouTube.
- [x] `robots.txt`, `sitemap.xml` y JSON-LD.
- [ ] Decidir los 4 puntos de pricing de §0.1.2 antes de vender el Pro.
- [ ] Comprar el dominio secundario, crear 1-2 casillas, configurar SPF/DKIM/DMARC y arrancar el warm-up.
- [ ] Perfil de LinkedIn optimizado + página de empresa.
- [ ] Publicar el post #1 (lanzamiento) el martes 15/12 a la mañana; link en el primer comentario.
- [ ] Armar los primeros 100 prospectos P1 en una copia local del tracker, usando `busquedas_prospectos.md`.
- [ ] Revisar el contrato laboral (riesgo 11.1).
- [ ] Mandarme 3 posts tuyos de LinkedIn para calibrar la voz (`li-post` lo exige) y rehacer los borradores.

---

### Fuentes del relevamiento competitivo
- [Colektia](https://colektia.com/en) · [Altur (YC)](https://www.ycombinator.com/companies/altur) · [Altur: lanzamiento](https://www.ycombinator.com/launches/O8f-altur-ai-debt-collection-for-banks) · [Domu (YC)](https://www.ycombinator.com/launches/LH8-domu-building-ai-agents-for-collections)
- [Belvo AI Collections](https://belvo.com/blog/belvo-ai-collections-how-to-recover-more-effortlessly/) · [InDebted LATAM](https://www.indebted.co/regions/latin-america) · [Moveo.AI](https://moveo.ai/industry-pages/collection-agencies) · [Vambe (TechCrunch)](https://techcrunch.com/2024/12/04/latam-startup-vambe-sees-arr-skyrocket-after-pivot-to-conversational-ai)
- [Dapta: software de cobranza con IA](https://dapta.ai/es/blog-posts/software-cobranza-ia/) · [Dapta: comparativa](https://dapta.ai/es/blog-posts/mejores-software-cobranza-ia/) · [Recordia](https://emprendedores.es/noticias-de-empresa/agentes-virtuales-de-voz-en-cobranzas-recordia-automatiza-recordatorios-seguimientos-y-acuerdos-de-pago/) · [Émerix + Infobip](https://www.infobip.com/es/blog/emerix-transformando-la-cobranza-digital) · [QuiteJá + Infobip](https://www.infobip.com/es/blog/quiteja-e-infobip-cobranza-convertida-en-experiencias-simples)
- [hiSofi (Forbes Argentina)](https://www.forbesargentina.com/negocios/empresa-gestion-cobranzas-hisofi-levanto-us-1-millon-capital-instalar-hub-regional-uruguay-n94824) · [Pliego BHU](https://www.comprasestatales.gub.uy/Pliegos/pliego_893092.pdf) · [Capterra: software de cobranza](https://www.capterra.es/directory/30234/debt-collection/deployment-options/windows/software) · [The CFO Club: comparativa](https://thecfoclub.com/es/tools/mejores-software-cobro-deudas-ia/)

*Los datos de terceros (rondas, países, cantidad de clientes) son autodeclarados por cada empresa o vienen de prensa; no están verificados de forma independiente.*
