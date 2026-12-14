"""Leitura local do código para estimar tamanho a partir do que já existe.

Somente leitura, somente o caminho que o usuário apontou, sem seguir links
simbólicos e sem rede. A contagem de linhas é heurística declarada:
  - linha em branco: só espaços;
  - comentário: a linha (sem espaços à esquerda) começa com o marcador da
    linguagem (#, //, /*, * ou --);
  - código: todo o resto.
Não há análise sintática: comentário no fim de uma linha de código conta
como código, e marcador dentro de string no início da linha pode contar
como comentário. É uma trena, não um paquímetro.
"""

from __future__ import annotations

import os
from pathlib import Path

from .core import estimar_por_loc_por_linguagem

# extensão -> (linguagem, marcadores de comentário de linha inteira)
EXTENSOES = {
    ".py": ("python", ("#",)),
    ".js": ("javascript", ("//", "/*", "*")),
    ".mjs": ("javascript", ("//", "/*", "*")),
    ".ts": ("typescript", ("//", "/*", "*")),
    ".tsx": ("typescript", ("//", "/*", "*")),
    ".java": ("java", ("//", "/*", "*")),
    ".go": ("go", ("//", "/*", "*")),
    ".rs": ("rust", ("//", "/*", "*")),
    ".c": ("c", ("//", "/*", "*")),
    ".h": ("c", ("//", "/*", "*")),
    ".cpp": ("cpp", ("//", "/*", "*")),
    ".cc": ("cpp", ("//", "/*", "*")),
    ".hpp": ("cpp", ("//", "/*", "*")),
    ".cs": ("csharp", ("//", "/*", "*")),
    ".php": ("php", ("//", "#", "/*", "*")),
    ".rb": ("ruby", ("#",)),
    ".sql": ("sql", ("--", "/*", "*")),
    ".sh": ("shell", ("#",)),
}

IGNORAR_DIRETORIOS = {
    ".git", ".hg", ".svn", "__pycache__", "node_modules", ".venv", "venv",
    ".tox", ".mypy_cache", ".pytest_cache", "dist", "build", "target",
    ".idea", ".vscode",
}

TAMANHO_MAXIMO_ARQUIVO = 2_000_000  # bytes; acima disso, conta como ignorado
MAXIMO_ARQUIVOS = 20_000


def contar_linhas(texto: str, marcadores: tuple) -> dict:
    codigo = brancas = comentarios = 0
    for linha in texto.splitlines():
        limpa = linha.strip()
        if not limpa:
            brancas += 1
        elif limpa.startswith(marcadores):
            comentarios += 1
        else:
            codigo += 1
    return {"loc": codigo, "brancas": brancas, "comentarios": comentarios}


def _contar_arquivo(caminho: Path, marcadores: tuple):
    """None se o arquivo for grande demais ou parecer binário."""
    try:
        if caminho.stat().st_size > TAMANHO_MAXIMO_ARQUIVO:
            return None
        dados = caminho.read_bytes()
    except OSError:
        return None
    if b"\x00" in dados:
        return None
    texto = dados.decode("utf-8", errors="replace")
    return contar_linhas(texto, marcadores)


def escanear(raiz) -> dict:
    """Conta arquivos e linhas de código sob `raiz` (arquivo ou diretório)."""
    base = Path(raiz).expanduser()
    if not base.exists():
        raise ValueError(f"caminho não existe: {raiz}")
    por_linguagem: dict = {}
    arquivos = ignorados = 0

    def registrar(caminho: Path) -> None:
        nonlocal arquivos, ignorados
        info = EXTENSOES.get(caminho.suffix.lower())
        if info is None:
            ignorados += 1
            return
        linguagem, marcadores = info
        contagem = _contar_arquivo(caminho, marcadores)
        if contagem is None:
            ignorados += 1
            return
        arquivos += 1
        balde = por_linguagem.setdefault(
            linguagem,
            {"linguagem": linguagem, "arquivos": 0, "loc": 0,
             "brancas": 0, "comentarios": 0})
        balde["arquivos"] += 1
        for chave in ("loc", "brancas", "comentarios"):
            balde[chave] += contagem[chave]

    if base.is_file():
        registrar(base)
    else:
        for dirpath, dirnames, filenames in os.walk(base, followlinks=False):
            dirnames[:] = sorted(
                d for d in dirnames
                if d not in IGNORAR_DIRETORIOS
                and not os.path.islink(os.path.join(dirpath, d)))
            for nome in sorted(filenames):
                caminho = Path(dirpath) / nome
                if caminho.is_symlink():
                    ignorados += 1
                    continue
                if arquivos + ignorados >= MAXIMO_ARQUIVOS:
                    raise ValueError(
                        f"mais de {MAXIMO_ARQUIVOS} arquivos: aponte para "
                        "uma subpasta menor")
                registrar(caminho)

    linguagens = [por_linguagem[k] for k in sorted(por_linguagem)]
    return {
        "caminho": str(base),
        "arquivos_contados": arquivos,
        "arquivos_ignorados": ignorados,
        "loc": sum(item["loc"] for item in linguagens),
        "brancas": sum(item["brancas"] for item in linguagens),
        "comentarios": sum(item["comentarios"] for item in linguagens),
        "por_linguagem": linguagens,
    }


def estimar_caminho(raiz, modo: str = "organico") -> dict:
    """Escaneia e estima; diretório sem código contável é erro claro."""
    inventario_codigo = escanear(raiz)
    if inventario_codigo["loc"] == 0:
        raise ValueError(
            "nenhuma linha de código contável nesse caminho "
            f"({inventario_codigo['arquivos_contados']} arquivos contados, "
            f"{inventario_codigo['arquivos_ignorados']} ignorados)")
    loc_por_linguagem = {
        item["linguagem"]: item["loc"]
        for item in inventario_codigo["por_linguagem"] if item["loc"] > 0
    }
    resultado = estimar_por_loc_por_linguagem(loc_por_linguagem, modo)
    resultado["codigo"] = inventario_codigo
    resultado["premissas"] = resultado["premissas"] + [
        "LOC contadas localmente por heurística de linha (branco × "
        "comentário de linha inteira × código), sem análise sintática; "
        "pastas como .git, node_modules e __pycache__ ficam de fora e "
        "links simbólicos não são seguidos.",
    ]
    return resultado
