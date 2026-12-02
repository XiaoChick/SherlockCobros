<p align="center">
  <img src="marca/svg/logo_con_lema_oscuro.svg" alt="SherlockCobros" width="420">
</p>

<p align="center">
  <b>¿Llegará tu pyme a pagar la nómina?</b><br>
  Sube tu Excel de facturas, el extracto del banco y tus contratos. Recibe un plan de caja en euros.
</p>

<p align="center">
  <a href="https://xiaochick.github.io/SherlockCobros/"><b>▶ Probar la demo</b></a> ·
  <a href="media/video_demo.mp4">Ver el vídeo (1 min)</a> ·
  <a href="docs/metricas.md">Métricas</a>
</p>

---

Proyecto presentado al hackathon **AI Boost**. Reto: hacer accesible la IA a una pyme sin equipo técnico, con un impacto que se pueda medir.

> **Todos los datos de este repositorio son sintéticos.** Pertenecen a una empresa ficticia (Instalaciones Demo SL) creada para la demo. No se ha usado ningún dato de clientes reales.

## Índice

1. [El problema](#1-el-problema)
2. [Qué hace SherlockCobros](#2-qué-hace-sherlockcobros)
3. [Cómo funciona: el código calcula, la IA cita, tú decides](#3-cómo-funciona-el-código-calcula-la-ia-cita-tú-decides)
4. [Probar la demo](#4-probar-la-demo)
5. [Métricas medidas](#5-métricas-medidas)
6. [Privacidad, seguridad y avisos legales](#6-privacidad-seguridad-y-avisos-legales)
7. [Qué es real y qué es simulado](#7-qué-es-real-y-qué-es-simulado)
8. [Estructura del repositorio](#8-estructura-del-repositorio)
9. [Fuentes](#9-fuentes)

---

## 1. El problema

Una pyme que vende a otras empresas **cobra tarde y paga a fecha fija**. El hueco entre las dos fechas lo financia el dueño con su propia caja.

| Dato | Cifra | Fuente |
|---|---|---|
| Plazo medio de pago en España, promedio de 2025 | **80,5 días** | CEPYME, Observatorio de Morosidad, II semestre 2025 |
| Plazo máximo legal entre empresas | **60 días** | Ley 3/2004, de lucha contra la morosidad |
| Interés legal de demora, 2.º semestre de 2026 | **10,40 %** (BCE 2,40 % + 8 puntos) | BOE-A-2026-14327 |
| Pymes en España (junio 2026) | **2.961.584**, de ellas **1.347.403 con asalariados** | Cifras PYME, junio 2026 |

Hoy se resuelve con un Excel y llamadas a ojo, sin saber a quién llamar primero ni si el contrato permite reclamar ya. Y la IA no llega a esa pyme por cuatro barreras:

1. **Pide integrar software** que la pyme no tiene ni sabe instalar.
2. **Pide ceder datos** (clientes, NIF, importes) que el dueño no quiere ceder.
3. **Pide fiarse a ciegas** de respuestas que no puede comprobar.
4. **Pide saber escribir prompts.**

SherlockCobros quita las cuatro.

## 2. Qué hace SherlockCobros

El dueño sube los ficheros que **ya tiene**:

- Facturas emitidas (Excel o CSV)
- Extracto del banco (CSV)
- Facturas de proveedores por pagar (opcional)
- Contratos con clientes (texto; PDF y Word previstos)

Y en cinco pasos recibe un plan:

| Paso | Qué ve el dueño |
|---|---|
| 1 · Subir | Arrastra sus archivos. Se leen en su navegador. |
| 2 · Caja | **"El 28/12 te faltan 13.700 €"**: caja de hoy menos proveedores y nómina hasta esa fecha. |
| 3 · Qué reclamar | Facturas vencidas ordenadas por necesidad de caja, con el **vencimiento que marca el contrato** (no el de la factura) y el interés reclamable. |
| 4 · Mensaje | Borrador de reclamación que cita la cláusula literal del contrato. Nada se envía sin aprobarlo. |
| 5 · Plan | Cuatro escenarios de cobro (optimista, esperado, prudente, estrés) y qué pagos se pueden negociar. |

<p align="center">
  <img src="media/captura_caja.png" alt="Paso 2: hueco de caja de 13.700 € el 28 de diciembre" width="49%">
  <img src="media/captura_reclamar.png" alt="Paso 3: qué reclamar y qué todavía no según el contrato" width="49%">
</p>

**Lo que nos diferencia de otras herramientas de cobro:**

- **Prioriza por necesidad de caja**, no por fecha de factura. La pregunta es "¿llego al día 28?".
- **Lee el contrato.** En la demo, dos facturas del Hotel Mirador están vencidas según la factura, pero su contrato da 60 días *desde la conformidad*: todavía no vencen (19/12). Reclamarlas habría sido un error. Y a Promociones Vega 21 se le aplica el 12 % pactado, no el legal. La casilla *"Ver cómo quedaría ignorando los contratos"* enseña la diferencia en dos segundos.
- **Cero integración.** Excel y CSV del banco, sin conectar nada.

## 3. Cómo funciona: el código calcula, la IA cita, tú decides

```
 Ficheros de la pyme ──►  CÓDIGO (determinista)  ──►  IA (solo texto)  ──►  PERSONA
 facturas, extracto,      · cruza banco y facturas    · lee contratos y      · confirma cada cláusula
 proveedores, contratos   · calcula fechas, interés,    extrae la cláusula   · aprueba cada mensaje
                            caja y escenarios           con su frase literal · nada se envía solo
                          · sustituye nombres y NIF   · redacta el mensaje
                            por códigos (CLI-01…)       de reclamación
```

| Quién | Qué hace |
|---|---|
| **Código** | Cruza facturas y extracto, calcula vencimientos, intereses de demora (Ley 3/2004), hueco de caja y escenarios. Es exacto y repetible. |
| **IA** | Solo donde hay texto: extrae del contrato el plazo, el interés pactado y las retenciones, **citando la frase literal**, y redacta el mensaje. Si no encuentra la cláusula, devuelve vacío. |
| **Persona** | Confirma cada cláusula y aprueba cada mensaje. El botón de enviar lo exige. |

**Los números nunca salen de la IA.** La IA no calcula importes ni fechas.

**Cruce banco-facturas.** El motor casa cada cobro del extracto con su factura en este orden: por número de factura en el concepto, por cliente más importe, por importe único y, por último, pagos combinados de varias facturas. Detecta además devoluciones y pagos parciales.

**Dos formatos de banco.** Acepta el CSV estándar (`,`, `1234.56`, `aaaa-mm-dd`) y el formato habitual de bancos españoles (`;`, `1.234,56`, `dd/mm/aaaa`). Los dos dan exactamente el mismo resultado.

## 4. Probar la demo

### En el navegador (recomendado)

**👉 https://xiaochick.github.io/SherlockCobros/**

1. Pulsa **"Probar con los datos de ejemplo"** (o sube tus propios ficheros desde [`datos_ejemplo/`](datos_ejemplo/)).
2. Pulsa **"Analizar mi caja"**.
3. Recorre los cinco pasos. En el paso 3, pulsa la fila del **Hotel Mirador (F2026-0037)** para ver la cláusula y marca la casilla *"ignorando los contratos"* para ver el contraste.

La demo es un único fichero HTML ([`index.html`](index.html)) que calcula todo en el navegador. **No envía ningún dato a ningún servidor** y funciona sin conexión: también puedes descargarlo y abrirlo con doble clic.

Para probar la robustez, sube [`extracto_banco_B.csv`](datos_ejemplo/extracto_banco_B.csv) (formato de banco español) en lugar de `extracto.csv`: el resultado es idéntico.

### Vídeo

Si prefieres no tocar nada: [`media/video_demo.mp4`](media/video_demo.mp4), 1 minuto.

### Motor de referencia en Python

El cálculo de la demo es un port a JavaScript de este motor, y coinciden al céntimo. Solo usa la biblioteca estándar:

```bash
python3 motor/motor_referencia.py
```

Salida esperada (extracto):

```
impagadas por factura: 16 | verdad: 16 | tp/fp/fn: 16 0 0
importe pendiente motor/verdad: 67835.62 67835.62
reglas usadas: {'cliente+importe': 10, 'numero': 15, 'importe_unico': 6, 'combinado': 3}
caja: 11800.0 salidas 28/12: 25500.0 hueco: 13700.0
reclamables hoy: 14 | aún no vencen por contrato: ['F2026-0037', 'F2026-0040']
privacidad fugas: 0 | interés Vega motor/esperado: 60.25 60.25
```

Escribe el resultado completo en `motor/resultado.json`. La fecha de "hoy" está fijada al 02/12/2026 para que la demo sea reproducible.

## 5. Métricas medidas

Medidas con los datos sintéticos (58 facturas, 99 movimientos bancarios, 4 contratos), comparando con la solución correcta en [`verdad_impagados.csv`](datos_ejemplo/verdad_impagados.csv). **Prueban que el motor funciona; no que acierte en cualquier pyme.**

| Métrica | Resultado |
|---|---|
| Facturas impagadas detectadas | **16 de 16** (recall 100 %) |
| Facturas marcadas por error como impagadas | **0** (precisión 100 %) |
| Importe pendiente calculado | **67.835,62 €**, igual al correcto |
| Interés de la factura F2026-0043 (12 % pactado, 23 días) | **60,25 €**, igual al cálculo a mano |
| Nombres o NIF en el texto que se enviaría a la IA | **0** |
| Mensajes enviados sin aprobación | **0**, por diseño |
| Cobros casados con su factura | **34** (15 por número, 10 por cliente e importe, 6 por importe único, 3 pagos combinados) |
| Facturas que la fecha da por vencidas pero el contrato no | **2** (Hotel Mirador) |
| Formatos de extracto con el mismo resultado | **2 de 2** |

**Lo que todavía no está medido** y mediríamos en un piloto con pymes reales: acierto en la extracción de contratos (objetivo ≥ 95 % de campos correctos), reclamaciones erróneas (objetivo 0), euros cobrados en 30 días, días de cobro ganados y horas ahorradas al mes. Detalle en [`docs/metricas.md`](docs/metricas.md).

## 6. Privacidad, seguridad y avisos legales

- **Privacidad por diseño.** Antes de que nada llegue a la IA, el nombre del cliente y su NIF se sustituyen por un código (`CLI-01`, `CLI-02`…) y se reponen en local al recibir el texto. El panel *"Lo que ve la IA"* del paso 4 enseña exactamente lo que saldría.
- **La demo no envía datos.** Todo se procesa en el navegador del usuario.
- **Control humano.** Cada cláusula se confirma y cada mensaje se aprueba. Nada se envía solo.
- **Minimización.** La IA recibe el texto del contrato y, para redactar, solo el código del cliente, el número de factura, el importe y los días de retraso. Nunca el extracto del banco.
- **Pendiente, y lo decimos:** en el prototipo se pseudonimizan las facturas, pero el texto de los contratos todavía no. En producción habría que firmar un contrato de encargado de tratamiento (RGPD) con el proveedor de IA y fijar el procesamiento en región europea.
- **No es asesoramiento jurídico.** Los mensajes de reclamación son borradores que el dueño revisa y decide si envía. Los intereses se calculan según la Ley 3/2004 y el tipo publicado en el BOE, o según el tipo pactado si el contrato lo fija.
- **No toma decisiones sobre personas.** No puntúa la solvencia de nadie: asiste una decisión del dueño sobre sus propias facturas.
- **No aconseja pagar tarde.** Muestra el coste de aplazar cada pago a proveedores; la decisión, y pactarlo con el proveedor, es del dueño.

## 7. Qué es real y qué es simulado

Preferimos decirlo claro:

| Parte | Estado |
|---|---|
| Lectura de ficheros, cruce banco-facturas, hueco de caja, intereses, escenarios | ✅ **Real**, calculado en código sobre los ficheros subidos |
| Interfaz de cinco pasos y vista de "lo que ve la IA" | ✅ **Real** |
| Dos formatos de extracto bancario | ✅ **Real** |
| Lectura de contratos por la IA | 🟡 **Simulada**: salida precalculada con la frase literal de cada contrato de ejemplo. Conectarla a la API de Claude es el siguiente paso. |
| Envío de mensajes y respuesta del cliente | 🟡 **Simulados**: plantillas y conversación de ejemplo, sin envío real |
| Contratos en PDF o Word | ⬜ Previsto; la demo lee .txt |
| Extractos de otros bancos o columnas distintas | ⬜ No probado con datos reales |

**Siguiente paso:** un piloto con pocas pymes reales, conectar la lectura de contratos a la IA y medir euros cobrados y días ganados.

## 8. Estructura del repositorio

```
.
├── index.html                  Demo interactiva (GitHub Pages). Un solo fichero, sin dependencias.
├── datos_ejemplo/              Datos sintéticos de Instalaciones Demo SL
│   ├── facturas.csv              58 facturas emitidas
│   ├── extracto.csv              99 movimientos bancarios (formato estándar)
│   ├── extracto_banco_B.csv      el mismo extracto en formato de banco español
│   ├── facturas_proveedores.csv  5 facturas por pagar
│   ├── verdad_impagados.csv      solución correcta, para medir el motor
│   └── contratos/                4 contratos de clientes (ficticios)
├── motor/
│   └── motor_referencia.py     Motor de cálculo en Python (biblioteca estándar)
├── docs/
│   ├── metricas.md             Métricas medidas y por medir
│   └── prototipo_v1_detective_cobros.html   Primera versión de la demo, con el nombre anterior
├── marca/                      Logotipos (SVG y PNG) y guía de marca
└── media/                      Vídeo de la demo y capturas
```

Los datos de ejemplo cuentan una historia: la empresa tiene 11.800 € en el banco el 2 de diciembre y debe pagar 25.500 € (nómina, Seguridad Social y proveedores) antes del 28. Tiene 16 facturas vencidas sin cobrar, y cuatro clientes con contratos que cambian cuándo y cuánto se puede reclamar:

| Contrato | Qué cambia |
|---|---|
| Hotel Mirador Sierra SA | Paga a 60 días desde la conformidad firmada, no desde la factura |
| Promociones Vega 21 SL | Interés de demora pactado del 12 % y 40 € por factura vencida |
| Inmobiliaria Cerrada SL | Retiene un 5 % de garantía, que no se puede reclamar todavía |
| Restaurante La Cepa | 30 días desde factura, sin cláusulas especiales |

**Nombre:** el proyecto empezó como *Detective de cobros* y pasó a llamarse **SherlockCobros**.

## 9. Fuentes

- CEPYME, *Observatorio de Morosidad, II semestre 2025* (marzo 2026): plazo medio de pago de 80,5 días en 2025. [PDF](https://d3t4nwcgmfrp9x.cloudfront.net/upload/Observatorio-Morosidad-II-semestre-2025.pdf) · [nota de prensa](https://cepyme.es/storage/2026/04/NdP-El-esfuerzo-financiero-de-las-pymes-como-consecuencia-de-la-morosidad-se-cifra-en-1.957-millones-de-euros.pdf)
- Ministerio de Industria y Turismo, *Cifras PYME, junio 2026*. [PDF](https://ipyme.org/Publicaciones/Cifras%20PYME/CifrasPyme_junio_2026.pdf)
- BOE-A-2026-14327: tipo legal de interés de demora para el segundo semestre de 2026 (10,40 %). [PDF](https://boe.es/boe/dias/2026/07/01/pdfs/BOE-A-2026-14327.pdf)
- Ley 3/2004, de 29 de diciembre, por la que se establecen medidas de lucha contra la morosidad en las operaciones comerciales. [BOE](https://www.boe.es/buscar/act.php?id=BOE-A-2004-21998)
