"""C04 — teleconsulta real em tela dividida (médico no computador × paciente no celular).

Sincronia: medida pela correlação do movimento dos rostos visíveis nas duas gravações
(paciente: vídeo grande no computador × miniatura no celular; médico: miniatura × vídeo grande),
estável em 7 janelas ao longo da chamada: t_celular = t_computador + 19,0 s.
O áudio original das duas gravações tem longos trechos mudos (gravador), por isso não serve sozinho.
Todo o áudio original é descartado (-an). Nada é esticado: só escala uniforme e recorte.
Ocultos: barra de status/endereço do celular, bolha do gravador, link pessoal do paciente.
"""
from lib_video import *

LAG = 19.0
SEGS = [  # (início no computador, duração, recorte do computador, recorte do celular)
    dict(c0=18.5, dur=3.5, cc=(683, 875, 292, 60), link=(31, 138, 622, 48), zc=(366, 755, 0, 95)),
    dict(c0=95.0, dur=9.5, cc=(683, 680, 292, 155), link=(31, 146, 622, 48), zc=(366, 815, 0, 35),
         hl=',drawbox=x=253*830/680-6:y=15*830/680-6:w=345*830/680+12:h=28*830/680+12:color=0x2fd3a8:t=5'),
]
BOX_H = 830
DX, PX, Y = 265, 1215, 132


def main():
    bg = fundo()
    ov = TMP / "c04_ov.png"
    lab = lambda x, t: f'<div class="abs lbl" style="left:{x}px;top:{Y - 44}px">{t}</div>'
    overlays([{"arquivo": str(ov), "html": moldura("04", "Teleconsulta real, na própria plataforma",
              "Gravação real da consulta · áudio original removido",
              lab(DX + 14, "Médico · computador") + lab(PX + 14, "Paciente · celular"))}], "c04")
    partes = []
    for i, s in enumerate(SEGS):
        w, h, x, y = s["cc"]
        lx, ly, lw, lh = s["link"]
        zw, zh, zx, zy = s["zc"]
        out = TMP / f"c04_seg{i}.mp4"
        fc = (f"[1:v]fps=30,crop={w}:{h}:{x}:{y},drawbox=x={lx}:y={ly}:w={lw}:h={lh}:color=0xdfe7ea:t=fill,"
              f"scale=-2:{BOX_H}:flags=lanczos,setsar=1{s.get('hl','')}[d];"
              f"[2:v]fps=30,crop={zw}:{zh}:{zx}:{zy},scale=-2:{BOX_H}:flags=lanczos,setsar=1[z];"
              f"[0:v][d]overlay=x={DX}+(902-overlay_w)/2:y={Y}[a];[a][z]overlay=x={PX}+(440-overlay_w)/2:y={Y}[b];"
              f"[b][3:v]overlay=0:0,format=yuv420p[v]")
        ff("-loop", 1, "-t", s["dur"], "-i", bg,
           "-ss", s["c0"], "-t", s["dur"], "-i", CONSULTA,
           "-ss", s["c0"] + LAG, "-t", s["dur"], "-i", ZAP,
           "-loop", 1, "-t", s["dur"], "-i", ov,
           "-filter_complex", fc, "-map", "[v]", "-an", *ENC, "-t", s["dur"], out)
        partes.append(out)
    lista = TMP / "c04_lista.txt"
    lista.write_text("".join(f"file '{p.as_posix()}'\n" for p in partes))
    ff("-f", "concat", "-safe", 0, "-i", lista, "-c", "copy", PROD / "takes/C04.mp4")
    print("C04", duracao(PROD / "takes/C04.mp4"))


if __name__ == "__main__":
    main()
