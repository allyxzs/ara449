"""Relatório em texto e gráfico SVG determinístico da Trena."""

from __future__ import annotations


def fmt(valor, casas: int = 2) -> str:
    """Número em pt-BR: 1.234,56."""
    texto = f"{float(valor):,.{casas}f}"
    return texto.replace(",", "§").replace(".", ",").replace("§", ".")


def fmt_inteiro(valor) -> str:
    return fmt(valor, 0)


def _linhas_faixas(resultado: dict) -> list:
    linhas = ["Faixas de cenário (tamanho × fator, COCOMO recalculado):"]
    rotulos = {"baixa": "baixa  ×0,75", "central": "central ×1,00",
               "alta": "alta   ×1,40"}
    for nome in ("baixa", "central", "alta"):
        item = resultado["faixas"][nome]
        linhas.append(
            f"  {rotulos[nome]}  {fmt(item['ksloc'], 3)} KSLOC · "
            f"{fmt(item['esforco_pessoa_mes'])} pessoa-mês · "
            f"{fmt(item['prazo_meses'])} meses · "
            f"equipe média {fmt(item['equipe_media'])}")
    return linhas


def _linhas_premissas(resultado: dict) -> list:
    linhas = ["Premissas (à mostra, como marca de giz no chão):"]
    linhas.extend(f"  - {p}" for p in resultado["premissas"])
    return linhas


def relatorio(resultado: dict) -> str:
    linhas = []
    nome = resultado.get("nome")
    linhas.append("ARA 449 · Trena — medir antes de prometer")
    if nome:
        linhas.append(f"Obra: {nome}")
    linhas.append("")

    if resultado["origem"] == "inventario":
        pf = resultado["pontos_funcao"]
        linhas.append("Pontos de função (simplificado):")
        for item in pf["detalhe"]:
            c, p = item["contagens"], item["pesos"]
            linhas.append(
                f"  {item['tipo']:<3} {c['simples']}×{p['simples']} + "
                f"{c['media']}×{p['media']} + {c['complexa']}×{p['complexa']}"
                f" = {item['pontos']} PF   ({item['rotulo']})")
        linhas.append(f"  UFP = {pf['ufp']} PF")
        linhas.append(
            f"  TDI = {pf['tdi']} (14 características) · "
            f"VAF = 0,65 + 0,01×{pf['tdi']} = {fmt(pf['vaf'])}")
        linhas.append(
            f"  PF ajustados = {pf['ufp']} × {fmt(pf['vaf'])} = "
            f"{fmt(pf['pf_ajustados'])} PF")
        linhas.append(
            f"  {resultado['linguagem']} a {resultado['loc_por_pf']} LOC/PF "
            f"→ {fmt_inteiro(resultado['loc_estimadas'])} LOC = "
            f"{fmt(resultado['ksloc'], 3)} KSLOC")
        linhas.append("")

    if resultado["origem"] == "codigo":
        codigo = resultado["codigo"]
        linhas.append(
            f"Código contado em {codigo['caminho']}: "
            f"{codigo['arquivos_contados']} arquivos, "
            f"{fmt_inteiro(codigo['loc'])} LOC "
            f"({fmt_inteiro(codigo['brancas'])} brancas, "
            f"{fmt_inteiro(codigo['comentarios'])} de comentário; "
            f"{codigo['arquivos_ignorados']} arquivos ignorados)")
        for item in resultado["loc_por_linguagem"]:
            linhas.append(
                f"  {item['linguagem']:<12} {fmt_inteiro(item['loc'])} LOC "
                f"÷ {item['loc_por_pf']} LOC/PF = "
                f"{fmt(item['pf_backfiring'])} PF (backfiring)")
        linhas.append(
            f"  PF por backfiring ≈ {fmt(resultado['pf_backfiring'])} PF · "
            f"tamanho = {fmt(resultado['ksloc'], 3)} KSLOC")
        linhas.append("")

    if resultado["origem"] == "ksloc":
        linhas.append(
            f"Tamanho informado: {fmt(resultado['ksloc'], 3)} KSLOC "
            f"({fmt_inteiro(resultado['loc_estimadas'])} LOC)")
        linhas.append("")

    cocomo = resultado["cocomo"]
    coef = cocomo["coeficientes"]
    linhas.append(f"COCOMO básico, modo {cocomo['rotulo_modo']}:")
    linhas.append(
        f"  esforço = {fmt(coef['a'], 1)} × {fmt(cocomo['ksloc'], 3)}^"
        f"{fmt(coef['b'])} = {fmt(cocomo['esforco_pessoa_mes'])} pessoa-mês")
    linhas.append(
        f"  prazo   = {fmt(coef['c'], 1)} × "
        f"{fmt(cocomo['esforco_pessoa_mes'])}"
        f"^{fmt(coef['d'])} = {fmt(cocomo['prazo_meses'])} meses")
    linhas.append(
        f"  equipe média = {fmt(cocomo['esforco_pessoa_mes'])} ÷ "
        f"{fmt(cocomo['prazo_meses'])} = {fmt(cocomo['equipe_media'])} "
        "pessoas")
    linhas.append("")

    if "comparacao_modos" in resultado:
        linhas.append("Mesmo tamanho, outros modos do COCOMO:")
        for modo in ("organico", "semi", "embutido"):
            item = resultado["comparacao_modos"][modo]
            linhas.append(
                f"  {item['rotulo_modo']:<15} "
                f"{fmt(item['esforco_pessoa_mes'])} pessoa-mês · "
                f"{fmt(item['prazo_meses'])} meses · "
                f"equipe média {fmt(item['equipe_media'])}")
        linhas.append("")

    linhas.extend(_linhas_faixas(resultado))
    linhas.append("")
    linhas.extend(_linhas_premissas(resultado))
    linhas.append("")
    linhas.append(
        "Isto é estimativa para conversar — não é promessa de prazo, preço "
        "nem equipe. Nada saiu desta máquina.")
    return "\n".join(linhas) + "\n"


def grafico_svg(resultado: dict) -> str:
    """Gráfico das faixas de esforço, gerado do exemplo (byte a byte)."""
    faixas = resultado["faixas"]
    maior = faixas["alta"]["esforco_pessoa_mes"]
    largura_max = 520
    cores = {"baixa": "#7fa6b8", "central": "#e8a812", "alta": "#c8542e"}
    rotulos = {"baixa": "baixa ×0,75", "central": "central ×1,00",
               "alta": "alta ×1,40"}
    partes = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="820" height="460" '
        'viewBox="0 0 820 460" role="img" '
        'aria-label="Faixas de esforço estimado do exemplo da Trena">',
        '<rect width="820" height="460" fill="#dcebf2"/>',
    ]
    # grade de papel de planta
    for x in range(0, 821, 20):
        partes.append(
            f'<line x1="{x}" y1="0" x2="{x}" y2="460" stroke="#b9d2df" '
            'stroke-width="1"/>')
    for y in range(0, 461, 20):
        partes.append(
            f'<line x1="0" y1="{y}" x2="820" y2="{y}" stroke="#b9d2df" '
            'stroke-width="1"/>')
    # trena amarela estendida no topo
    partes.append('<rect x="40" y="34" width="740" height="30" rx="4" '
                  'fill="#f5c518" stroke="#8a6d00" stroke-width="2"/>')
    for i in range(75):
        x = 48 + i * 10
        altura = 16 if i % 10 == 0 else 10 if i % 5 == 0 else 6
        partes.append(
            f'<line x1="{x}" y1="64" x2="{x}" y2="{64 - altura}" '
            'stroke="#4a3d00" stroke-width="1"/>')
    for i in range(8):
        partes.append(
            f'<text x="{48 + i * 100}" y="50" font-family="monospace" '
            f'font-size="12" fill="#4a3d00">{i * 10}</text>')
    partes.append(
        '<text x="40" y="104" font-family="Georgia, serif" font-size="26" '
        'font-weight="bold" fill="#17384a">ARA 449 · Trena — faixas de '
        'esforço do exemplo</text>')
    pf = resultado["pontos_funcao"]
    partes.append(
        '<text x="40" y="130" font-family="monospace" font-size="14" '
        f'fill="#33566b">UFP {pf["ufp"]} PF · TDI {pf["tdi"]} · '
        f'VAF {fmt(pf["vaf"])} · {fmt(pf["pf_ajustados"])} PF ajustados · '
        f'{fmt(resultado["ksloc"], 3)} KSLOC (Python, 53 LOC/PF) · '
        'COCOMO orgânico</text>')
    y = 168
    for nome in ("baixa", "central", "alta"):
        item = faixas[nome]
        largura = round(largura_max * item["esforco_pessoa_mes"] / maior, 2)
        partes.append(
            f'<text x="40" y="{y + 24}" font-family="monospace" '
            f'font-size="15" fill="#17384a">{rotulos[nome]}</text>')
        partes.append(
            f'<rect x="190" y="{y}" width="{largura}" height="34" rx="3" '
            f'fill="{cores[nome]}" stroke="#17384a" stroke-width="1"/>')
        partes.append(
            f'<text x="{198 + largura}" y="{y + 23}" '
            'font-family="monospace" font-size="15" font-weight="bold" '
            f'fill="#17384a">{fmt(item["esforco_pessoa_mes"])} '
            'pessoa-mês</text>')
        partes.append(
            f'<text x="190" y="{y + 54}" font-family="monospace" '
            f'font-size="13" fill="#33566b">{fmt(item["ksloc"], 3)} KSLOC · '
            f'prazo {fmt(item["prazo_meses"])} meses · equipe média '
            f'{fmt(item["equipe_media"])}</text>')
        y += 84
    partes.append(
        '<text x="40" y="436" font-family="Georgia, serif" font-size="15" '
        'font-style="italic" fill="#33566b">Faixa de cenário, não promessa: '
        'tamanho ×0,75 / ×1,00 / ×1,40, COCOMO recalculado em cada '
        'ponta.</text>')
    partes.append("</svg>")
    return "\n".join(partes) + "\n"
