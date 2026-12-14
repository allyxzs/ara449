"""Núcleo do ARA 449 Trena: pontos de função simplificados e COCOMO básico.

Tudo é conta local e determinística, sem rede. As premissas ficam explícitas
nas constantes abaixo e são repetidas em cada resultado, porque estimativa
sem premissa à mostra vira promessa disfarçada.

Pontos de função (simplificado, pesos clássicos do IFPUG):
  cada função é contada como simples/média/complexa pelo inventário que o
  usuário fornece — a Trena NÃO deriva complexidade de DET/RET/FTR e não é
  uma contagem certificada. UFP = soma dos pesos. O fator de ajuste legado
  usa as 14 características gerais (0–5 cada): VAF = 0,65 + 0,01 × TDI,
  com TDI entre 0 e 70, logo VAF entre 0,65 e 1,35. PF ajustados = UFP × VAF.

Conversão PF → LOC ("gearing"): fatores LOC/PF por linguagem são premissas
ajustáveis desta ferramenta (ordem de grandeza das tabelas clássicas de
Capers Jones), não constantes da natureza. Trocar a linguagem muda o tamanho
em LOC, não o tamanho funcional.

COCOMO básico (Boehm, 1981):
  esforço  PM = a × KSLOC^b          (pessoa-mês)
  prazo    T  = c × PM^d             (meses)
  equipe média = PM / T              (pessoas)
  orgânico a=2,4 b=1,05 · semi-destacado a=3,0 b=1,12 · embutido a=3,6 b=1,20
  (c=2,5 nos três; d=0,38 / 0,35 / 0,32.)

Faixas: baixa = tamanho × 0,75, central = tamanho, alta = tamanho × 1,40,
com o COCOMO recalculado em cada ponta. É uma faixa de cenário escolhida,
não um intervalo de confiança estatístico.
"""

from __future__ import annotations

import math

# --- pontos de função -------------------------------------------------------

PESOS = {
    "EE": (3, 4, 6),    # entrada externa
    "SE": (4, 5, 7),    # saída externa
    "CE": (3, 4, 6),    # consulta externa
    "ALI": (7, 10, 15),  # arquivo lógico interno
    "AIE": (5, 7, 10),  # arquivo de interface externa
}

ROTULOS = {
    "EE": "Entradas externas (EE)",
    "SE": "Saídas externas (SE)",
    "CE": "Consultas externas (CE)",
    "ALI": "Arquivos lógicos internos (ALI)",
    "AIE": "Arquivos de interface externa (AIE)",
}

COMPLEXIDADES = ("simples", "media", "complexa")

CARACTERISTICAS = [
    "comunicação de dados",
    "processamento distribuído",
    "desempenho",
    "uso intenso de configuração",
    "taxa de transações",
    "entrada de dados online",
    "eficiência do usuário final",
    "atualização online",
    "processamento complexo",
    "reusabilidade",
    "facilidade de instalação",
    "facilidade de operação",
    "múltiplos locais",
    "facilidade de mudança",
]

# --- conversão PF -> LOC (premissa ajustável) -------------------------------

LOC_POR_PF = {
    "python": 53,
    "javascript": 47,
    "typescript": 47,
    "java": 53,
    "go": 60,
    "rust": 60,
    "c": 128,
    "cpp": 64,
    "csharp": 54,
    "php": 67,
    "ruby": 53,
    "sql": 21,
    "shell": 100,
}

# --- COCOMO básico ----------------------------------------------------------

MODOS = {
    "organico": {"a": 2.4, "b": 1.05, "c": 2.5, "d": 0.38,
                 "rotulo": "orgânico"},
    "semi": {"a": 3.0, "b": 1.12, "c": 2.5, "d": 0.35,
             "rotulo": "semi-destacado"},
    "embutido": {"a": 3.6, "b": 1.20, "c": 2.5, "d": 0.32,
                 "rotulo": "embutido"},
}

FATORES_FAIXA = {"baixa": 0.75, "central": 1.0, "alta": 1.40}

LIMITE_KSLOC = 100_000.0
LIMITE_CONTAGEM = 1_000_000


def _inteiro(valor, campo: str) -> int:
    if isinstance(valor, bool) or not isinstance(valor, int):
        raise ValueError(f"{campo} deve ser um inteiro")
    if valor < 0 or valor > LIMITE_CONTAGEM:
        raise ValueError(f"{campo} fora da faixa 0–{LIMITE_CONTAGEM}")
    return valor


def _numero(valor, campo: str) -> float:
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        raise ValueError(f"{campo} deve ser um número")
    numero = float(valor)
    if not math.isfinite(numero):
        raise ValueError(f"{campo} deve ser finito")
    return numero


def normalizar_inventario(inventario) -> dict:
    """Aceita {tipo: [simples, media, complexa]} ou {tipo: {complexidade: n}}.

    Tipos ausentes valem zero; tipos desconhecidos são erro (400), para um
    erro de digitação não virar estimativa silenciosamente menor.
    """
    if not isinstance(inventario, dict) or not inventario:
        raise ValueError("inventario deve ser um objeto não vazio")
    desconhecidos = set(inventario) - set(PESOS)
    if desconhecidos:
        raise ValueError(
            "tipos de função desconhecidos: "
            + ", ".join(sorted(desconhecidos))
            + " (use EE, SE, CE, ALI, AIE)")
    normalizado = {}
    for tipo in PESOS:
        bruto = inventario.get(tipo, [0, 0, 0])
        if isinstance(bruto, dict):
            extras = set(bruto) - set(COMPLEXIDADES)
            if extras:
                raise ValueError(
                    f"{tipo}: complexidades desconhecidas: "
                    + ", ".join(sorted(extras)))
            contagens = [_inteiro(bruto.get(c, 0), f"{tipo}.{c}")
                         for c in COMPLEXIDADES]
        elif isinstance(bruto, (list, tuple)):
            if len(bruto) != 3:
                raise ValueError(
                    f"{tipo} deve ter 3 contagens [simples, media, complexa]")
            contagens = [_inteiro(v, f"{tipo}[{i}]")
                         for i, v in enumerate(bruto)]
        else:
            raise ValueError(f"{tipo} deve ser lista de 3 contagens ou objeto")
        normalizado[tipo] = contagens
    if sum(sum(c) for c in normalizado.values()) == 0:
        raise ValueError("inventario vazio: nenhuma função contada")
    return normalizado


def validar_caracteristicas(caracteristicas) -> list:
    if (not isinstance(caracteristicas, (list, tuple))
            or len(caracteristicas) != 14):
        raise ValueError("caracteristicas deve ser uma lista com 14 notas")
    notas = []
    for i, valor in enumerate(caracteristicas):
        nota = _inteiro(valor, f"caracteristicas[{i}]")
        if nota > 5:
            raise ValueError(f"caracteristicas[{i}] fora da faixa 0–5")
        notas.append(nota)
    return notas


def pontos_funcao(inventario, caracteristicas=None, tdi=None) -> dict:
    """UFP, TDI, VAF e PF ajustados, com o detalhe por tipo de função."""
    inv = normalizar_inventario(inventario)
    if caracteristicas is not None and tdi is not None:
        raise ValueError("informe caracteristicas ou tdi, não os dois")
    if caracteristicas is not None:
        notas = validar_caracteristicas(caracteristicas)
        total_tdi = sum(notas)
    elif tdi is not None:
        total_tdi = _inteiro(tdi, "tdi")
        if total_tdi > 70:
            raise ValueError("tdi fora da faixa 0–70")
        notas = None
    else:
        # Sem notas, TDI=35 (média 2,5) deixa o VAF neutro em 1,00 — e a
        # premissa aparece no resultado, não escondida num padrão mudo.
        total_tdi = 35
        notas = None
    detalhe = []
    ufp = 0
    for tipo, pesos in PESOS.items():
        contagens = inv[tipo]
        pontos = sum(n * p for n, p in zip(contagens, pesos))
        ufp += pontos
        detalhe.append({
            "tipo": tipo,
            "rotulo": ROTULOS[tipo],
            "contagens": dict(zip(COMPLEXIDADES, contagens)),
            "pesos": dict(zip(COMPLEXIDADES, pesos)),
            "pontos": pontos,
        })
    vaf = 0.65 + 0.01 * total_tdi
    return {
        "inventario": inv,
        "detalhe": detalhe,
        "ufp": ufp,
        "caracteristicas": notas,
        "tdi": total_tdi,
        "vaf": round(vaf, 6),
        "pf_ajustados": round(ufp * vaf, 6),
    }


def cocomo(ksloc, modo: str = "organico") -> dict:
    """COCOMO básico para um tamanho em KSLOC (milhares de linhas)."""
    if modo not in MODOS:
        raise ValueError("modo deve ser organico, semi ou embutido")
    tamanho = _numero(ksloc, "ksloc")
    if tamanho <= 0 or tamanho > LIMITE_KSLOC:
        raise ValueError(f"ksloc fora da faixa (0, {LIMITE_KSLOC:g}]")
    coef = MODOS[modo]
    pm = coef["a"] * tamanho ** coef["b"]
    prazo = coef["c"] * pm ** coef["d"]
    return {
        "modo": modo,
        "rotulo_modo": coef["rotulo"],
        "coeficientes": {k: coef[k] for k in ("a", "b", "c", "d")},
        "ksloc": round(tamanho, 6),
        "loc": round(tamanho * 1000, 3),
        "esforco_pessoa_mes": round(pm, 6),
        "prazo_meses": round(prazo, 6),
        "equipe_media": round(pm / prazo, 6),
    }


def faixas(ksloc, modo: str = "organico") -> dict:
    """Baixa/central/alta: fatores de tamanho com COCOMO recalculado."""
    tamanho = _numero(ksloc, "ksloc")
    resultado = {}
    for nome, fator in FATORES_FAIXA.items():
        item = cocomo(tamanho * fator, modo)
        item["fator_tamanho"] = fator
        resultado[nome] = item
    return resultado


def _premissas(modo: str, linguagem: str | None = None) -> list:
    premissas = [
        "Pontos de função simplificados: complexidade (simples/média/"
        "complexa) vem do inventário informado; sem derivação DET/RET/FTR "
        "e sem certificação IFPUG.",
        "VAF legado = 0,65 + 0,01 × TDI (14 características de 0 a 5).",
        f"COCOMO básico (Boehm, 1981), modo {MODOS[modo]['rotulo']}: "
        f"PM = {MODOS[modo]['a']} × KSLOC^{MODOS[modo]['b']}; "
        f"prazo = {MODOS[modo]['c']} × PM^{MODOS[modo]['d']}.",
        "Faixas de cenário: tamanho ×0,75 (baixa) e ×1,40 (alta), com o "
        "COCOMO recalculado em cada ponta — não é intervalo de confiança.",
        "Estimativa é ordem de grandeza para conversar, não promessa de "
        "prazo, preço ou equipe.",
    ]
    if linguagem is not None:
        premissas.insert(
            2,
            f"Conversão PF → LOC em {linguagem}: "
            f"{LOC_POR_PF[linguagem]} LOC/PF (premissa ajustável da "
            "ferramenta, na ordem das tabelas clássicas de gearing).")
    return premissas


def estimar_por_inventario(inventario, caracteristicas=None, tdi=None,
                           linguagem: str = "python",
                           modo: str = "organico") -> dict:
    if linguagem not in LOC_POR_PF:
        raise ValueError("linguagem desconhecida: " + str(linguagem)
                         + " (use " + ", ".join(sorted(LOC_POR_PF)) + ")")
    if modo not in MODOS:
        raise ValueError("modo deve ser organico, semi ou embutido")
    pf = pontos_funcao(inventario, caracteristicas, tdi)
    loc = pf["pf_ajustados"] * LOC_POR_PF[linguagem]
    ksloc = loc / 1000.0
    return {
        "origem": "inventario",
        "pontos_funcao": pf,
        "linguagem": linguagem,
        "loc_por_pf": LOC_POR_PF[linguagem],
        "loc_estimadas": round(loc, 3),
        "ksloc": round(ksloc, 6),
        "cocomo": cocomo(ksloc, modo),
        "faixas": faixas(ksloc, modo),
        "premissas": _premissas(modo, linguagem),
    }


def estimar_por_ksloc(ksloc, modo: str = "organico") -> dict:
    if modo not in MODOS:
        raise ValueError("modo deve ser organico, semi ou embutido")
    central = cocomo(ksloc, modo)  # valida o tamanho
    return {
        "origem": "ksloc",
        "ksloc": central["ksloc"],
        "loc_estimadas": central["loc"],
        "cocomo": central,
        "faixas": faixas(central["ksloc"], modo),
        "premissas": _premissas(modo),
    }


def estimar_por_loc_por_linguagem(loc_por_linguagem,
                                  modo: str = "organico") -> dict:
    """Do código contado: KSLOC direto e PF por backfiring (LOC ÷ gearing)."""
    if modo not in MODOS:
        raise ValueError("modo deve ser organico, semi ou embutido")
    if not isinstance(loc_por_linguagem, dict) or not loc_por_linguagem:
        raise ValueError("loc_por_linguagem deve ser um objeto não vazio")
    desconhecidas = set(loc_por_linguagem) - set(LOC_POR_PF)
    if desconhecidas:
        raise ValueError("linguagens desconhecidas: "
                         + ", ".join(sorted(desconhecidas)))
    detalhe = []
    total_loc = 0
    total_pf = 0.0
    for linguagem in sorted(loc_por_linguagem):
        loc = _inteiro(loc_por_linguagem[linguagem],
                       f"loc_por_linguagem.{linguagem}")
        pf = loc / LOC_POR_PF[linguagem]
        total_loc += loc
        total_pf += pf
        detalhe.append({
            "linguagem": linguagem,
            "loc": loc,
            "loc_por_pf": LOC_POR_PF[linguagem],
            "pf_backfiring": round(pf, 6),
        })
    if total_loc == 0:
        raise ValueError("nenhuma linha de código contada")
    ksloc = total_loc / 1000.0
    resultado = estimar_por_ksloc(ksloc, modo)
    resultado.update({
        "origem": "codigo",
        "loc_por_linguagem": detalhe,
        "loc_contadas": total_loc,
        "pf_backfiring": round(total_pf, 6),
    })
    resultado["premissas"] = _premissas(modo) + [
        "PF por backfiring = LOC contadas ÷ LOC/PF de cada linguagem; "
        "serve para comparar ordens de grandeza, não substitui a contagem "
        "funcional pelo inventário.",
    ]
    return resultado


# --- exemplo determinístico (valores-âncora) --------------------------------
#
# Inventário de um sisteminha de pedidos:
#   EE  4×3 + 3×4 + 1×6 = 30     SE  2×4 + 2×5 + 1×7 = 25
#   CE  3×3 + 1×4 + 0×6 = 13     ALI 1×7 + 2×10 + 0×15 = 27
#   AIE 2×5 + 0×7 + 0×10 = 10    UFP = 105
# 14 características somando TDI=35 → VAF = 0,65 + 0,35 = 1,00 → 105 PF.
# Python a 53 LOC/PF → 5.565 LOC = 5,565 KSLOC.
# COCOMO orgânico: PM = 2,4 × 5,565^1,05 ≈ 14,55 pessoa-mês;
# prazo = 2,5 × 14,55^0,38 ≈ 6,92 meses; equipe média ≈ 2,10 pessoas.

EXEMPLO_INVENTARIO = {
    "EE": [4, 3, 1],
    "SE": [2, 2, 1],
    "CE": [3, 1, 0],
    "ALI": [1, 2, 0],
    "AIE": [2, 0, 0],
}

EXEMPLO_CARACTERISTICAS = [3, 2, 3, 2, 2, 3, 2, 3, 2, 2, 3, 2, 3, 3]  # soma 35


def exemplo() -> dict:
    resultado = estimar_por_inventario(
        EXEMPLO_INVENTARIO, EXEMPLO_CARACTERISTICAS,
        linguagem="python", modo="organico")
    resultado["nome"] = "sisteminha de pedidos (exemplo embutido)"
    resultado["comparacao_modos"] = {
        modo: cocomo(resultado["ksloc"], modo) for modo in MODOS
    }
    return resultado
