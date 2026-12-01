#!/usr/bin/env python3
"""Detector sencillo de anomalías Modbus/TCP sobre capturas PCAP/PCAPNG.

Valida, de forma offline, las reglas de detección propuestas en el capítulo 7
de la memoria. No sustituye a un IDS (Zeek, Suricata): sirve para demostrar
que las reglas detectan los ataques del laboratorio y para citar los frames.

Reglas:
  D1  Escritura (FC5/6/15/16) desde un host que no está en la allowlist   T0836/T0855
  D2  Escritura con valor fuera de rango (consigna o velocidad)          T0836
  D3  Cliente Modbus no inventariado (cualquier petición)                T0861/T0842
  D4  Respuesta de excepción (sondeo de Unit IDs o direcciones)          T0861
  D5  Nivel alto activo (LS-101 = 1) con la bomba en marcha (P-101 = 1)  T0831

Uso:
  python detect_modbus.py ../evidencias/pcaps/03_escritura_setpoint_20261127.pcapng
  python detect_modbus.py --allow 172.28.0.11 --csv alertas.csv ../evidencias/pcaps/*.pcapng

Solo usa la biblioteca estándar. Los números de frame coinciden con Wireshark.
"""

from __future__ import annotations

import argparse
import csv
import struct
import sys
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

MODBUS_PORT = 502
WRITE_FCS = {5, 6, 15, 16}
FC_NAMES = {
    1: "Read Coils", 2: "Read Discrete Inputs", 3: "Read Holding Registers",
    4: "Read Input Registers", 5: "Write Single Coil", 6: "Write Single Register",
    15: "Write Multiple Coils", 16: "Write Multiple Registers",
}
TECHNIQUE = {"D1": "T0836/T0855", "D2": "T0836", "D3": "T0861/T0842", "D4": "T0861", "D5": "T0831"}

# Direcciones del mapa del laboratorio (modbus_map.py) y rangos operativos admitidos.
HR_SETPOINT, HR_SPEED = 2, 3
CO_PUMP, DI_HIGH_LEVEL = 0, 0
SETPOINT_RANGE = (40, 80)      # % — consigna admitida por operación
SPEED_MAX = 1800               # rpm


@dataclass
class Alert:
    file: str
    frame: int
    time: str
    src: str
    dst: str
    rule: str
    detail: str


# --------------------------------------------------------------------------- lectura de capturas

def read_packets(path: Path):
    """Devuelve (frame, timestamp, datos de enlace) de un PCAP clásico o PCAPNG (Ethernet)."""
    data = path.read_bytes()
    magic = data[:4]
    if magic in (b"\xd4\xc3\xb2\xa1", b"\xa1\xb2\xc3\xd4", b"\x4d\x3c\xb2\xa1", b"\xa1\xb2\x3c\x4d"):
        yield from _read_pcap(data)
    elif magic == b"\x0a\x0d\x0d\x0a":
        yield from _read_pcapng(data)
    else:
        raise ValueError(f"{path}: formato de captura no reconocido")


def _read_pcap(data: bytes):
    magic = data[:4]
    end = "<" if magic in (b"\xd4\xc3\xb2\xa1", b"\x4d\x3c\xb2\xa1") else ">"
    nano = magic in (b"\x4d\x3c\xb2\xa1", b"\xa1\xb2\x3c\x4d")
    linktype = struct.unpack_from(end + "I", data, 20)[0]
    if linktype != 1:
        raise ValueError(f"linktype {linktype} no soportado (se espera Ethernet)")
    off, frame = 24, 0
    while off + 16 <= len(data):
        sec, frac, caplen, _ = struct.unpack_from(end + "IIII", data, off)
        frame += 1
        yield frame, sec + frac / (1e9 if nano else 1e6), data[off + 16: off + 16 + caplen]
        off += 16 + caplen


def _read_pcapng(data: bytes):
    off, frame, end = 0, 0, "<"
    while off + 12 <= len(data):
        btype = struct.unpack_from("<I", data, off)[0]
        if btype == 0x0A0D0D0A:
            end = "<" if data[off + 8: off + 12] == b"\x4d\x3c\x2b\x1a" else ">"
        btype, blen = struct.unpack_from(end + "II", data, off)
        if btype == 6:  # Enhanced Packet Block (se asume resolución de microsegundos)
            _, hi, lo, caplen, _ = struct.unpack_from(end + "IIIII", data, off + 8)
            frame += 1
            yield frame, ((hi << 32) | lo) / 1e6, data[off + 28: off + 28 + caplen]
        elif btype == 3:  # Simple Packet Block
            frame += 1
            yield frame, 0.0, data[off + 12: off + blen - 4]
        if blen < 12:
            break
        off += blen


def parse_tcp(pkt: bytes):
    """Extrae (src, dst, sport, dport, payload) de una trama Ethernet/IPv4/TCP."""
    off = 14
    ethertype = struct.unpack_from(">H", pkt, 12)[0]
    if ethertype == 0x8100:  # VLAN
        ethertype = struct.unpack_from(">H", pkt, 16)[0]
        off = 18
    if ethertype != 0x0800 or len(pkt) < off + 20:
        return None
    ip = pkt[off:]
    ihl = (ip[0] & 0x0F) * 4
    total = struct.unpack_from(">H", ip, 2)[0]
    if ip[9] != 6:
        return None
    src = ".".join(map(str, ip[12:16]))
    dst = ".".join(map(str, ip[16:20]))
    tcp = ip[ihl:total]
    sport, dport = struct.unpack_from(">HH", tcp, 0)
    return src, dst, sport, dport, tcp[(tcp[12] >> 4) * 4:]


def split_adus(payload: bytes):
    """Un segmento TCP puede llevar varias ADU Modbus: las separa con la cabecera MBAP."""
    off = 0
    while off + 8 <= len(payload):
        tid, pid, length = struct.unpack_from(">HHH", payload, off)
        if pid != 0 or length < 2:
            return
        yield tid, payload[off + 6], payload[off + 7: off + 6 + length]
        off += 6 + length


# --------------------------------------------------------------------------- análisis

def analyse(path: Path, allow: set[str]) -> list[Alert]:
    alerts: list[Alert] = []
    pending: dict[tuple, tuple[int, int]] = {}   # (cliente, puerto, tid) -> (fc, dirección)
    pump_on: bool | None = None
    high_level = False
    seen_unknown: set[str] = set()

    for frame, ts, pkt in read_packets(path):
        tcp = parse_tcp(pkt)
        if not tcp:
            continue
        src, dst, sport, dport, payload = tcp
        if MODBUS_PORT not in (sport, dport) or not payload:
            continue
        when = datetime.fromtimestamp(ts, timezone.utc).strftime("%H:%M:%S.%f")[:-3]

        def alert(rule, detail):
            alerts.append(Alert(path.name, frame, when, src, dst, rule, detail))

        for tid, unit, pdu in split_adus(payload):
            fc = pdu[0]
            if dport == MODBUS_PORT:  # ---- petición cliente -> PLC
                addr = struct.unpack_from(">H", pdu, 1)[0] if len(pdu) >= 3 else -1
                pending[(src, sport, tid)] = (fc, addr)
                name = FC_NAMES.get(fc, f"FC{fc}")
                if src not in allow and src not in seen_unknown:
                    seen_unknown.add(src)
                    alert("D3", f"Primer tráfico Modbus de un cliente no inventariado ({name}, unit {unit})")
                if fc in WRITE_FCS and src not in allow:
                    alert("D1", f"{name} a la dirección {addr} desde host no autorizado")
                if fc == 6 and len(pdu) >= 5:
                    value = struct.unpack_from(">H", pdu, 3)[0]
                    if addr == HR_SETPOINT and not SETPOINT_RANGE[0] <= value <= SETPOINT_RANGE[1]:
                        alert("D2", f"Consigna HR{addr} = {value} % fuera de {SETPOINT_RANGE[0]}–{SETPOINT_RANGE[1]} %")
                    if addr == HR_SPEED and value > SPEED_MAX:
                        alert("D2", f"Velocidad HR{addr} = {value} rpm por encima de {SPEED_MAX} rpm")
            else:  # ---- respuesta PLC -> cliente
                req = pending.pop((dst, dport, tid), None)
                if fc & 0x80:
                    code = pdu[1] if len(pdu) > 1 else 0
                    where = f" (petición a la dirección {req[1]})" if req else ""
                    alert("D4", f"Excepción 0x{code:02X} a FC{fc & 0x7F} unit {unit}{where}")
                    continue
                if not req or len(pdu) < 3:
                    continue
                _, start = req
                if fc == 1 and start <= CO_PUMP < start + pdu[1] * 8:
                    bit = CO_PUMP - start
                    pump_on = bool(pdu[2 + bit // 8] >> (bit % 8) & 1)
                elif fc == 5 and start == CO_PUMP and len(pdu) >= 5:
                    pump_on = pdu[3] == 0xFF
                elif fc == 2 and start <= DI_HIGH_LEVEL < start + pdu[1] * 8:
                    bit = DI_HIGH_LEVEL - start
                    level = bool(pdu[2 + bit // 8] >> (bit % 8) & 1)
                    if level and pump_on and not high_level:
                        alert("D5", "LS-101 = 1 (nivel alto) con P-101 en marcha")
                    high_level = level
    return alerts


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("pcaps", nargs="+", type=Path, help="Capturas a analizar")
    ap.add_argument("--allow", nargs="+", default=["172.28.0.11"],
                    help="Clientes Modbus autorizados (por defecto, el HMI 172.28.0.11)")
    ap.add_argument("--csv", type=Path, help="Guardar las alertas en un CSV")
    ap.add_argument("--max", type=int, default=15, help="Alertas a mostrar por regla y captura")
    args = ap.parse_args()

    allow = set(args.allow)
    everything: list[Alert] = []
    for pcap in args.pcaps:
        alerts = analyse(pcap, allow)
        everything += alerts
        print(f"\n== {pcap.name}: {len(alerts)} alertas")
        shown: Counter = Counter()
        for a in alerts:
            shown[a.rule] += 1
            if shown[a.rule] <= args.max:
                print(f"  #{a.frame:<5} {a.time}  {a.rule} [{TECHNIQUE[a.rule]}]  {a.src} -> {a.dst}  {a.detail}")
            elif shown[a.rule] == args.max + 1:
                print(f"  ...   {a.rule}: más alertas omitidas (usa --csv para verlas todas)")
        summary = Counter(a.rule for a in alerts)
        print("  Resumen: " + (", ".join(f"{r}={n}" for r, n in sorted(summary.items())) or "sin alertas"))

    if args.csv:
        with args.csv.open("w", newline="", encoding="utf-8-sig") as fh:
            writer = csv.writer(fh, delimiter=";")
            writer.writerow(["captura", "frame", "hora_utc", "origen", "destino", "regla", "tecnica", "detalle"])
            for a in everything:
                writer.writerow([a.file, a.frame, a.time, a.src, a.dst, a.rule, TECHNIQUE[a.rule], a.detail])
        print(f"\nAlertas guardadas en {args.csv}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
