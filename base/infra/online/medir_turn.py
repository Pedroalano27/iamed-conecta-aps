"""Mede o tráfego da interface Linux durante uma chamada de teste via TURN."""

import argparse
import json
from pathlib import Path
from time import monotonic, sleep


def contadores(interface):
    estatisticas = Path("/sys/class/net") / interface / "statistics"
    return tuple(int((estatisticas / nome).read_text()) for nome in ("rx_bytes", "tx_bytes"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("interface", help="interface externa da VM, conforme ip route")
    parser.add_argument("--segundos", type=int, default=300)
    args = parser.parse_args()
    if args.segundos <= 0:
        parser.error("--segundos deve ser positivo")
    if "/" in args.interface or args.interface in ("", ".", ".."):
        parser.error("informe apenas o nome da interface")

    try:
        rx_inicio, tx_inicio = contadores(args.interface)
        inicio = monotonic()
        sleep(args.segundos)
        rx_fim, tx_fim = contadores(args.interface)
    except (OSError, ValueError):
        parser.exit(1, "Falha ao ler os contadores da interface Linux.\n")

    segundos = monotonic() - inicio
    entrada, saida = rx_fim - rx_inicio, tx_fim - tx_inicio
    if entrada < 0 or saida < 0:
        parser.exit(1, "Os contadores diminuíram durante a coleta. Repita a medição.\n")
    print(json.dumps({
        "interface": args.interface,
        "segundos": round(segundos, 2),
        "bytes_entrada": entrada,
        "bytes_saida": saida,
        "MB_saida_por_minuto": round(saida * 60 / segundos / 1_000_000, 3),
    }))


if __name__ == "__main__":
    main()
