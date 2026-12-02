# Métricas de SherlockCobros

Medidas con los datos de prueba sintéticos de [`datos_ejemplo/`](../datos_ejemplo/) (58 facturas, 99 movimientos bancarios, 4 contratos). Se reproducen con `python3 motor/motor_referencia.py`. Prueban que el motor funciona; no que acierte en cualquier pyme.

## Medido ahora

- **Facturas impagadas detectadas:** 16 de 16 (recall 100 %).
- **Facturas marcadas por error como impagadas:** 0 (precisión 100 %).
- **Importe pendiente calculado:** 67.835,62 €, igual al correcto (`verdad_impagados.csv`).
- **Interés de la factura F2026-0043:** 60,25 €, igual al cálculo a mano (12 % pactado, 23 días: 7.967,85 × 0,12 × 23 / 365).
- **Datos personales enviados a la IA:** 0 nombres o NIF en el texto que sale.
- **Mensajes enviados sin aprobar:** 0, por diseño.
- **Cruce banco-facturas:** 34 cobros casados (15 por número de factura, 10 por cliente e importe, 6 por importe único y 3 pagos combinados).
- **Robustez:** los dos formatos de extracto (CSV estándar y formato de banco español con `;`, `1.234,56` y `dd/mm/aaaa`) dan exactamente el mismo resultado.
- **Contratos:** 2 de las 16 facturas vencidas "por fecha de factura" todavía no vencen por contrato (Hotel Mirador, 60 días desde la conformidad). Reclamarlas habría sido un error.
- **Demo y motor:** el cálculo en JavaScript de `index.html` coincide al céntimo con el motor de Python.

## A medir en un piloto con pymes reales

- Extracción de contratos: objetivo ≥ 95 % de campos correctos, con la cita literal revisada por una persona.
- Reclamaciones erróneas: objetivo 0.
- Euros cobrados en 30 días de lo reclamado.
- Días de cobro ganados (retraso medio antes y después).
- Horas al mes ahorradas al dueño o al administrativo.
