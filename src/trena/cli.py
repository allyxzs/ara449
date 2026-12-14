"""CLI da Trena: demo · scan · serve · grafico · help."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from . import __version__
from .core import LOC_POR_PF, MODOS, estimar_por_inventario, exemplo
from .report import grafico_svg, relatorio
from .scan import estimar_caminho
from .server import PORTA_PADRAO, servir

AJUDA = """ARA 449 · Trena — medir antes de prometer
Estimativa local de tamanho e esforço: pontos de função simplificados
e COCOMO básico, com faixas e premissas à mostra. Sem rede, sem nuvem.

Uso:
  ./bin/ara449 demo [--json]
      Estima o exemplo embutido (sisteminha de pedidos, determinístico).

  ./bin/ara449 scan <caminho> [--modo organico|semi|embutido] [--json]
      Se <caminho> for uma pasta/arquivo de código, conta as linhas
      localmente (somente leitura) e estima pelo tamanho contado,
      com PF por backfiring. Se for um arquivo .json de inventário
      ({"inventario": {...}, "caracteristicas": [14 notas] ou "tdi": n,
      "linguagem": "python", "modo": "organico"}), estima pelos pontos
      de função do inventário.

  ./bin/ara449 serve [--porta 4490]
      Interface do canteiro em http://127.0.0.1:4490 (só local).

  ./bin/ara449 grafico [saida.svg]
      Gera o gráfico SVG das faixas do exemplo
      (padrão: assets/grafico.svg).

  ./bin/ara449 help
      Esta ajuda.

Linguagens (LOC/PF, premissa ajustável): """ + ", ".join(
    f"{nome} {valor}" for nome, valor in sorted(LOC_POR_PF.items())) + """

Estimativa é ordem de grandeza para conversar — não é promessa de
prazo, preço nem equipe. Nada sai desta máquina.
"""


def _opcoes(args: list, permitidas: dict):
    """Separa posicionais de --opcao valor / --flag. Erro vira ValueError."""
    posicionais, opcoes = [], {}
    i = 0
    while i < len(args):
        arg = args[i]
        if arg in permitidas:
            if permitidas[arg]:
                if i + 1 >= len(args):
                    raise ValueError(f"{arg} precisa de um valor")
                opcoes[arg] = args[i + 1]
                i += 2
            else:
                opcoes[arg] = True
                i += 1
        elif arg.startswith("--"):
            raise ValueError(f"opção desconhecida: {arg}")
        else:
            posicionais.append(arg)
            i += 1
    return posicionais, opcoes


def _modo(opcoes: dict) -> str:
    modo = opcoes.get("--modo", "organico")
    if modo not in MODOS:
        raise ValueError("--modo deve ser organico, semi ou embutido")
    return modo


def _emitir(resultado: dict, como_json: bool) -> None:
    if como_json:
        print(json.dumps(resultado, ensure_ascii=False, indent=2))
    else:
        print(relatorio(resultado), end="")


def _scan(caminho: str, modo: str, modo_explicito: bool) -> dict:
    alvo = Path(caminho).expanduser()
    if alvo.is_file() and alvo.suffix.lower() == ".json":
        try:
            dados = json.loads(alvo.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValueError(f"não consegui ler o inventário JSON: {exc}")
        if not isinstance(dados, dict) or "inventario" not in dados:
            raise ValueError(
                'inventário JSON deve ter a chave "inventario"')
        extras = set(dados) - {"inventario", "caracteristicas", "tdi",
                               "linguagem", "modo", "nome"}
        if extras:
            raise ValueError("campos desconhecidos no inventário: "
                             + ", ".join(sorted(extras)))
        modo_final = modo if modo_explicito else dados.get("modo", "organico")
        if not isinstance(modo_final, str) or modo_final not in MODOS:
            raise ValueError("modo deve ser organico, semi ou embutido")
        linguagem = dados.get("linguagem", "python")
        if not isinstance(linguagem, str):
            raise ValueError("linguagem deve ser texto")
        resultado = estimar_por_inventario(
            dados["inventario"], dados.get("caracteristicas"),
            dados.get("tdi"), linguagem, modo_final)
        if isinstance(dados.get("nome"), str):
            resultado["nome"] = dados["nome"]
        return resultado
    return estimar_caminho(caminho, modo)


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in ("help", "--help", "-h"):
        print(AJUDA)
        return 0
    comando, resto = args[0], args[1:]
    try:
        if comando == "demo":
            posicionais, opcoes = _opcoes(resto, {"--json": False})
            if posicionais:
                raise ValueError("demo não recebe caminho")
            _emitir(exemplo(), bool(opcoes.get("--json")))
        elif comando == "scan":
            posicionais, opcoes = _opcoes(
                resto, {"--json": False, "--modo": True})
            if len(posicionais) != 1:
                raise ValueError("scan precisa de exatamente um caminho")
            resultado = _scan(posicionais[0], _modo(opcoes),
                              "--modo" in opcoes)
            _emitir(resultado, bool(opcoes.get("--json")))
        elif comando == "serve":
            posicionais, opcoes = _opcoes(resto, {"--porta": True})
            if posicionais:
                raise ValueError("serve não recebe caminho")
            porta_bruta = opcoes.get("--porta", str(PORTA_PADRAO))
            try:
                porta = int(porta_bruta)
            except ValueError:
                raise ValueError("--porta deve ser um inteiro")
            if not 1 <= porta <= 65535:
                raise ValueError("--porta fora da faixa 1–65535")
            servir(porta)
        elif comando == "grafico":
            posicionais, opcoes = _opcoes(resto, {})
            if len(posicionais) > 1:
                raise ValueError("grafico recebe no máximo uma saída")
            saida = Path(posicionais[0] if posicionais
                         else "assets/grafico.svg")
            saida.parent.mkdir(parents=True, exist_ok=True)
            saida.write_text(grafico_svg(exemplo()), encoding="utf-8")
            print(f"gráfico gravado em {saida}")
        elif comando in ("--version", "version"):
            print(f"ara449-trena {__version__}")
        else:
            print(f"comando desconhecido: {comando}\n", file=sys.stderr)
            print(AJUDA, file=sys.stderr)
            return 2
    except ValueError as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 2
    except BrokenPipeError:
        return 0
    return 0
