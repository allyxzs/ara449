#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif (820×460) com PIL.

Desenha a cena da interface: planta baixa em papel azulado claro com os
cômodos EE/SE/CE/ALI/AIE cotados em PF, trena amarela estendida com as
marcas, capacete no canto, estacas com barbante vermelho e a prancheta
de orçamento com a conta do exemplo. No GIF a trena se estende e as
linhas da conta aparecem uma a uma, até o carimbo. Determinístico.
"""

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parents[1]
LARGURA, ALTURA = 820, 460

PAPEL = (220, 235, 242)
GRADE = (185, 210, 223)
TINTA = (23, 56, 74)
SUAVE = (51, 86, 107)
TRENA = (245, 197, 24)
TRENA_ESCURA = (138, 109, 0)
LARANJA = (200, 84, 46)
MADEIRA = (138, 90, 51)
MADEIRA_ESCURA = (107, 66, 34)
FOLHA = (253, 248, 236)
BARBANTE = (194, 47, 78)
TERRA = (231, 220, 200)
BRANCO = (255, 253, 244)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
MONO_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"


def fonte(caminho, tamanho):
    return ImageFont.truetype(caminho, tamanho)


COMODOS = [
    # (x0, y0, x1, y1, sigla, nome, cota)
    (52, 128, 268, 252, "EE", "entradas", "30 PF"),
    (268, 128, 452, 252, "SE", "saídas", "25 PF"),
    (52, 252, 160, 392, "CE", "consultas", "13 PF"),
    (160, 252, 268, 392, "ALI", "arquivos int.", "27 PF"),
    (268, 252, 452, 392, "AIE", "interfaces ext.", "10 PF"),
]

CONTA = [
    "EE  4×3+3×4+1×6 = 30",
    "SE  2×4+2×5+1×7 = 25",
    "CE  3×3+1×4     = 13",
    "ALI 1×7+2×10    = 27",
    "AIE 2×5         = 10",
    "UFP 105 · VAF 1,00",
    "105 PF × 53 = 5.565 LOC",
    "COCOMO: 14,55 pessoa-mês",
    "prazo 6,92 meses · eq. 2,10",
    "faixa 10,76 — 20,72",
]


def desenhar_capacete(d, cx, cy, escala=1.0):
    r = 46 * escala
    d.pieslice([cx - r, cy - r, cx + r, cy + r], 180, 360,
               fill=TRENA, outline=TRENA_ESCURA, width=3)
    d.rounded_rectangle([cx - r - 14 * escala, cy - 2, cx + r + 14 * escala,
                         cy + 10 * escala], radius=6,
                        fill=(232, 168, 18), outline=TRENA_ESCURA, width=3)
    d.rectangle([cx - 11 * escala, cy - r + 4, cx + 11 * escala, cy],
                fill=(255, 216, 61), outline=TRENA_ESCURA, width=2)


def desenhar_estaca(d, x, y, inclinacao):
    dx = inclinacao
    d.polygon([(x, y), (x + 9, y), (x + 9 + dx, y + 30), (x + dx, y + 30)],
              fill=MADEIRA, outline=MADEIRA_ESCURA)
    d.polygon([(x - 2, y), (x + 11, y), (x + 4.5, y - 11)],
              fill=MADEIRA, outline=MADEIRA_ESCURA)


def cena(progresso: float) -> Image.Image:
    """progresso 0–1: a trena estende e a conta da prancheta aparece."""
    img = Image.new("RGB", (LARGURA, ALTURA), TERRA)
    d = ImageDraw.Draw(img, "RGBA")
    # folha da planta
    d.rectangle([18, 14, 802, 446], fill=PAPEL, outline=(143, 178, 196),
                width=2)
    for x in range(18, 803, 20):
        d.line([x, 14, x, 446], fill=GRADE)
    for y in range(14, 447, 20):
        d.line([18, y, 802, y], fill=GRADE)
    # barbante entre estacas
    for i in range(0, 760, 14):
        d.line([30 + i, 26, 37 + i, 26], fill=BARBANTE, width=2)
        d.line([30 + i, 434, 37 + i, 434], fill=BARBANTE, width=2)
    for i in range(0, 400, 14):
        d.line([30, 26 + i, 30, 33 + i], fill=BARBANTE, width=2)
        d.line([790, 26 + i, 790, 33 + i], fill=BARBANTE, width=2)
    desenhar_estaca(d, 24, 18, -4)
    desenhar_estaca(d, 784, 18, 4)
    desenhar_estaca(d, 24, 404, 4)
    desenhar_estaca(d, 784, 404, -4)

    # título como placa
    d.text((48, 36), "ARA 449 · Trena", font=fonte(SERIF_B, 30), fill=TINTA)
    d.text((50, 74), "Medir antes de prometer.", font=fonte(SERIF, 17),
           fill=SUAVE)
    desenhar_capacete(d, 742, 62, 0.72)

    # trena amarela estendida (cresce com o progresso)
    largura_total = 400
    largura = max(30, int(largura_total * min(1.0, progresso * 1.6)))
    x0, y0 = 52, 100
    d.rounded_rectangle([x0, y0, x0 + largura, y0 + 20], radius=3,
                        fill=TRENA, outline=TRENA_ESCURA, width=2)
    for i in range(0, largura, 10):
        altura = 13 if i % 100 == 0 else 9 if i % 50 == 0 else 5
        d.line([x0 + i, y0 + 20, x0 + i, y0 + 20 - altura],
               fill=(74, 61, 0), width=1)
        if i % 100 == 0:
            d.text((x0 + i + 2, y0 + 2), str(i // 10),
                   font=fonte(MONO, 10), fill=(74, 61, 0))
    # caixa da trena na ponta
    cx = x0 + largura
    d.rounded_rectangle([cx - 4, y0 - 12, cx + 40, y0 + 32], radius=9,
                        fill=(43, 43, 43), outline=(17, 17, 17), width=2)
    d.ellipse([cx + 4, y0 - 4, cx + 32, y0 + 24], outline=TRENA, width=3)
    d.text((cx + 9, y0 + 3), "5m", font=fonte(MONO_B, 12), fill=TRENA)

    # planta baixa: cômodos
    for (rx0, ry0, rx1, ry1, sigla, nome, cota) in COMODOS:
        d.rectangle([rx0, ry0, rx1, ry1], fill=(234, 244, 249),
                    outline=TINTA, width=4)
        mx, my = (rx0 + rx1) / 2, (ry0 + ry1) / 2
        d.text((mx, my - 26), sigla, font=fonte(SERIF_B, 22), fill=TINTA,
               anchor="mm")
        d.text((mx, my + 2), nome, font=fonte(SANS, 13), fill=SUAVE,
               anchor="mm")
        d.text((mx, my + 24), cota, font=fonte(MONO_B, 14), fill=LARANJA,
               anchor="mm")
    # vãos de porta
    d.rectangle([196, 246, 244, 258], fill=(234, 244, 249))
    d.arc([196, 204, 292, 300], 180, 270, fill=SUAVE, width=2)
    d.rectangle([262, 176, 274, 220], fill=(234, 244, 249))
    d.arc([268, 176, 356, 264], 180, 270, fill=SUAVE, width=2)
    # cotas externas
    d.line([52, 414, 452, 414], fill=SUAVE, width=1)
    d.line([52, 408, 52, 420], fill=SUAVE, width=1)
    d.line([452, 408, 452, 420], fill=SUAVE, width=1)
    d.text((252, 424), "105 PF não ajustados", font=fonte(MONO, 13),
           fill=SUAVE, anchor="mm")
    # cone
    d.polygon([(466, 392), (480, 352), (494, 392)], fill=LARANJA)
    d.rectangle([472, 372, 488, 380], fill=BRANCO)
    d.rectangle([462, 390, 498, 397], fill=(160, 63, 31))

    # prancheta de orçamento
    px0, py0, px1, py1 = 512, 118, 782, 428
    d.rounded_rectangle([px0, py0, px1, py1], radius=8, fill=MADEIRA,
                        outline=MADEIRA_ESCURA, width=2)
    d.rounded_rectangle([px0 + 12, py0 + 22, px1 - 12, py1 - 12], radius=3,
                        fill=FOLHA)
    for y in range(py0 + 58, py1 - 16, 20):
        d.line([px0 + 20, y, px1 - 20, y], fill=(233, 223, 198))
    d.rounded_rectangle([px0 + 78, py0 - 12, px0 + 192, py0 + 20], radius=7,
                        fill=(185, 190, 196), outline=(125, 131, 138),
                        width=2)
    d.rounded_rectangle([px0 + 112, py0 - 4, px0 + 158, py0 + 8], radius=5,
                        fill=(125, 131, 138))
    d.text((px0 + 24, py0 + 30), "Orçamento da obra",
           font=fonte(SERIF_B, 19), fill=TINTA)
    visiveis = int(round(progresso * len(CONTA)))
    for i, linha in enumerate(CONTA[:visiveis]):
        negrito = i >= 5
        d.text((px0 + 24, py0 + 60 + i * 20), linha,
               font=fonte(MONO_B if negrito else MONO, 14.5 if negrito else 14),
               fill=TINTA if negrito else SUAVE)
    if progresso >= 0.98:
        carimbo = Image.new("RGBA", (238, 38), (0, 0, 0, 0))
        cd = ImageDraw.Draw(carimbo)
        cd.rectangle([2, 2, 236, 36], outline=BARBANTE + (220,), width=3)
        cd.rectangle([6, 6, 232, 32], outline=BARBANTE + (220,), width=1)
        cd.text((119, 19), "ESTIMATIVA · NÃO É PROMESSA",
                font=fonte(MONO_B, 12), fill=BARBANTE + (230,), anchor="mm")
        carimbo = carimbo.rotate(4, expand=True, resample=Image.BICUBIC)
        img.paste(carimbo, (530, 372), carimbo)
    return img


def main() -> None:
    assets = RAIZ / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    cena(1.0).save(assets / "print.png")
    quadros = []
    total = 28
    for i in range(total):
        t = i / (total - 1)
        # acelera no começo, assenta no fim; segura o quadro final
        progresso = 1 - math.pow(1 - t, 2)
        quadros.append(cena(progresso))
    quadros.extend([cena(1.0)] * 6)
    quadros[0].save(assets / "demo.gif", save_all=True,
                    append_images=quadros[1:], duration=110, loop=0)
    print("assets gerados: print.png e demo.gif (820×460)")


if __name__ == "__main__":
    main()
