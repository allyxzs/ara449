"""Testes do ARA 449 Trena — âncoras conferíveis à mão."""

import json
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

from trena.cli import main  # noqa: E402
from trena.core import (EXEMPLO_CARACTERISTICAS, EXEMPLO_INVENTARIO,  # noqa: E402
                        cocomo, estimar_por_inventario, estimar_por_ksloc,
                        estimar_por_loc_por_linguagem, exemplo, faixas,
                        pontos_funcao)
from trena.report import fmt, grafico_svg, relatorio  # noqa: E402
from trena.scan import contar_linhas, escanear, estimar_caminho  # noqa: E402
from trena.server import Manipulador, estimar_payload  # noqa: E402


class TestPontosFuncao(unittest.TestCase):
    def test_exemplo_ufp_105(self):
        pf = pontos_funcao(EXEMPLO_INVENTARIO, EXEMPLO_CARACTERISTICAS)
        self.assertEqual(pf["ufp"], 105)  # 30+25+13+27+10

    def test_detalhe_por_tipo(self):
        pf = pontos_funcao(EXEMPLO_INVENTARIO, EXEMPLO_CARACTERISTICAS)
        pontos = {i["tipo"]: i["pontos"] for i in pf["detalhe"]}
        self.assertEqual(pontos, {"EE": 30, "SE": 25, "CE": 13,
                                  "ALI": 27, "AIE": 10})

    def test_tdi_35_vaf_neutro(self):
        pf = pontos_funcao(EXEMPLO_INVENTARIO, EXEMPLO_CARACTERISTICAS)
        self.assertEqual(pf["tdi"], 35)
        self.assertEqual(pf["vaf"], 1.0)
        self.assertEqual(pf["pf_ajustados"], 105.0)

    def test_vaf_extremos(self):
        inv = {"EE": [1, 0, 0]}
        self.assertEqual(pontos_funcao(inv, tdi=0)["vaf"], 0.65)
        self.assertEqual(pontos_funcao(inv, tdi=70)["vaf"], 1.35)

    def test_sem_notas_vaf_neutro_declarado(self):
        pf = pontos_funcao({"SE": [0, 1, 0]})
        self.assertEqual((pf["tdi"], pf["vaf"]), (35, 1.0))

    def test_formato_objeto_equivale_lista(self):
        a = pontos_funcao({"EE": [4, 3, 1]}, tdi=35)
        b = pontos_funcao(
            {"EE": {"simples": 4, "media": 3, "complexa": 1}}, tdi=35)
        self.assertEqual(a["ufp"], b["ufp"])

    def test_pesos_classicos(self):
        pf = pontos_funcao({"EE": [1, 1, 1], "SE": [1, 1, 1],
                            "CE": [1, 1, 1], "ALI": [1, 1, 1],
                            "AIE": [1, 1, 1]}, tdi=35)
        self.assertEqual(pf["ufp"], 13 + 16 + 13 + 32 + 22)

    def test_erros_de_inventario(self):
        for inv in ({}, {"XX": [1, 0, 0]}, {"EE": [0, 0, 0]},
                    {"EE": [1, 2]}, {"EE": [-1, 0, 0]},
                    {"EE": [1.5, 0, 0]}, {"EE": [True, 0, 0]},
                    {"EE": {"enorme": 1}}, "nada"):
            with self.assertRaises(ValueError, msg=repr(inv)):
                pontos_funcao(inv, tdi=35)

    def test_erros_de_caracteristicas(self):
        inv = {"EE": [1, 0, 0]}
        for notas in ([0] * 13, [0] * 15, [6] + [0] * 13, [-1] + [0] * 13):
            with self.assertRaises(ValueError):
                pontos_funcao(inv, notas)
        with self.assertRaises(ValueError):
            pontos_funcao(inv, [0] * 14, tdi=10)
        with self.assertRaises(ValueError):
            pontos_funcao(inv, tdi=71)


class TestCocomo(unittest.TestCase):
    def test_ancora_exemplo(self):
        c = cocomo(5.565, "organico")
        self.assertAlmostEqual(c["esforco_pessoa_mes"], 14.552904, places=5)
        self.assertAlmostEqual(c["prazo_meses"], 6.916094, places=5)
        self.assertAlmostEqual(c["equipe_media"], 2.104209, places=5)

    def test_ancora_10_ksloc(self):
        c = cocomo(10, "organico")
        self.assertAlmostEqual(c["esforco_pessoa_mes"], 26.928443, places=5)
        self.assertAlmostEqual(c["prazo_meses"], 8.738166, places=5)

    def test_modos_crescem(self):
        esforcos = [cocomo(5.565, m)["esforco_pessoa_mes"]
                    for m in ("organico", "semi", "embutido")]
        self.assertEqual(esforcos, sorted(esforcos))
        self.assertAlmostEqual(esforcos[1], 20.513617, places=5)
        self.assertAlmostEqual(esforcos[2], 28.239741, places=5)

    def test_equipe_e_esforco_sobre_prazo(self):
        c = cocomo(32, "semi")
        self.assertAlmostEqual(
            c["equipe_media"],
            c["esforco_pessoa_mes"] / c["prazo_meses"], places=5)

    def test_erros(self):
        for ksloc in (0, -1, "5", True, float("inf"), 100_001):
            with self.assertRaises(ValueError, msg=repr(ksloc)):
                cocomo(ksloc)
        with self.assertRaises(ValueError):
            cocomo(5, "turbo")

    def test_faixas_recalculam(self):
        f = faixas(5.565, "organico")
        self.assertAlmostEqual(f["baixa"]["ksloc"], 4.17375)
        self.assertAlmostEqual(f["alta"]["ksloc"], 7.791)
        self.assertAlmostEqual(f["baixa"]["esforco_pessoa_mes"],
                               10.758804, places=5)
        self.assertAlmostEqual(f["alta"]["esforco_pessoa_mes"],
                               20.719731, places=5)
        self.assertLess(f["baixa"]["prazo_meses"], f["central"]["prazo_meses"])
        self.assertLess(f["central"]["prazo_meses"], f["alta"]["prazo_meses"])


class TestEstimativas(unittest.TestCase):
    def test_exemplo_completo(self):
        r = exemplo()
        self.assertEqual(r["loc_estimadas"], 5565)  # 105 PF × 53
        self.assertEqual(r["ksloc"], 5.565)
        self.assertAlmostEqual(r["cocomo"]["esforco_pessoa_mes"],
                               14.552904, places=5)
        self.assertIn("semi", r["comparacao_modos"])
        self.assertTrue(any("não promessa" in p or "não é promessa" in p
                            or "não promessa" in p.replace("é ", "")
                            for p in r["premissas"]))

    def test_linguagem_muda_loc_nao_pf(self):
        py = estimar_por_inventario(EXEMPLO_INVENTARIO, tdi=35,
                                    linguagem="python")
        c = estimar_por_inventario(EXEMPLO_INVENTARIO, tdi=35,
                                   linguagem="c")
        self.assertEqual(py["pontos_funcao"]["pf_ajustados"],
                         c["pontos_funcao"]["pf_ajustados"])
        self.assertEqual(c["loc_estimadas"], 105 * 128)
        with self.assertRaises(ValueError):
            estimar_por_inventario(EXEMPLO_INVENTARIO, tdi=35,
                                   linguagem="klingon")

    def test_por_ksloc(self):
        r = estimar_por_ksloc(10)
        self.assertEqual(r["origem"], "ksloc")
        self.assertEqual(r["loc_estimadas"], 10000)

    def test_backfiring(self):
        r = estimar_por_loc_por_linguagem({"python": 5300, "sql": 2100})
        self.assertEqual(r["pf_backfiring"], 200.0)  # 100 + 100
        self.assertEqual(r["ksloc"], 7.4)
        with self.assertRaises(ValueError):
            estimar_por_loc_por_linguagem({"python": 0})
        with self.assertRaises(ValueError):
            estimar_por_loc_por_linguagem({"brainfuck": 10})

    def test_relatorio_ancoras_pt_br(self):
        texto = relatorio(exemplo())
        for trecho in ("UFP = 105 PF", "VAF = 0,65 + 0,01×35 = 1,00",
                       "5.565 LOC", "14,55 pessoa-mês", "6,92 meses",
                       "não é promessa"):
            self.assertIn(trecho, texto)

    def test_fmt_pt_br(self):
        self.assertEqual(fmt(1234.5), "1.234,50")
        self.assertEqual(fmt(5.565, 3), "5,565")

    def test_grafico_byte_a_byte(self):
        esperado = (RAIZ / "assets" / "grafico.svg").read_text(
            encoding="utf-8")
        self.assertEqual(grafico_svg(exemplo()), esperado)
        self.assertIn("14,55", esperado)


class TestScan(unittest.TestCase):
    def test_contar_linhas(self):
        texto = "x = 1\n\n# comentário\n   \ny = 2  # fim\n"
        self.assertEqual(contar_linhas(texto, ("#",)),
                         {"loc": 2, "brancas": 2, "comentarios": 1})

    def _projeto(self, raiz: Path):
        (raiz / "app.py").write_text(
            "# topo\nimport os\n\nprint(os.name)\n", encoding="utf-8")
        (raiz / "web.js").write_text(
            "// topo\nconst x = 1;\n/* bloco\n * meio\n */\n",
            encoding="utf-8")
        (raiz / "notas.md").write_text("# não conta\n", encoding="utf-8")
        git = raiz / ".git"
        git.mkdir()
        (git / "escondido.py").write_text("x = 1\n" * 50, encoding="utf-8")
        nm = raiz / "node_modules"
        nm.mkdir()
        (nm / "lib.js").write_text("var a;\n" * 50, encoding="utf-8")

    def test_escanear_ignora_vendored(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            self._projeto(raiz)
            inv = escanear(raiz)
            self.assertEqual(inv["arquivos_contados"], 2)
            self.assertEqual(inv["loc"], 3)  # 2 python + 1 javascript
            por = {i["linguagem"]: i for i in inv["por_linguagem"]}
            self.assertEqual(por["python"]["comentarios"], 1)
            self.assertEqual(por["javascript"]["comentarios"], 4)

    def test_estimar_caminho(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            (raiz / "a.py").write_text("x = 1\n" * 5300, encoding="utf-8")
            r = estimar_caminho(raiz)
            self.assertEqual(r["ksloc"], 5.3)
            self.assertEqual(r["pf_backfiring"], 100.0)

    def test_caminho_inexistente_e_vazio(self):
        with self.assertRaises(ValueError):
            escanear("/nao/existe/mesmo")
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                estimar_caminho(tmp)

    def test_binario_ignorado(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            (raiz / "x.py").write_bytes(b"x = 1\n\x00\x01\n")
            inv = escanear(raiz)
            self.assertEqual(inv["arquivos_contados"], 0)
            self.assertEqual(inv["arquivos_ignorados"], 1)


class TestCli(unittest.TestCase):
    def test_help_e_demo(self):
        self.assertEqual(main(["help"]), 0)
        self.assertEqual(main(["demo"]), 0)
        self.assertEqual(main(["demo", "--json"]), 0)

    def test_comando_desconhecido(self):
        self.assertEqual(main(["voar"]), 2)

    def test_scan_inventario_exemplo(self):
        self.assertEqual(
            main(["scan", str(RAIZ / "exemplo" / "inventario.json")]), 0)

    def test_scan_erros(self):
        self.assertEqual(main(["scan"]), 2)
        self.assertEqual(main(["scan", "/nao/existe"]), 2)
        self.assertEqual(main(["scan", ".", "--modo", "turbo"]), 2)

    def test_grafico_para_tmp(self):
        with tempfile.TemporaryDirectory() as tmp:
            saida = Path(tmp) / "g.svg"
            self.assertEqual(main(["grafico", str(saida)]), 0)
            self.assertEqual(
                saida.read_text(encoding="utf-8"),
                (RAIZ / "assets" / "grafico.svg").read_text(encoding="utf-8"))


class TestApi(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = ThreadingHTTPServer(("127.0.0.1", 0), Manipulador)
        cls.porta = cls.servidor.server_address[1]
        cls.fio = threading.Thread(target=cls.servidor.serve_forever,
                                   daemon=True)
        cls.fio.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()
        cls.servidor.server_close()

    def _pedir(self, rota, metodo="GET", corpo=None):
        dados = None
        cabecalhos = {}
        if corpo is not None:
            dados = corpo if isinstance(corpo, bytes) else json.dumps(
                corpo).encode("utf-8")
            cabecalhos["Content-Type"] = "application/json"
        pedido = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}{rota}", data=dados,
            headers=cabecalhos, method=metodo)
        try:
            with urllib.request.urlopen(pedido, timeout=5) as resp:
                return resp.status, resp.read().decode("utf-8")
        except urllib.error.HTTPError as exc:
            return exc.code, exc.read().decode("utf-8")

    def test_pagina_canteiro(self):
        status, corpo = self._pedir("/")
        self.assertEqual(status, 200)
        for trecho in ("Trena", "Prancheta de orçamento", "capacete",
                       "barbante", "planta", "não é promessa"):
            self.assertIn(trecho.lower(), corpo.lower())
        self.assertNotIn("http://cdn", corpo)
        self.assertNotIn("https://cdn", corpo)

    def test_saude_e_demo(self):
        status, corpo = self._pedir("/api/saude")
        self.assertEqual(status, 200)
        self.assertTrue(json.loads(corpo)["ok"])
        status, corpo = self._pedir("/api/demo")
        dados = json.loads(corpo)
        self.assertEqual(status, 200)
        self.assertEqual(dados["pontos_funcao"]["ufp"], 105)

    def test_estimar_inventario(self):
        status, corpo = self._pedir("/api/estimar", "POST", {
            "inventario": EXEMPLO_INVENTARIO, "tdi": 35})
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(corpo)["ksloc"], 5.565)

    def test_estimar_ksloc_e_loc(self):
        status, _ = self._pedir("/api/estimar", "POST", {"ksloc": 10})
        self.assertEqual(status, 200)
        status, _ = self._pedir("/api/estimar", "POST",
                                {"loc_por_linguagem": {"python": 530}})
        self.assertEqual(status, 200)

    def test_400(self):
        for corpo in ({"inventario": {"XX": [1, 0, 0]}},
                      {"ksloc": -1}, {"ksloc": 1, "inventario": {}},
                      {"surpresa": 1}, {"ksloc": 1, "tdi": 3}, {}):
            status, _ = self._pedir("/api/estimar", "POST", corpo)
            self.assertEqual(status, 400, repr(corpo))
        status, _ = self._pedir("/api/estimar", "POST", b"{quebrado")
        self.assertEqual(status, 400)

    def test_404_e_405(self):
        self.assertEqual(self._pedir("/api/nada")[0], 404)
        self.assertEqual(self._pedir("/api/nada", "POST", {})[0], 404)
        self.assertEqual(self._pedir("/api/estimar")[0], 405)
        self.assertEqual(self._pedir("/", "POST", {})[0], 405)
        self.assertEqual(self._pedir("/api/demo", "PUT", {})[0], 405)
        self.assertEqual(self._pedir("/api/demo", "DELETE")[0], 405)

    def test_payload_direto(self):
        with self.assertRaises(ValueError):
            estimar_payload(["não", "objeto"])
        with self.assertRaises(ValueError):
            estimar_payload({"inventario": {"EE": [1, 0, 0]},
                             "modo": 3})


if __name__ == "__main__":
    unittest.main()
