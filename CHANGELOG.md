# Changelog

## 1.0.0 — 2026-12-14

- Primeira medição do ARA 449 Trena: estimador local de tamanho e esforço
  ("Medir antes de prometer"), 100% local e sem rede.
- Pontos de função simplificados a partir de inventário (EE/SE/CE/ALI/AIE
  em simples/média/complexa, pesos clássicos), TDI das 14 características
  gerais e VAF legado `0,65 + 0,01 × TDI`.
- Conversão PF → LOC por linguagem (gearing declarado como premissa
  ajustável) e COCOMO básico nos modos orgânico, semi-destacado e
  embutido, com esforço, prazo e equipe média.
- Faixas de cenário baixa/central/alta (tamanho ×0,75/×1,00/×1,40) com o
  COCOMO recalculado em cada ponta e premissas explícitas em todo
  resultado — estimativa, não promessa.
- `scan` de código existente: contagem local de linhas por linguagem
  (somente leitura, sem seguir links, ignorando pastas vendorizadas) e PF
  por backfiring; ou inventário funcional em arquivo JSON.
- Interface web em forma de canteiro de obras (planta baixa em papel
  azulado, trena amarela estendida, capacete, estacas com barbante,
  prancheta de orçamento) em 127.0.0.1:4490, com API JSON 200/400/404/405;
  a API não escaneia o disco.
- Exemplo embutido determinístico (sisteminha de pedidos: UFP 105, TDI 35,
  VAF 1,00, 5.565 LOC, 14,55 pessoa-mês), gráfico SVG gerado pelo código
  e conferido byte a byte nos testes, print e GIF 820×460 gerados com PIL.
