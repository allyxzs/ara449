"""Interface web da Trena: um canteiro de obras em cima da planta baixa.

Papel azulado claro com grade, trena amarela estendida com as marcas,
capacete no canto da planta, estacas com barbante vermelho marcando o
terreno e a prancheta de orçamento ao lado, onde se anota o inventário.
Sem CDN, sem fonte externa: só fontes do sistema e o JSON da própria API.
"""

PAGINA = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 449 · Trena — medir antes de prometer</title>
<style>
  :root{
    --papel:#dcebf2; --grade:#b9d2df; --tinta:#17384a; --suave:#33566b;
    --trena:#f5c518; --trena-borda:#8a6d00; --laranja:#c8542e;
    --madeira:#8a5a33; --madeira-escura:#6b4222; --folha:#fdf8ec;
    --barbante:#c22f4e; --terra:#e7dcc8;
  }
  *{box-sizing:border-box}
  body{margin:0;background:var(--terra);color:var(--tinta);
    font-family:system-ui,-apple-system,"Segoe UI",sans-serif;
    background-image:radial-gradient(#d8c9a8 1px,transparent 1px);
    background-size:22px 22px}
  .canteiro{max-width:1180px;margin:0 auto;padding:22px 18px 40px}
  /* placa de obra pregada em dois mourões */
  .placa{position:relative;background:#fffdf4;border:3px solid var(--tinta);
    padding:16px 22px 12px;box-shadow:0 4px 0 rgba(23,56,74,.25)}
  .placa::before{content:"";position:absolute;left:0;right:0;top:0;height:12px;
    background:repeating-linear-gradient(45deg,var(--laranja) 0 18px,#fffdf4 18px 36px)}
  .placa h1{font-family:Georgia,"Times New Roman",serif;font-size:34px;
    margin:8px 0 2px;letter-spacing:.01em}
  .placa .slogan{font-family:Georgia,serif;font-style:italic;font-size:18px;
    color:var(--suave);margin:0 0 6px}
  .placa .miudo{font-family:ui-monospace,Menlo,Consolas,monospace;
    font-size:13px;color:var(--suave);margin:0}
  .prego{position:absolute;width:11px;height:11px;border-radius:50%;
    background:radial-gradient(circle at 35% 35%,#e8e8e8,#777);
    border:1px solid #555}
  /* folha da planta */
  .folha{position:relative;margin-top:26px;background:var(--papel);
    border:2px solid #8fb2c4;box-shadow:0 10px 24px rgba(23,56,74,.22);
    padding:30px 26px 26px;
    background-image:linear-gradient(var(--grade) 1px,transparent 1px),
      linear-gradient(90deg,var(--grade) 1px,transparent 1px);
    background-size:20px 20px}
  /* barbante entre estacas marcando o terreno */
  .barbante{position:absolute;inset:12px;border:2px dashed var(--barbante);
    pointer-events:none}
  .estaca{position:absolute;width:10px;height:34px;background:var(--madeira);
    border:1px solid var(--madeira-escura);z-index:3}
  .estaca::before{content:"";position:absolute;left:-2px;right:-2px;top:-9px;
    border-left:7px solid transparent;border-right:7px solid transparent;
    border-bottom:10px solid var(--madeira)}
  .estaca.no{left:8px;top:2px;transform:rotate(-7deg)}
  .estaca.ne{right:8px;top:2px;transform:rotate(6deg)}
  .estaca.so{left:8px;bottom:2px;transform:rotate(5deg)}
  .estaca.se{right:8px;bottom:2px;transform:rotate(-6deg)}
  /* trena amarela estendida */
  .trena{position:relative;height:34px;background:var(--trena);
    border:2px solid var(--trena-borda);border-radius:4px;margin:2px 6px 20px;
    background-image:repeating-linear-gradient(90deg,
      transparent 0 9px,rgba(74,61,0,.75) 9px 10px);
    background-size:100% 12px;background-repeat:no-repeat;
    background-position:bottom left}
  .trena .numeros{position:absolute;inset:3px 8px auto;display:flex;
    justify-content:space-between;font-family:ui-monospace,monospace;
    font-size:12px;color:#4a3d00}
  .trena .caixa{position:absolute;right:-14px;top:-16px;width:64px;height:64px;
    border-radius:14px;background:#2b2b2b;border:3px solid #111;
    box-shadow:inset 0 0 0 5px var(--trena)}
  .trena .caixa::after{content:"5 m";position:absolute;inset:0;display:grid;
    place-items:center;color:var(--trena);font-weight:700;
    font-family:ui-monospace,monospace;font-size:15px}
  .miolo{display:grid;grid-template-columns:1.12fr .88fr;gap:26px;
    align-items:start}
  @media (max-width:900px){.miolo{grid-template-columns:1fr}}
  .planta{position:relative}
  .planta svg{width:100%;height:auto;display:block}
  .capacete{position:absolute;right:2px;top:-38px;width:118px;
    filter:drop-shadow(0 5px 4px rgba(23,56,74,.35))}
  .resumo-planta{display:flex;flex-wrap:wrap;gap:10px 22px;margin-top:12px;
    font-family:ui-monospace,Menlo,Consolas,monospace;font-size:15px}
  .resumo-planta b{font-size:21px}
  .resumo-planta span{color:var(--suave)}
  /* prancheta de orçamento */
  .prancheta{position:relative;background:var(--madeira);
    border:2px solid var(--madeira-escura);border-radius:8px;
    padding:34px 14px 14px;box-shadow:0 8px 18px rgba(23,56,74,.3);
    transform:rotate(.4deg)}
  .prancheta .presilha{position:absolute;top:-14px;left:50%;
    transform:translateX(-50%);width:150px;height:36px;background:#b9bec4;
    border:2px solid #7d838a;border-radius:8px 8px 4px 4px;
    box-shadow:inset 0 -8px 0 #9aa0a7}
  .prancheta .presilha::after{content:"";position:absolute;left:50%;top:7px;
    transform:translateX(-50%);width:44px;height:12px;border-radius:6px;
    background:#7d838a}
  .folha-orcamento{background:var(--folha);padding:16px 18px 18px;
    background-image:linear-gradient(#e9dfc6 1px,transparent 1px);
    background-size:100% 26px}
  .folha-orcamento h2{font-family:Georgia,serif;font-size:21px;margin:0 0 4px}
  .folha-orcamento p{margin:0 0 12px;color:#5c4a2d;font-size:14px}
  table{width:100%;border-collapse:collapse;font-size:14px}
  th{font-family:ui-monospace,monospace;font-weight:600;color:#5c4a2d;
    text-align:center;padding:3px 2px}
  th:first-child{text-align:left}
  td{padding:3px 2px}
  td:first-child{font-family:ui-monospace,monospace}
  input[type=number]{width:58px;padding:5px 4px;text-align:center;
    font-family:ui-monospace,monospace;font-size:15px;background:#fff;
    border:1px solid #b6a67f;border-radius:3px;color:var(--tinta)}
  input:focus-visible,select:focus-visible,button:focus-visible,
  input[type=range]:focus-visible{outline:3px solid var(--laranja);
    outline-offset:1px}
  .campos{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:14px}
  label{font-size:13px;color:#5c4a2d;display:block}
  select{width:100%;margin-top:4px;padding:7px;font-size:15px;background:#fff;
    border:1px solid #b6a67f;border-radius:3px;color:var(--tinta)}
  .tdi{margin-top:14px}
  .tdi output{font-family:ui-monospace,monospace;font-weight:700}
  input[type=range]{width:100%;accent-color:var(--laranja)}
  button.medir{margin-top:16px;width:100%;padding:12px;font-size:17px;
    font-weight:700;font-family:Georgia,serif;letter-spacing:.02em;
    background:var(--trena);color:#3d3200;border:2px solid var(--trena-borda);
    border-radius:4px;cursor:pointer;box-shadow:0 3px 0 var(--trena-borda)}
  button.medir:active{transform:translateY(2px);box-shadow:none}
  .erro{display:none;margin-top:12px;background:#fbe9e4;border:1px solid
    var(--laranja);color:#7c2d12;padding:9px 11px;font-size:14px}
  .resultado{margin-top:18px;position:relative}
  .resultado h3{font-family:Georgia,serif;margin:0 0 8px;font-size:18px}
  .conta{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:14px;
    line-height:1.65;white-space:pre-wrap}
  .carimbo{position:absolute;right:0;top:-6px;transform:rotate(-7deg);
    border:3px double var(--barbante);color:var(--barbante);padding:3px 9px;
    font-family:ui-monospace,monospace;font-weight:700;font-size:12px;
    letter-spacing:.08em;text-transform:uppercase;opacity:.85}
  .faixa-barra{margin:14px 0 4px}
  .faixa-trilho{position:relative;height:20px;background:#efe3c2;
    border:1px solid #b6a67f}
  .faixa-trecho{position:absolute;top:0;bottom:0;background:var(--trena);
    border-left:2px solid var(--laranja);border-right:2px solid var(--laranja)}
  .faixa-central{position:absolute;top:-4px;bottom:-4px;width:4px;
    background:var(--tinta)}
  .faixa-legenda{display:flex;justify-content:space-between;
    font-family:ui-monospace,monospace;font-size:12.5px;color:#5c4a2d}
  details{margin-top:14px;font-size:13.5px;color:#5c4a2d}
  summary{cursor:pointer;font-weight:600}
  details li{margin:5px 0}
  footer{margin-top:22px;font-family:ui-monospace,monospace;font-size:13px;
    color:var(--suave);text-align:center}
  @media (prefers-reduced-motion:reduce){*{transition:none!important}}
</style>
</head>
<body>
<div class="canteiro">
  <header class="placa">
    <span class="prego" style="left:10px;top:20px"></span>
    <span class="prego" style="right:10px;top:20px"></span>
    <h1>ARA 449 · Trena</h1>
    <p class="slogan">Medir antes de prometer.</p>
    <p class="miudo">OBRA: estimativa local de tamanho e esforço · pontos de
    função simplificados + COCOMO básico · responsável: você, nesta máquina ·
    alvará: nenhum dado sai daqui (127.0.0.1:4490)</p>
  </header>

  <main class="folha">
    <div class="barbante" aria-hidden="true"></div>
    <span class="estaca no" aria-hidden="true"></span>
    <span class="estaca ne" aria-hidden="true"></span>
    <span class="estaca so" aria-hidden="true"></span>
    <span class="estaca se" aria-hidden="true"></span>

    <div class="trena" aria-hidden="true">
      <div class="numeros"><span>0</span><span>10</span><span>20</span>
      <span>30</span><span>40</span><span>50</span><span>60</span>
      <span>70</span><span>80</span><span>90</span><span>100</span></div>
      <div class="caixa"></div>
    </div>

    <div class="miolo">
      <section class="planta" aria-label="Planta baixa da obra estimada">
        <svg class="capacete" viewBox="0 0 140 92" aria-hidden="true">
          <path d="M22 70a48 44 0 0 1 96 0z" fill="#f5c518" stroke="#8a6d00"
            stroke-width="3"/>
          <path d="M58 30a48 44 0 0 1 24 0l4 40H54z" fill="#ffd83d"
            stroke="#8a6d00" stroke-width="2"/>
          <rect x="6" y="68" width="128" height="12" rx="6" fill="#e8a812"
            stroke="#8a6d00" stroke-width="3"/>
        </svg>
        <svg viewBox="0 0 560 430" role="img"
          aria-label="Planta baixa: entradas, saídas, consultas e arquivos como cômodos">
          <!-- cotas -->
          <g stroke="#33566b" stroke-width="1" font-family="monospace"
             font-size="13" fill="#33566b">
            <line x1="60" y1="34" x2="500" y2="34"/>
            <line x1="60" y1="26" x2="60" y2="42"/>
            <line x1="500" y1="26" x2="500" y2="42"/>
            <text x="252" y="26" stroke="none">11,00 m de frente</text>
            <line x1="34" y1="60" x2="34" y2="390"/>
            <line x1="26" y1="60" x2="42" y2="60"/>
            <line x1="26" y1="390" x2="42" y2="390"/>
            <text x="8" y="232" stroke="none"
              transform="rotate(-90 16 232)">8,25 m</text>
          </g>
          <!-- paredes externas -->
          <rect x="60" y="60" width="440" height="330" fill="#eaf4f9"
            stroke="#17384a" stroke-width="7"/>
          <!-- divisórias -->
          <g stroke="#17384a" stroke-width="5">
            <line x1="60" y1="225" x2="330" y2="225"/>
            <line x1="330" y1="60" x2="330" y2="390"/>
            <line x1="330" y1="250" x2="500" y2="250"/>
            <line x1="195" y1="225" x2="195" y2="390"/>
          </g>
          <!-- vãos de porta (apaga parede + arco) -->
          <g stroke="#33566b" stroke-width="1.5" fill="none">
            <rect x="238" y="219" width="52" height="12" fill="#eaf4f9"
              stroke="none"/>
            <path d="M240 225 A50 50 0 0 1 290 175"/>
            <line x1="240" y1="225" x2="240" y2="175"/>
            <rect x="324" y="150" width="12" height="52" fill="#eaf4f9"
              stroke="none"/>
            <path d="M330 152 A50 50 0 0 0 380 202"/>
            <line x1="330" y1="152" x2="380" y2="152"/>
            <rect x="150" y="384" width="64" height="12" fill="#eaf4f9"
              stroke="none"/>
          </g>
          <!-- janelas -->
          <g stroke="#17384a" stroke-width="2">
            <line x1="110" y1="55" x2="210" y2="55"/>
            <line x1="110" y1="65" x2="210" y2="65"/>
            <line x1="380" y1="55" x2="460" y2="55"/>
            <line x1="380" y1="65" x2="460" y2="65"/>
            <line x1="495" y1="300" x2="495" y2="360"/>
            <line x1="505" y1="300" x2="505" y2="360"/>
          </g>
          <!-- cômodos = tipos de função -->
          <g font-family="Georgia, serif" fill="#17384a" text-anchor="middle">
            <text x="195" y="128" font-size="21" font-weight="bold">EE</text>
            <text x="195" y="152" font-size="14">entradas externas</text>
            <text x="195" y="174" font-size="13" font-family="monospace"
              id="cota-ee">30 PF</text>
            <text x="415" y="128" font-size="21" font-weight="bold">SE</text>
            <text x="415" y="152" font-size="14">saídas externas</text>
            <text x="415" y="174" font-size="13" font-family="monospace"
              id="cota-se">25 PF</text>
            <text x="127" y="298" font-size="21" font-weight="bold">CE</text>
            <text x="127" y="322" font-size="14">consultas</text>
            <text x="127" y="344" font-size="13" font-family="monospace"
              id="cota-ce">13 PF</text>
            <text x="262" y="298" font-size="21" font-weight="bold">ALI</text>
            <text x="262" y="322" font-size="14">arquivos internos</text>
            <text x="262" y="344" font-size="13" font-family="monospace"
              id="cota-ali">27 PF</text>
            <text x="415" y="308" font-size="21" font-weight="bold">AIE</text>
            <text x="415" y="332" font-size="14">interfaces externas</text>
            <text x="415" y="354" font-size="13" font-family="monospace"
              id="cota-aie">10 PF</text>
          </g>
          <!-- cone de obra -->
          <g aria-hidden="true">
            <path d="M516 392 L532 344 L548 392z" fill="#c8542e"/>
            <rect x="522" y="366" width="20" height="8" fill="#fffdf4"/>
            <rect x="510" y="390" width="44" height="7" fill="#a03f1f"/>
          </g>
          <text x="60" y="420" font-family="monospace" font-size="13"
            fill="#33566b">escala: 1 cômodo = 1 tipo de função · cotas em PF
            não ajustados</text>
        </svg>
        <div class="resumo-planta" aria-live="polite">
          <div><b id="r-pf">105,00</b> <span>PF ajustados</span></div>
          <div><b id="r-ksloc">5,565</b> <span>KSLOC</span></div>
          <div><b id="r-pm">14,55</b> <span>pessoa-mês</span></div>
          <div><b id="r-prazo">6,92</b> <span>meses</span></div>
        </div>
      </section>

      <section class="prancheta" aria-label="Prancheta de orçamento">
        <div class="presilha" aria-hidden="true"></div>
        <div class="folha-orcamento">
          <h2>Prancheta de orçamento</h2>
          <p>Anote o inventário da obra (quantas funções de cada tipo e
          complexidade). Os pesos são os clássicos: EE 3/4/6 · SE 4/5/7 ·
          CE 3/4/6 · ALI 7/10/15 · AIE 5/7/10.</p>
          <table>
            <thead><tr><th>tipo</th><th>simples</th><th>média</th>
            <th>complexa</th></tr></thead>
            <tbody id="inventario"></tbody>
          </table>
          <div class="tdi">
            <label for="tdi">Características gerais — TDI (14 notas de 0 a 5,
            somadas): <output id="tdi-valor">35</output>
            → VAF <output id="vaf-valor">1,00</output></label>
            <input type="range" id="tdi" min="0" max="70" step="1" value="35">
          </div>
          <div class="campos">
            <label>Linguagem (LOC/PF)
              <select id="linguagem">
                <option value="python" selected>Python · 53</option>
                <option value="javascript">JavaScript · 47</option>
                <option value="typescript">TypeScript · 47</option>
                <option value="java">Java · 53</option>
                <option value="go">Go · 60</option>
                <option value="rust">Rust · 60</option>
                <option value="csharp">C# · 54</option>
                <option value="cpp">C++ · 64</option>
                <option value="c">C · 128</option>
                <option value="php">PHP · 67</option>
                <option value="ruby">Ruby · 53</option>
                <option value="sql">SQL · 21</option>
                <option value="shell">Shell · 100</option>
              </select></label>
            <label>Modo COCOMO
              <select id="modo">
                <option value="organico" selected>orgânico</option>
                <option value="semi">semi-destacado</option>
                <option value="embutido">embutido</option>
              </select></label>
          </div>
          <button class="medir" id="medir" type="button">Esticar a trena
          e medir</button>
          <div class="erro" id="erro" role="alert"></div>

          <div class="resultado" aria-live="polite">
            <span class="carimbo">estimativa · não é promessa</span>
            <h3>Conta do orçamento</h3>
            <div class="conta" id="conta">medindo a obra de exemplo…</div>
            <div class="faixa-barra" aria-hidden="true">
              <div class="faixa-trilho">
                <div class="faixa-trecho" id="faixa-trecho"></div>
                <div class="faixa-central" id="faixa-central"></div>
              </div>
              <div class="faixa-legenda"><span id="leg-baixa"></span>
              <span>central</span><span id="leg-alta"></span></div>
            </div>
            <details>
              <summary>Premissas anotadas no verso da prancheta</summary>
              <ul id="premissas"></ul>
            </details>
          </div>
        </div>
      </section>
    </div>
  </main>
  <footer>ARA 449 · Trena · 100% local, sem rede · para medir código que já
  existe: <b>./bin/ara449 scan ~/meu-projeto</b></footer>
</div>
<script>
"use strict";
const TIPOS = ["EE","SE","CE","ALI","AIE"];
const EXEMPLO = {EE:[4,3,1],SE:[2,2,1],CE:[3,1,0],ALI:[1,2,0],AIE:[2,0,0]};
const fmt = (v,c=2) => v.toLocaleString("pt-BR",
  {minimumFractionDigits:c, maximumFractionDigits:c});
const corpo = document.getElementById("inventario");
for (const tipo of TIPOS) {
  const tr = document.createElement("tr");
  tr.innerHTML = "<td>" + tipo + "</td>" + [0,1,2].map(i =>
    '<td><input type="number" min="0" max="1000000" step="1" value="' +
    EXEMPLO[tipo][i] + '" data-tipo="' + tipo + '" data-i="' + i +
    '" aria-label="' + tipo + " " + ["simples","média","complexa"][i] +
    '"></td>').join("");
  corpo.appendChild(tr);
}
const tdi = document.getElementById("tdi");
function mostraTdi(){
  document.getElementById("tdi-valor").textContent = tdi.value;
  document.getElementById("vaf-valor").textContent =
    fmt(0.65 + 0.01 * Number(tdi.value));
}
tdi.addEventListener("input", mostraTdi); mostraTdi();

function inventario(){
  const inv = {};
  for (const tipo of TIPOS) inv[tipo] = [0,0,0];
  document.querySelectorAll("#inventario input").forEach(el => {
    inv[el.dataset.tipo][Number(el.dataset.i)] = Number(el.value);
  });
  return inv;
}
function mostra(r){
  const pf = r.pontos_funcao, c = r.cocomo, f = r.faixas;
  for (const item of pf.detalhe)
    document.getElementById("cota-" + item.tipo.toLowerCase())
      .textContent = item.pontos + " PF";
  document.getElementById("r-pf").textContent = fmt(pf.pf_ajustados);
  document.getElementById("r-ksloc").textContent = fmt(r.ksloc, 3);
  document.getElementById("r-pm").textContent = fmt(c.esforco_pessoa_mes);
  document.getElementById("r-prazo").textContent = fmt(c.prazo_meses);
  const linhas = pf.detalhe.map(i =>
    i.tipo.padEnd(3) + " " + i.contagens.simples + "×" + i.pesos.simples +
    " + " + i.contagens.media + "×" + i.pesos.media + " + " +
    i.contagens.complexa + "×" + i.pesos.complexa + " = " + i.pontos + " PF");
  linhas.push("UFP = " + pf.ufp + " PF · TDI " + pf.tdi +
    " · VAF " + fmt(pf.vaf) + " → " + fmt(pf.pf_ajustados) + " PF");
  linhas.push(r.linguagem + " a " + r.loc_por_pf + " LOC/PF → " +
    fmt(r.loc_estimadas,0) + " LOC = " + fmt(r.ksloc,3) + " KSLOC");
  linhas.push("COCOMO " + c.rotulo_modo + ": " + fmt(c.coeficientes.a,1) +
    " × " + fmt(c.ksloc,3) + "^" + fmt(c.coeficientes.b) + " = " +
    fmt(c.esforco_pessoa_mes) + " pessoa-mês");
  linhas.push("prazo " + fmt(c.prazo_meses) + " meses · equipe média " +
    fmt(c.equipe_media) + " pessoas");
  linhas.push("faixa: " + fmt(f.baixa.esforco_pessoa_mes) + " — " +
    fmt(f.central.esforco_pessoa_mes) + " — " +
    fmt(f.alta.esforco_pessoa_mes) + " pessoa-mês");
  document.getElementById("conta").textContent = linhas.join("\\n");
  const teto = f.alta.esforco_pessoa_mes * 1.15;
  const trecho = document.getElementById("faixa-trecho");
  trecho.style.left = (100 * f.baixa.esforco_pessoa_mes / teto) + "%";
  trecho.style.width =
    (100 * (f.alta.esforco_pessoa_mes - f.baixa.esforco_pessoa_mes) / teto) + "%";
  document.getElementById("faixa-central").style.left =
    (100 * f.central.esforco_pessoa_mes / teto) + "%";
  document.getElementById("leg-baixa").textContent =
    "baixa " + fmt(f.baixa.esforco_pessoa_mes);
  document.getElementById("leg-alta").textContent =
    "alta " + fmt(f.alta.esforco_pessoa_mes) + " pessoa-mês";
  document.getElementById("premissas").innerHTML =
    r.premissas.map(p => "<li></li>").join("");
  [...document.querySelectorAll("#premissas li")].forEach((li,i) =>
    li.textContent = r.premissas[i]);
}
async function medir(){
  const erro = document.getElementById("erro");
  erro.style.display = "none";
  try {
    const resp = await fetch("/api/estimar", {
      method: "POST", headers: {"Content-Type": "application/json"},
      body: JSON.stringify({
        inventario: inventario(), tdi: Number(tdi.value),
        linguagem: document.getElementById("linguagem").value,
        modo: document.getElementById("modo").value})});
    const dados = await resp.json();
    if (!resp.ok) throw new Error(dados.erro || ("HTTP " + resp.status));
    mostra(dados);
  } catch (e) {
    erro.textContent = "A trena emperrou: " + e.message;
    erro.style.display = "block";
  }
}
document.getElementById("medir").addEventListener("click", medir);
medir();
</script>
</body>
</html>
"""
