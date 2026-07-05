import json
import sys
from pathlib import Path
from datetime import datetime
from urllib.parse import urlparse

ARQUIVO_DADOS = Path(__file__).parent / "obras.json"
ARQUIVO_SAIDA = Path(__file__).parent / "index.html"

# Cores por categoria (pode expandir livremente)
CORES_CATEGORIA = {
    "Literatura Brasileira": ("cat-literatura", "Literatura Brasileira"),
    "Filosofia":             ("cat-filosofia",  "Filosofia"),
    "Teologia":              ("cat-teologia",   "Teologia"),
    "Religião":              ("cat-religiao",   "Religião"),
}
COR_PADRAO = ("cat-outro", "Outros")


def validar_obra(obra: dict, idx: int) -> list[str]:
    """Retorna lista de avisos para uma obra. Lista vazia = sem problemas."""
    avisos = []
    campos_obrigatorios = ["titulo", "autor",
                           "descricao", "link_ler", "link_comprar"]
    for campo in campos_obrigatorios:
        if not obra.get(campo, "").strip():
            avisos.append(
                f"  [obra #{idx}] Campo obrigatório ausente: '{campo}'")
    for campo_link in ["link_ler", "link_comprar"]:
        url = obra.get(campo_link, "")
        if url:
            parsed = urlparse(url)
            if not parsed.scheme or not parsed.netloc:
                avisos.append(
                    f"  [obra #{idx}] URL inválida em '{campo_link}': {url}")
    return avisos


def formatar_ano(ano: int) -> str:
    """Formata o ano da obra, adicionando 'a.C.' para anos negativos."""
    if ano is None:
        return ""
    if ano < 0:
        return f"{abs(ano)} a.C."
    return str(ano)


def gerar_card(obra: dict) -> str:
    css_cat, label_cat = CORES_CATEGORIA.get(
        obra.get("categoria", ""), COR_PADRAO)
    destaque = 'card-destaque' if obra.get("destaque") else ''
    ano_str = formatar_ano(obra.get("ano"))
    autor_ano = f"{obra['autor']}"
    if ano_str:
        autor_ano += f" · {ano_str}"

    link_ler = obra.get("link_ler", "#")
    link_comprar = obra.get("link_comprar", "#")

    return f"""
        <article class="card {destaque}">
            <div class="card-top">
                <span class="badge {css_cat}">{label_cat}</span>
                {"<span class='destaque-icone' title='Obra em destaque'>★</span>" if obra.get("destaque") else ""}
            </div>
            <h2 class="card-titulo">{obra['titulo']}</h2>
            <p class="card-autor">{autor_ano}</p>
            <p class="card-desc">{obra['descricao']}</p>
            <div class="card-acoes">
                <a href="{link_ler}" target="_blank" rel="noopener noreferrer" class="btn btn-ler">
                    <span>Ler</span>
                    <svg width="14" height="14" viewBox="0 0 16 16" fill="none"><path d="M3 8h10M9 4l4 4-4 4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>
                </a>
                <a href="{link_comprar}" target="_blank" rel="noopener noreferrer" class="btn btn-comprar">
                    <span>Comprar</span>
                    <svg width="14" height="14" viewBox="0 0 16 16" fill="none"><path d="M2 2h1.5l2 8h7l1.5-5H5.5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/><circle cx="7" cy="13" r="1" fill="currentColor"/><circle cx="11" cy="13" r="1" fill="currentColor"/></svg>
                </a>
            </div>
        </article>"""


def gerar_html(dados: dict) -> str:
    site = dados["site"]
    obras = dados["obras"]

    total = len(obras)
    categorias = sorted(set(o.get("categoria", "Outros") for o in obras))
    gerado_em = datetime.now().strftime("%d/%m/%Y às %H:%M")

    cards_html = "\n".join(gerar_card(o) for o in obras)

    botoes_filtro = '<button class="filtro ativo" data-cat="todos">Todos</button>\n'
    for cat in categorias:
        botoes_filtro += f'                <button class="filtro" data-cat="{cat}">{cat}</button>\n'

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>{site['titulo']} · {site['subtitulo']}</title>
  <meta name="description" content="{site['descricao']}"/>
  <link rel="preconnect" href="https://fonts.googleapis.com"/>
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin/>
  <link href="https://fonts.googleapis.com/css2?family=Lora:ital,wght@0,400;0,600;1,400&family=Source+Sans+3:wght@300;400;500&display=swap" rel="stylesheet"/>
  <style>
    /* ── Reset & Base ──────────────────────────────────────────── */
    *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
    :root {{
      --cream:    #F4EFE4;
      --parchment:#EDE6D6;
      --ink:      #1E1B16;
      --ink-soft: #4A4540;
      --ink-muted:#8C8478;
      --terra:    #9B3A2A;
      --terra-lt: #F2E0DA;
      --gold:     #A0832A;
      --gold-lt:  #F5EDD5;
      --sage:     #3A6247;
      --sage-lt:  #DCE9E0;
      --navy:     #1F3458;
      --navy-lt:  #D8E2F0;
      --border:   rgba(30,27,22,.12);
      --shadow:   rgba(30,27,22,.06);
      --serif:    'Lora', Georgia, serif;
      --sans:     'Source Sans 3', system-ui, sans-serif;
      --radius:   12px;
    }}
    html {{ font-size: 16px; scroll-behavior: smooth; }}
    body {{
      font-family: var(--sans);
      background: var(--cream);
      color: var(--ink);
      line-height: 1.6;
      min-height: 100vh;
    }}

    /* ── Grain texture overlay ─────────────────────────────────── */
    body::before {{
      content: '';
      position: fixed; inset: 0; z-index: 0; pointer-events: none;
      background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='200' height='200'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.75' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='200' height='200' filter='url(%23n)' opacity='0.03'/%3E%3C/svg%3E");
      opacity: .4;
    }}

    /* ── Header ────────────────────────────────────────────────── */
    header {{
      position: relative; z-index: 1;
      background: var(--ink);
      padding: 3rem 2rem 2.5rem;
      text-align: center;
    }}
    .header-ornamento {{
      font-size: 11px; letter-spacing: .2em; text-transform: uppercase;
      color: var(--gold); margin-bottom: 1rem; display: block;
    }}
    header h1 {{
      font-family: var(--serif); font-weight: 400;
      font-size: clamp(1.8rem, 5vw, 3rem);
      color: #F4EFE4; line-height: 1.15; margin-bottom: .4rem;
    }}
    header h1 em {{ font-style: italic; color: var(--gold); }}
    .header-sub {{
      font-size: 15px; font-weight: 300;
      color: rgba(244,239,228,.55); max-width: 520px;
      margin: .75rem auto 0; line-height: 1.7;
    }}
    .header-linha {{
      width: 40px; height: 1px;
      background: var(--gold); margin: 1.5rem auto .5rem;
    }}
    .header-stats {{
      display: flex; justify-content: center; gap: 2rem;
      margin-top: 1.5rem; flex-wrap: wrap;
    }}
    .stat {{
      font-size: 12px; color: rgba(244,239,228,.45);
      letter-spacing: .06em; text-transform: uppercase;
    }}
    .stat strong {{ display: block; font-size: 1.4rem; font-family: var(--serif); color: #F4EFE4; font-weight: 400; }}

    /* ── Filtros ───────────────────────────────────────────────── */
    .filtros-wrap {{
      position: relative; z-index: 1;
      background: var(--parchment);
      border-bottom: 1px solid var(--border);
      padding: .85rem 2rem;
      display: flex; gap: .5rem; align-items: center;
      overflow-x: auto; -webkit-overflow-scrolling: touch;
    }}
    .filtros-label {{
      font-size: 11px; letter-spacing: .08em; text-transform: uppercase;
      color: var(--ink-muted); white-space: nowrap; margin-right: .25rem;
    }}
    .filtro {{
      font-family: var(--sans); font-size: 13px;
      border: 1px solid var(--border); background: transparent;
      color: var(--ink-soft); cursor: pointer;
      padding: .35rem .85rem; border-radius: 20px;
      white-space: nowrap; transition: all .2s;
    }}
    .filtro:hover {{ background: var(--ink); color: var(--cream); border-color: var(--ink); }}
    .filtro.ativo {{ background: var(--ink); color: var(--cream); border-color: var(--ink); font-weight: 500; }}

    /* ── Grid principal ────────────────────────────────────────── */
    main {{
      position: relative; z-index: 1;
      max-width: 1200px; margin: 0 auto;
      padding: 2.5rem 1.5rem 4rem;
    }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
      gap: 1.25rem;
    }}

    /* ── Card ──────────────────────────────────────────────────── */
    .card {{
      background: #fff;
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 1.5rem;
      display: flex; flex-direction: column; gap: .75rem;
      transition: transform .25s ease, box-shadow .25s ease;
      animation: fadeUp .5s ease both;
    }}
    @keyframes fadeUp {{
      from {{ opacity: 0; transform: translateY(16px); }}
      to   {{ opacity: 1; transform: translateY(0); }}
    }}
    .card:hover {{
      transform: translateY(-4px);
      box-shadow: 0 12px 36px var(--shadow);
    }}
    .card-destaque {{
      border-color: var(--gold);
      background: linear-gradient(to bottom right, #fff, #FFFCF5);
    }}
    .card-top {{
      display: flex; align-items: center;
      justify-content: space-between; gap: .5rem;
    }}
    .destaque-icone {{
      color: var(--gold); font-size: 14px; flex-shrink: 0;
    }}
    .badge {{
      display: inline-block; font-size: 11px; font-weight: 500;
      letter-spacing: .05em; padding: 2px 9px;
      border-radius: 20px;
    }}
    .cat-literatura {{ background: var(--terra-lt); color: var(--terra); }}
    .cat-filosofia  {{ background: var(--navy-lt);  color: var(--navy);  }}
    .cat-teologia   {{ background: var(--gold-lt);  color: var(--gold);  }}
    .cat-religiao   {{ background: var(--sage-lt);  color: var(--sage);  }}
    .cat-outro      {{ background: var(--parchment); color: var(--ink-soft); }}

    .card-titulo {{
      font-family: var(--serif); font-size: 1.15rem; font-weight: 600;
      color: var(--ink); line-height: 1.3;
    }}
    .card-autor {{
      font-size: 13px; color: var(--ink-muted); font-weight: 400;
    }}
    .card-desc {{
      font-size: 14px; color: var(--ink-soft); line-height: 1.65;
      flex: 1;
    }}
    .card-acoes {{
      display: flex; gap: .6rem; margin-top: .25rem;
    }}
    .btn {{
      display: inline-flex; align-items: center; gap: 6px;
      font-family: var(--sans); font-size: 13px; font-weight: 500;
      padding: .45rem 1rem; border-radius: 8px;
      text-decoration: none; cursor: pointer;
      transition: all .2s; flex: 1; justify-content: center;
    }}
    .btn-ler {{
      background: var(--ink); color: var(--cream);
    }}
    .btn-ler:hover {{ background: #333028; }}
    .btn-comprar {{
      background: transparent; color: var(--ink-soft);
      border: 1px solid var(--border);
    }}
    .btn-comprar:hover {{ background: var(--parchment); border-color: var(--ink-soft); }}

    /* ── Sem resultados ────────────────────────────────────────── */
    .sem-resultados {{
      display: none; grid-column: 1/-1;
      text-align: center; padding: 4rem 1rem;
      color: var(--ink-muted); font-family: var(--serif);
      font-style: italic; font-size: 1.1rem;
    }}

    /* ── Footer ────────────────────────────────────────────────── */
    footer {{
      position: relative; z-index: 1;
      text-align: center; padding: 2rem 1.5rem;
      border-top: 1px solid var(--border);
      font-size: 12px; color: var(--ink-muted);
      background: var(--parchment);
    }}
    footer span {{ display: block; margin-top: .3rem; }}

    /* ── Responsivo ────────────────────────────────────────────── */
    @media (max-width: 480px) {{
      header {{ padding: 2rem 1.25rem; }}
      .filtros-wrap {{ padding: .75rem 1rem; }}
      main {{ padding: 1.5rem 1rem 3rem; }}
    }}
  </style>
</head>
<body>

  <header>
    <span class="header-ornamento">✦ Acervo Curado</span>
    <h1>{site['titulo']}<br/><em>{site['subtitulo']}</em></h1>
    <div class="header-linha"></div>
    <p class="header-sub">{site['descricao']}</p>
    <div class="header-stats">
      <div class="stat"><strong>{total}</strong> Obras</div>
      <div class="stat"><strong>{len(categorias)}</strong> Categorias</div>
    </div>
  </header>

  <nav class="filtros-wrap" aria-label="Filtrar por categoria">
    <span class="filtros-label">Filtrar:</span>
    {botoes_filtro}
  </nav>

  <main>
    <div class="grid" id="grid">
{cards_html}
      <p class="sem-resultados" id="sem-resultados">
        Nenhuma obra encontrada nessa categoria.
      </p>
    </div>
  </main>

  <footer>
    {site['rodape']}
    <span>Gerado em {gerado_em}</span>
  </footer>

  <script>
    // Filtro de categorias (client-side, sem servidor)
    const botoes  = document.querySelectorAll('.filtro');
    const cards   = document.querySelectorAll('.card');
    const semRes  = document.getElementById('sem-resultados');

    botoes.forEach(btn => {{
      btn.addEventListener('click', () => {{
        botoes.forEach(b => b.classList.remove('ativo'));
        btn.classList.add('ativo');
        const cat = btn.dataset.cat;
        let visiveis = 0;

        cards.forEach((card, i) => {{
          const badge = card.querySelector('.badge');
          const show  = cat === 'todos' || badge?.textContent.trim() === cat;
          card.style.display = show ? '' : 'none';
          if (show) {{
            card.style.animationDelay = (visiveis * 0.05) + 's';
            visiveis++;
          }}
        }});

        semRes.style.display = visiveis === 0 ? 'block' : 'none';
      }});
    }});
  </script>

</body>
</html>"""


def main():
    print("=" * 52)
    print("  Gerador de Vitrine Acadêmica")
    print("=" * 52)

    if not ARQUIVO_DADOS.exists():
        print(f"\n❌  Arquivo não encontrado: {ARQUIVO_DADOS}")
        sys.exit(1)

    with open(ARQUIVO_DADOS, encoding="utf-8") as f:
        dados = json.load(f)
    print(f"\n✅  Dados carregados: {len(dados['obras'])} obras encontradas")

    # 2. Validar
    print("\n🔍 Validando obras...")
    avisos = []
    for idx, obra in enumerate(dados["obras"], start=1):
        avisos.extend(validar_obra(obra, idx))

    if avisos:
        print("⚠️ Avisos encontrados:")
        for aviso in avisos:
            print(aviso)
    else:
        print("Todas as obras passaram na validação.")

    # 3. Gerar HTML
    print("\n⚙️  Gerando HTML...")
    html = gerar_html(dados)

    with open(ARQUIVO_SAIDA, "w", encoding="utf-8") as f:
        f.write(html)

    kb = ARQUIVO_SAIDA.stat().st_size / 1024
    print(f"✅ Arquivo gerado: {ARQUIVO_SAIDA.name}  ({kb:.1f} KB)")
    print(f"\n🌐 Abra o arquivo no navegador para visualizar o site.")
    print("=" * 52)


if __name__ == "__main__":
    main()
