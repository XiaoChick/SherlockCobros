#!/usr/bin/env python3
"""Motor de referencia de SherlockCobros.
Lee facturas.csv, extracto.csv, facturas_proveedores.csv y verdad_impagados.csv de ../datos_ejemplo/.
Escribe motor/resultado.json e imprime las métricas medidas.
Todo el cálculo es determinista. La IA solo extraería cláusulas y redactaría mensajes.
Uso: python3 motor/motor_referencia.py   (solo biblioteca estándar, Python 3.8+)"""
import csv, json, re, sys, datetime as dt, os
from collections import defaultdict

AQUI = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(AQUI, "..", "datos_ejemplo")     # datos de entrada (sintéticos)
HOY = dt.date(2026, 12, 2)
FECHA_NECESIDAD = dt.date(2026, 12, 28)
TIPO_LEGAL = 10.40          # BOE-A-2026-14327: BCE 2,40 % + 8 puntos, 2.º semestre 2026
COSTE_COBRO = 40.0          # art. 8.1 Ley 3/2004
NOMINA_SS = 18700.0         # 14.390 + 4.310 del mes anterior (referencia del extracto)
d = lambda s: dt.date.fromisoformat(s)

# ---- datos ----
facturas = {}
for r in csv.DictReader(open(f"{D}/facturas.csv", encoding="utf-8")):
    facturas[r["n_factura"]] = dict(n=r["n_factura"], emision=d(r["fecha_emision"]), venc=d(r["fecha_vencimiento"]),
        cliente=r["cliente"], nif=r["nif"], concepto=r["concepto"], total=float(r["total"]))
extracto = [dict(fecha=d(r["fecha"]), desc=r["concepto"], imp=float(r["importe"]), saldo=float(r["saldo"]))
            for r in csv.DictReader(open(f"{D}/extracto.csv", encoding="utf-8"))]
proveedores = [dict(n=r["n_factura_prov"], prov=r["proveedor"], venc=d(r["fecha_vencimiento"]), imp=float(r["importe"]),
                    pen=r["penalizacion_demora"], rel=r["relacion"])
               for r in csv.DictReader(open(f"{D}/facturas_proveedores.csv", encoding="utf-8"))]

# ---- 1. cruce factura / extracto ----
def norm(s): return re.sub(r"[^A-Z0-9 ]", "", s.upper().replace(".", ""))
pagado = defaultdict(float); fecha_pago = {}; regla = defaultdict(int)
for m in [x for x in extracto if x["imp"] > 0 and "DEVOLUCION" not in x["desc"]]:
    nums = re.findall(r"F2026-\d{4}", m["desc"])
    if nums:                                   # regla 1: nº de factura en el concepto
        if len(nums) == 1:
            pagado[nums[0]] += m["imp"]; fecha_pago[nums[0]] = m["fecha"]; regla["numero"] += 1
        else:                                  # pago combinado: reparte por total de cada factura
            for n in nums:
                pagado[n] += facturas[n]["total"]; fecha_pago[n] = m["fecha"]
            regla["combinado"] += 1
        continue
    abiertas = [f for f in facturas.values() if f["emision"] <= m["fecha"] and f["total"] - pagado[f["n"]] > 0.01]
    cand = [f for f in abiertas if abs((f["total"] - pagado[f["n"]]) - m["imp"]) < 0.01
            and norm(f["cliente"])[:18] in norm(m["desc"])]
    if cand: regla["cliente+importe"] += 1
    else:
        cand = [f for f in abiertas if abs((f["total"] - pagado[f["n"]]) - m["imp"]) < 0.01]
        if len(cand) == 1: regla["importe_unico"] += 1
        else: cand = []
    if cand:
        f = sorted(cand, key=lambda x: x["venc"])[0]
        pagado[f["n"]] += m["imp"]; fecha_pago[f["n"]] = m["fecha"]
    else: regla["sin_casar"] += 1

pendiente = {n: round(f["total"] - pagado[n], 2) for n, f in facturas.items()}
impagadas_factura = {n for n, f in facturas.items() if pendiente[n] > 0.01 and f["venc"] < HOY}

# ---- 2. contratos (salida de la extracción, con cita literal) ----
CONTRATOS = {
  "Hotel Mirador Sierra SA": dict(archivo="contrato_mirador.txt", plazo=60, desde="conformidad", interes=None, retencion=0.0,
      cita="…en el plazo de sesenta (60) días naturales contados desde la fecha de conformidad firmada… y no desde la fecha de emisión de la factura.",
      conformidad={"F2026-0037": "2026-10-20", "F2026-0040": "2026-11-05"}),
  "Promociones Vega 21 SL": dict(archivo="contrato_vega21.txt", plazo=30, desde="emision", interes=12.0, retencion=0.0,
      cita="…el retraso en el pago devengará un interés de demora del doce por ciento (12 %) anual… Se aplicará además una indemnización fija de cuarenta (40) euros por factura vencida…"),
  "Inmobiliaria Cerrada SL": dict(archivo="contrato_cerrada.txt", plazo=30, desde="emision", interes=None, retencion=0.05,
      cita="El Cliente retendrá el cinco por ciento (5 %) del importe total de cada factura en concepto de garantía de buena ejecución."),
  "Restaurante La Cepa": dict(archivo="contrato_lacepa.txt", plazo=30, desde="emision", interes=None, retencion=0.0,
      cita="Pago: transferencia bancaria a 30 días fecha factura. (Sin cláusulas de intereses ni de retención.)"),
}
def venc_contrato(f):
    c = CONTRATOS.get(f["cliente"])
    if not c: return f["venc"], None
    if c["desde"] == "conformidad":
        if f["n"] not in c["conformidad"]:      # sin conformidad registrada: se usa la fecha de la factura y se avisa
            return f["venc"], c
        return d(c["conformidad"][f["n"]]) + dt.timedelta(days=c["plazo"]), c
    return f["emision"] + dt.timedelta(days=c["plazo"]), c

# ---- 3. historial por cliente (retraso medio de lo ya cobrado) ----
hist = defaultdict(list)
for n, f in facturas.items():
    if n in fecha_pago and pendiente[n] <= 0.01:
        hist[f["cliente"]].append((fecha_pago[n] - f["venc"]).days)
perfil = {c: (round(sum(v) / len(v), 1) if v else None) for c, v in hist.items()}
sin_pagar_n = defaultdict(int)
for n in impagadas_factura: sin_pagar_n[facturas[n]["cliente"]] += 1

# ---- 4. plan de cobros ----
cobros = []
for n in sorted(impagadas_factura, key=lambda k: facturas[k]["venc"]):
    f = facturas[n]; vc, c = venc_contrato(f)
    ret = round(f["total"] * c["retencion"], 2) if c else 0.0
    base = round(pendiente[n] - ret, 2)
    vencida_contrato = vc < HOY
    dias = (HOY - vc).days if vencida_contrato else 0
    tipo = c["interes"] if c and c["interes"] else TIPO_LEGAL
    interes = round(base * tipo / 100 * dias / 365, 2) if vencida_contrato else 0.0
    cobros.append(dict(n=n, cliente=f["cliente"], total=f["total"], pendiente=pendiente[n], retencion=ret, base=base,
        venc_factura=str(f["venc"]), venc_contrato=str(vc), dias_vencida=dias, reclamar=vencida_contrato, tipo=tipo,
        tipo_origen=("pactado" if c and c["interes"] else "legal"), interes=interes, coste=COSTE_COBRO if vencida_contrato else 0.0,
        retraso_hist=perfil.get(f["cliente"]), contrato=bool(c), cita=(c["cita"] if c else None)))

# ---- 5. caja y escenarios ----
caja = extracto[-1]["saldo"]
pagos_prov = sum(p["imp"] for p in proveedores if p["venc"] <= FECHA_NECESIDAD)
salidas = pagos_prov + NOMINA_SS
hueco = round(salidas - caja, 2)
def escenario(umbral):
    tot = 0.0; inc = []
    for c in cobros:
        if not c["reclamar"]: continue
        h = c["retraso_hist"]
        if umbral is None or (h is not None and h <= umbral):
            tot += c["base"]; inc.append(c["n"])
    return round(tot, 2), inc
esc = {}
# optimista: cobra todo lo reclamable; esperado: solo clientes con retraso histórico <= 45 días;
# prudente y estrés: el esperado reducido a la mitad y a una cuarta parte (supuesto de prueba, no medido)
for nombre, u, k in [("optimista", None, 1.0), ("esperado", 45, 1.0), ("prudente", 45, 0.5), ("estres", 45, 0.25)]:
    tot, inc = escenario(u); tot = round(tot * k, 2)
    esc[nombre] = dict(cobros=tot, facturas=inc, factor=k, caja_28=round(caja + tot - salidas, 2))
aplazables = [p for p in proveedores if p["pen"] == "interes legal"]
aplaz_total = round(sum(p["imp"] for p in aplazables), 2)

# ---- 6. métricas medidas ----
verdad = {r["n_factura"] for r in csv.DictReader(open(f"{D}/verdad_impagados.csv", encoding="utf-8"))}
tp = len(impagadas_factura & verdad); fp = len(impagadas_factura - verdad); fn = len(verdad - impagadas_factura)
imp_pend_motor = round(sum(pendiente[n] for n in impagadas_factura), 2)
imp_pend_verdad = round(sum(float(r["importe_pendiente"]) for r in csv.DictReader(open(f"{D}/verdad_impagados.csv", encoding="utf-8"))), 2)
# test de privacidad: el payload hacia el LLM no contiene nombres ni NIF
mapa = {c: f"CLI-{i+1:02d}" for i, c in enumerate(sorted({f['cliente'] for f in facturas.values()}))}
payload = json.dumps([dict(id=mapa[c["cliente"]], n=c["n"], pendiente=c["base"], dias=c["dias_vencida"]) for c in cobros])
fuga = [x for x in list(mapa) + [f["nif"] for f in facturas.values()] if x in payload]
# test de interés: Vega F2026-0043
v = next(c for c in cobros if c["n"] == "F2026-0043")
esperado_vega = round(7967.85 * 0.12 * 23 / 365, 2)
metricas = dict(precision=tp / (tp + fp) if tp + fp else None, recall=tp / (tp + fn) if tp + fn else None, tp=tp, fp=fp, fn=fn,
    importe_motor=imp_pend_motor, importe_verdad=imp_pend_verdad, reglas=dict(regla), fuga_datos_personales=len(fuga),
    interes_vega_motor=v["interes"], interes_vega_esperado=esperado_vega,
    pmc_dias=round(sum(sum(x) for x in hist.values()) / max(1, sum(len(x) for x in hist.values())), 1))
res = dict(hoy=str(HOY), caja=caja, salidas=salidas, pagos_prov=pagos_prov, nomina=NOMINA_SS, hueco=hueco, tipo_legal=TIPO_LEGAL,
    fecha_necesidad=str(FECHA_NECESIDAD), cobros=cobros, escenarios=esc, aplazables=aplazables, aplaz_total=aplaz_total,
    proveedores=[dict(p, venc=str(p["venc"])) for p in proveedores], perfil=perfil, metricas=metricas, contratos=CONTRATOS,
    sin_pagar_n=dict(sin_pagar_n))
json.dump(res, open(f"{AQUI}/resultado.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)

if __name__ == "__main__":
    print("impagadas por factura:", len(impagadas_factura), "| verdad:", len(verdad), "| tp/fp/fn:", tp, fp, fn)
    print("importe pendiente motor/verdad:", imp_pend_motor, imp_pend_verdad)
    print("reglas usadas:", dict(regla))
    print("caja:", caja, "salidas 28/12:", salidas, "hueco:", hueco)
    for k, e in esc.items(): print(k, e["cobros"], "caja_28:", e["caja_28"], len(e["facturas"]), "fact.")
    print("aplazables:", aplaz_total)
    print("retraso medio hist (días):", perfil)
    print("reclamables hoy:", sum(1 for c in cobros if c["reclamar"]), "| aún no vencen por contrato:", [c["n"] for c in cobros if not c["reclamar"]])
    print("privacidad fugas:", len(fuga), "| interés Vega motor/esperado:", v["interes"], esperado_vega)
    print("Cerrada 0044:", next(c for c in cobros if c["n"] == "F2026-0044")["base"])
