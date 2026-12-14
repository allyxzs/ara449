"""Servidor local da Trena — somente 127.0.0.1, somente biblioteca padrão.

API JSON:
  GET  /                interface (canteiro: planta, trena, prancheta)
  GET  /api/saude       {"ok": true, ...}
  GET  /api/demo        estimativa do exemplo embutido determinístico
  GET  /api/grafico.svg gráfico SVG das faixas do exemplo
  POST /api/estimar     {"inventario": {...}, "caracteristicas"?|[14],
                         "tdi"?, "linguagem"?, "modo"?}
                        ou {"ksloc": n, "modo"?}
                        ou {"loc_por_linguagem": {...}, "modo"?}
Erros: 400 entrada inválida · 404 rota desconhecida · 405 método errado.

A API não escaneia o disco: medir código existente é trabalho do CLI
(`scan`), com o caminho apontado pela pessoa no terminal. Pela web só
entram números do inventário — nada de caminho arbitrário via HTTP.
"""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import __version__
from .core import (estimar_por_inventario, estimar_por_ksloc,
                   estimar_por_loc_por_linguagem, exemplo)
from .report import grafico_svg
from .web import PAGINA

HOST = "127.0.0.1"
PORTA_PADRAO = 4490
LIMITE_CORPO = 65_536  # inventário é pequeno; 64 KiB sobra


def estimar_payload(dados) -> dict:
    """Valida o corpo de POST /api/estimar e devolve a estimativa."""
    if not isinstance(dados, dict):
        raise ValueError("o corpo deve ser um objeto JSON")
    origens = [chave for chave in ("inventario", "ksloc", "loc_por_linguagem")
               if chave in dados]
    if len(origens) != 1:
        raise ValueError(
            "informe exatamente uma origem: inventario, ksloc ou "
            "loc_por_linguagem")
    permitidas = {"inventario", "caracteristicas", "tdi", "linguagem",
                  "modo", "ksloc", "loc_por_linguagem"}
    extras = set(dados) - permitidas
    if extras:
        raise ValueError("campos desconhecidos: " + ", ".join(sorted(extras)))
    modo = dados.get("modo", "organico")
    if not isinstance(modo, str):
        raise ValueError("modo deve ser texto")
    if origens[0] == "inventario":
        linguagem = dados.get("linguagem", "python")
        if not isinstance(linguagem, str):
            raise ValueError("linguagem deve ser texto")
        return estimar_por_inventario(
            dados["inventario"], dados.get("caracteristicas"),
            dados.get("tdi"), linguagem, modo)
    if "caracteristicas" in dados or "tdi" in dados or "linguagem" in dados:
        raise ValueError(
            "caracteristicas/tdi/linguagem só fazem sentido com inventario")
    if origens[0] == "ksloc":
        return estimar_por_ksloc(dados["ksloc"], modo)
    return estimar_por_loc_por_linguagem(dados["loc_por_linguagem"], modo)


class Manipulador(BaseHTTPRequestHandler):
    server_version = f"Trena/{__version__}"

    def _enviar(self, status: int, corpo: bytes, tipo: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(corpo)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(corpo)

    def _json(self, status: int, dados: dict) -> None:
        self._enviar(status,
                     json.dumps(dados, ensure_ascii=False).encode("utf-8"),
                     "application/json; charset=utf-8")

    def _erro(self, status: int, mensagem: str) -> None:
        self._json(status, {"erro": mensagem})

    def log_message(self, formato, *args):  # silêncio no terminal
        pass

    def do_GET(self) -> None:
        rota = self.path.split("?", 1)[0]
        if rota == "/":
            self._enviar(200, PAGINA.encode("utf-8"),
                         "text/html; charset=utf-8")
        elif rota == "/api/saude":
            self._json(200, {"ok": True, "app": "ara449-trena",
                             "versao": __version__})
        elif rota == "/api/demo":
            self._json(200, exemplo())
        elif rota == "/api/grafico.svg":
            self._enviar(200, grafico_svg(exemplo()).encode("utf-8"),
                         "image/svg+xml; charset=utf-8")
        elif rota == "/api/estimar":
            self._erro(405, "use POST /api/estimar")
        else:
            self._erro(404, f"rota desconhecida: {rota}")

    def do_POST(self) -> None:
        rota = self.path.split("?", 1)[0]
        if rota != "/api/estimar":
            if rota in ("/", "/api/saude", "/api/demo", "/api/grafico.svg"):
                self._erro(405, f"POST não é aceito em {rota}")
            else:
                self._erro(404, f"rota desconhecida: {rota}")
            return
        try:
            tamanho = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            self._erro(400, "Content-Length inválido")
            return
        if tamanho <= 0 or tamanho > LIMITE_CORPO:
            self._erro(400, f"corpo deve ter entre 1 e {LIMITE_CORPO} bytes")
            return
        bruto = self.rfile.read(tamanho)
        try:
            dados = json.loads(bruto.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            self._erro(400, "corpo não é JSON válido em UTF-8")
            return
        try:
            self._json(200, estimar_payload(dados))
        except ValueError as exc:
            self._erro(400, str(exc))

    def _metodo_errado(self) -> None:
        rota = self.path.split("?", 1)[0]
        if rota in ("/", "/api/saude", "/api/demo", "/api/grafico.svg",
                    "/api/estimar"):
            self._erro(405, f"método {self.command} não é aceito em {rota}")
        else:
            self._erro(404, f"rota desconhecida: {rota}")

    do_PUT = _metodo_errado
    do_PATCH = _metodo_errado
    do_DELETE = _metodo_errado
    do_HEAD = _metodo_errado
    do_OPTIONS = _metodo_errado


def servir(porta: int = PORTA_PADRAO) -> None:
    servidor = ThreadingHTTPServer((HOST, porta), Manipulador)
    print(f"ARA 449 · Trena em http://{HOST}:{porta} "
          "(Ctrl+C para recolher a trena)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nTrena recolhida. Até a próxima obra.")
    finally:
        servidor.server_close()
