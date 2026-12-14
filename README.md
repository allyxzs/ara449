<p align="center">
  <img src="assets/demo.gif" alt="ARA 449 Trena em ação: a trena amarela se estende sobre a planta baixa e a conta do orçamento aparece na prancheta" width="820">
</p>

<p align="center">
  <img src="assets/logo.svg" alt="Logo do ARA 449 Trena" width="220">
</p>

<h1 align="center">ARA 449 · Trena</h1>

<p align="center"><em>Medir antes de prometer.</em></p>

A **Trena** é um estimador **local** de tamanho e esforço de software. Ela
mede a obra de dois jeitos que se conferem: pelo **inventário funcional**
(pontos de função simplificados — quantas entradas, saídas, consultas e
arquivos o sistema tem) e pelo **código que já existe** na sua máquina
(contagem de linhas, somente leitura). Nos dois casos o tamanho vira esforço
e prazo pelo **COCOMO básico**, sempre com **faixas** (baixa/central/alta) e
as **premissas à mostra**, como marca de giz no chão do canteiro.

Sem rede, sem conta, sem nuvem: o seu código e o seu inventário nunca saem
da máquina. E o carimbo na prancheta avisa: **estimativa não é promessa** —
é ordem de grandeza para conversar antes de assinar qualquer prazo.

![Interface da Trena: planta baixa em papel azulado, trena amarela, capacete, estacas com barbante e prancheta de orçamento](assets/print.png)

## O que ela faz

- **Pontos de função simplificados** a partir de um inventário que você
  anota: EE, SE, CE, ALI e AIE em complexidade simples/média/complexa, com
  os pesos clássicos (EE 3/4/6 · SE 4/5/7 · CE 3/4/6 · ALI 7/10/15 ·
  AIE 5/7/10), UFP, as 14 características gerais somadas no TDI e o fator
  de ajuste legado `VAF = 0,65 + 0,01 × TDI`.
- **Conversão PF → LOC** por linguagem (Python 53 LOC/PF, JavaScript 47,
  C 128, SQL 21, …), declarada como premissa ajustável da ferramenta — na
  ordem das tabelas clássicas de *gearing*, não uma constante da natureza.
- **COCOMO básico** (Boehm, 1981) nos três modos — orgânico,
  semi-destacado e embutido: `PM = a × KSLOC^b`,
  `prazo = c × PM^d`, equipe média = PM ÷ prazo.
- **Faixas de cenário**: tamanho ×0,75 (baixa), ×1,00 (central) e ×1,40
  (alta), com o COCOMO **recalculado em cada ponta** — não é intervalo de
  confiança estatístico, e a ferramenta diz isso em todo resultado.
- **Medição do código existente** (`scan`): conta arquivos e linhas por
  linguagem no caminho que você apontar (branco × comentário de linha
  inteira × código, heurística declarada), ignora `.git`, `node_modules`,
  `__pycache__` e afins, não segue links simbólicos, e ainda devolve os PF
  por *backfiring* (LOC ÷ LOC/PF) para comparar as duas medições.
- **Interface web em forma de canteiro de obras**: planta baixa em papel
  azulado claro com os cômodos EE/SE/CE/ALI/AIE cotados em PF, trena
  amarela estendida com as marcas, capacete no canto da planta, estacas
  com barbante vermelho marcando o terreno e a prancheta de orçamento onde
  se anota o inventário e sai a conta, carimbada.

## Como rodar

Requer apenas **Python 3.10+** (biblioteca padrão). Nada para instalar.

```bash
# demonstração com o exemplo embutido (sisteminha de pedidos)
./bin/ara449 demo

# o mesmo, em JSON
./bin/ara449 demo --json

# medir um projeto que já existe (somente leitura, local)
./bin/ara449 scan ~/meu-projeto
./bin/ara449 scan ~/meu-projeto --modo semi

# estimar pelo inventário funcional (arquivo JSON)
./bin/ara449 scan exemplo/inventario.json

# interface do canteiro (só nesta máquina)
./bin/ara449 serve            # http://127.0.0.1:4490

# regenerar o gráfico SVG das faixas do exemplo
./bin/ara449 grafico

# ajuda completa
./bin/ara449 help
```

O inventário em JSON tem este formato (complexidades como
`[simples, média, complexa]`; `caracteristicas` são as 14 notas de 0 a 5 —
ou informe só o `tdi` somado, de 0 a 70):

```json
{"nome": "meu sistema",
 "inventario": {"EE": [4, 3, 1], "SE": [2, 2, 1], "CE": [3, 1, 0],
                "ALI": [1, 2, 0], "AIE": [2, 0, 0]},
 "caracteristicas": [3, 2, 3, 2, 2, 3, 2, 3, 2, 2, 3, 2, 3, 3],
 "linguagem": "python", "modo": "organico"}
```

## A conta do exemplo, conferível à mão

O exemplo embutido é um sisteminha de pedidos. Cada número sai das fórmulas
acima, sem caixa-preta:

| tipo | conta | PF |
|---|---|---:|
| EE | 4×3 + 3×4 + 1×6 | 30 |
| SE | 2×4 + 2×5 + 1×7 | 25 |
| CE | 3×3 + 1×4 + 0×6 | 13 |
| ALI | 1×7 + 2×10 + 0×15 | 27 |
| AIE | 2×5 + 0×7 + 0×10 | 10 |
| **UFP** | 30 + 25 + 13 + 27 + 10 | **105** |

As 14 características somam **TDI = 35**, logo
`VAF = 0,65 + 0,01 × 35 = 1,00` e os PF ajustados são **105,00 PF**.
Em Python, a 53 LOC/PF: `105 × 53 = 5.565 LOC = 5,565 KSLOC`.

COCOMO orgânico (`a=2,4`, `b=1,05`, `c=2,5`, `d=0,38`):

- esforço = `2,4 × 5,565^1,05` = **14,55 pessoa-mês**
- prazo = `2,5 × 14,55^0,38` = **6,92 meses**
- equipe média = `14,55 ÷ 6,92` = **2,10 pessoas**

O mesmo tamanho nos outros modos: semi-destacado **20,51 pessoa-mês**
(7,20 meses) e embutido **28,24 pessoa-mês** (7,28 meses) — o modo é uma
premissa sobre o tipo de obra, e muda a conta mais que muita discussão.

E as faixas de cenário, com o COCOMO recalculado em cada ponta:

| faixa | tamanho | esforço | prazo | equipe média |
|---|---:|---:|---:|---:|
| baixa ×0,75 | 4,174 KSLOC | 10,76 pessoa-mês | 6,17 meses | 1,74 |
| central ×1,00 | 5,565 KSLOC | 14,55 pessoa-mês | 6,92 meses | 2,10 |
| alta ×1,40 | 7,791 KSLOC | 20,72 pessoa-mês | 7,91 meses | 2,62 |

![Gráfico das faixas de esforço do exemplo](assets/grafico.svg)

O gráfico acima é gerado pelo próprio código (`./bin/ara449 grafico`) e os
testes conferem `assets/grafico.svg` **byte a byte** contra a saída atual.

## API local

Com `./bin/ara449 serve` no ar (somente `127.0.0.1:4490`):

| rota | o que devolve |
|---|---|
| `GET /` | a interface do canteiro |
| `GET /api/saude` | `{"ok": true, "app": "ara449-trena", ...}` |
| `GET /api/demo` | a estimativa do exemplo embutido, em JSON |
| `GET /api/grafico.svg` | o gráfico das faixas do exemplo |
| `POST /api/estimar` | estima a partir de `{"inventario": {...}, "tdi": 35, "linguagem": "python", "modo": "organico"}` — ou `{"ksloc": 10}` — ou `{"loc_por_linguagem": {"python": 5300}}` |

Erros em JSON: **400** entrada inválida (tipo de função desconhecido,
contagem negativa, TDI fora de 0–70, duas origens ao mesmo tempo…),
**404** rota desconhecida, **405** método errado. A API **não escaneia o
disco**: medir código existente é trabalho do CLI `scan`, com o caminho
apontado por você no terminal. Pela web só entram números do inventário.

## Privacidade

- **100% local**: sem rede, sem telemetria, sem conta. O servidor escuta
  só em `127.0.0.1` e não aceita outro endereço.
- O `scan` lê **somente** o caminho que você apontar, somente leitura,
  sem seguir links simbólicos e pulando pastas vendorizadas (`.git`,
  `node_modules`, `__pycache__`, `.venv`, …). Arquivos binários ou acima
  de 2 MB são ignorados e contados como ignorados.
- Nada é gravado além do que você pedir (`grafico [saida.svg]`).

## Limitações (o verso da prancheta)

- **Estimativa, não promessa.** Os modelos medem ordem de grandeza para
  apoiar uma conversa; não preveem o seu projeto específico, a sua equipe
  nem os imprevistos do terreno.
- **Pontos de função simplificados**: a complexidade de cada função vem do
  inventário que você anota. A Trena não deriva complexidade de
  DET/RET/FTR, não aplica as regras completas do IFPUG e não é uma
  contagem certificada. O VAF é o fator legado das 14 características.
- **LOC/PF é premissa**: os fatores de *gearing* variam muito entre
  equipes, estilos e épocas. Trocar a linguagem muda o tamanho em LOC,
  não o tamanho funcional — e nenhum dos dois é “o tamanho de verdade”.
- **COCOMO básico é de 1981**, calibrado em projetos daquela época, sem os
  direcionadores de custo do COCOMO intermediário/II. Serve como régua
  comparável entre cenários, não como oráculo.
- **Faixas são cenários escolhidos** (×0,75 / ×1,40), não intervalos de
  confiança: a realidade pode cair fora delas, para os dois lados.
- **Contagem de linhas é heurística**: comentário no fim de linha de
  código conta como código; marcador dentro de string no início da linha
  pode contar como comentário. É uma trena, não um paquímetro.
- **PF por backfiring** (do código contado) serve para comparar ordens de
  grandeza com o inventário; código gerado, morto ou vendorizado que
  escapar dos filtros infla a medida.

## Estrutura

```
bin/ara449            lançador (sem instalar nada)
src/trena/core.py     PF simplificados, gearing, COCOMO, faixas, exemplo
src/trena/scan.py     contagem local de linhas (somente leitura)
src/trena/report.py   relatório em texto e gráfico SVG determinístico
src/trena/web.py      a interface do canteiro (HTML/CSS/JS, sem CDN)
src/trena/server.py   servidor 127.0.0.1:4490 e API JSON
src/trena/cli.py      demo · scan · serve · grafico · help
exemplo/inventario.json  o inventário do exemplo embutido
tests/test_trena.py   testes com as âncoras conferíveis à mão
tools/make_assets.py  gera print.png e demo.gif (820×460, PIL)
assets/               logo.svg · grafico.svg · print.png · demo.gif
```

## Testes

```bash
make test     # suíte completa (unittest, biblioteca padrão)
make check    # testes + gráfico conferido byte a byte
make demo
make serve
```

---

ARA 449 da família ARA — ferramentas de desenvolvimento locais e privadas,
uma por número, cada uma com a sua cara. A Trena mede a obra; quem promete
o prazo continua sendo você.
