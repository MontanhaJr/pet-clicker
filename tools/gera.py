"""Gera index.html (inglês, padrão), pt/index.html e es/index.html.

Para mudar um texto, edite tools/textos.json e rode:  python tools/gera.py
Não edite os index.html à mão: eles são sobrescritos.
"""
import json, pathlib, re
S = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://montanhajr.github.io/pet-clicker/"
TEXTOS = json.loads((S / "tools/textos.json").read_text(encoding="utf-8"))
PASTAS = {"en": "", "pt": "pt/", "es": "es/"}
PLAY = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M22.018 13.298l-3.919 2.218-3.515-3.493 3.543-3.521 3.891 2.202a1.49 1.49 0 0 1 0 2.594zM1.337.924a1.486 1.486 0 0 0-.112.568v21.017c0 .217.045.419.124.6l11.155-11.087L1.337.924zm12.207 10.065l3.258-3.238L3.45.195a1.466 1.466 0 0 0-.946-.179l11.04 10.973zm0 2.067l-11 10.933c.298.036.612-.016.906-.183l13.324-7.54-3.23-3.21z"/></svg>'
APPLE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12.152 6.896c-.948 0-2.415-1.078-3.96-1.04-2.04.027-3.91 1.183-4.961 3.014-2.117 3.675-.546 9.103 1.519 12.09 1.013 1.454 2.208 3.09 3.792 3.039 1.52-.065 2.09-.987 3.935-.987 1.831 0 2.35.987 3.96.948 1.637-.026 2.676-1.48 3.676-2.948 1.156-1.688 1.636-3.325 1.662-3.415-.039-.013-3.182-1.221-3.22-4.857-.026-3.04 2.48-4.494 2.597-4.559-1.429-2.09-3.623-2.324-4.39-2.376-2-.156-3.675 1.09-4.61 1.09zM15.53 3.83c.843-1.012 1.4-2.427 1.245-3.83-1.207.052-2.662.805-3.532 1.818-.78.896-1.454 2.338-1.273 3.714 1.338.104 2.715-.688 3.559-1.701"/></svg>'
HREF = "https://play.google.com/store/apps/details?id=com.montanhajr.petclicker&amp;referrer=utm_source%3Dsite%26utm_medium%3Dlanding"

def botoes(t, local, curto=False):
    a, i = ("Android", "iPhone") if curto else (t["baixar"] + " Android", t["baixar"] + " iPhone")
    aria = lambda x: f' aria-label="{t["baixar"]} {x}"' if curto else ""
    return f'''<a class="botao botao-android" data-baixar="android" data-local="{local}"{aria("Android")} href="{HREF}">{PLAY}{a}</a>
        <button type="button" class="botao botao-iphone" data-baixar="iphone" data-local="{local}"{aria("iPhone")}>{APPLE}{i}</button>'''

svg = (S / "assets/icone.svg").read_text(encoding="utf-8")
corpo = re.search(r"<defs>.*</g></svg>", svg, re.S).group(0)[:-6]
# separa a tampa (parte que afunda) do corpo do clicker
P = 'd="M256,84C316,84'
i = corpo.index('<path ' + P, corpo.index('fill="#C9CCDD"'))
clicker = corpo[:i] + '<g class="tampa">' + corpo[i:] + "</g>"
# o recorte no topo do SVG do ícone não é necessário na página
clicker = f'<svg viewBox="92 38 328 450" aria-hidden="true">{clicker}</svg>'

# Só na raiz: manda para /pt/ ou /es/ conforme o idioma do aparelho. ?lang=en|pt|es força um idioma.
DIRECIONA = '''
    (function () {
      var q = new URLSearchParams(location.search), tem = ['en', 'pt', 'es'], quer = q.get('lang');
      if (tem.indexOf(quer) < 0) { try { quer = localStorage.getItem('idioma'); } catch (e) {} }
      if (tem.indexOf(quer) < 0) quer = (navigator.languages || [navigator.language || 'en'])
        .map(function (l) { return l.slice(0, 2).toLowerCase(); }).filter(function (l) { return tem.indexOf(l) >= 0; })[0];
      if (quer !== 'pt' && quer !== 'es') return;
      try { if (document.referrer) sessionStorage.setItem('origem', document.referrer); } catch (e) {}
      window.direcionando = true; document.documentElement.hidden = true;   // não pisca nem conta visita em dobro
      q.delete('lang');
      var s = q.toString();
      location.replace(quer + '/' + (s ? '?' + s : '') + location.hash);
    })();'''

alternativas = "\n  ".join(f'<link rel="alternate" hreflang="{h}" href="{SITE}{PASTAS[c]}">' for h, c in [("en", "en"), ("pt", "pt"), ("es", "es"), ("x-default", "en")])

for cod, pasta in PASTAS.items():
    t = TEXTOS[cod]
    base = "../" if pasta else ""
    direciona = "" if pasta else DIRECIONA
    links = "".join(
        f'<a href="{base}{PASTAS[c] or "?lang=en"}" data-idioma="{c}" lang="{c}" hreflang="{c}" aria-label="{nome}"{" aria-current=" + chr(34) + "page" + chr(34) if c == cod else ""}>{c.upper()}</a>'
        for c, nome in [("en", "English"), ("pt", "Português"), ("es", "Español")])
    idiomas = f'<nav class="idiomas" aria-label="{t["idioma"]}">{links}</nav>'
    mural = "\n        ".join(f'<li><img src="{base}assets/comandos/{c}.svg" width="240" height="240" alt="" loading="lazy">{n}</li>' for c, n in t["cmd"].items())

    html = f'''<!DOCTYPE html>
<html lang="{t["lang"]}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>{t["title"]}</title>
  <meta name="description" content="{t["description"]}">
  <meta name="theme-color" content="#B9E1F3">
  <link rel="canonical" href="{SITE}{pasta}">
  {alternativas}
  <meta property="og:type" content="website">
  <meta property="og:locale" content="{t["locale"]}">
  <meta property="og:url" content="{SITE}{pasta}">
  <meta property="og:title" content="{t["og_title"]}">
  <meta property="og:description" content="{t["apoio"]}">
  <meta property="og:image" content="{SITE}assets/capa-{cod}.png">
  <meta property="og:image:width" content="1024">
  <meta property="og:image:height" content="500">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" href="{base}assets/icone.svg" type="image/svg+xml">
  <link rel="apple-touch-icon" href="{base}assets/icone-180.png">
  <link rel="preload" href="{base}assets/fontes/bricolage.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="{base}assets/site.css">
  <script>{direciona}
    // Aparelho do visitante: muda a ordem dos botões e entra nos eventos.
    document.documentElement.dataset.os = /android/i.test(navigator.userAgent) ? 'android'
      : /iphone|ipad|ipod/i.test(navigator.userAgent) || (/mac/i.test(navigator.platform) && navigator.maxTouchPoints > 1) ? 'ios' : 'desktop';
  </script>
</head>
<body>

<main>
  <section class="topo">
    <div class="miolo marca"><img src="{base}assets/icone.svg" width="38" height="38" alt="">PetClicker{idiomas}</div>

    <div class="miolo chamada">
      <h1>{t["h1"]}</h1>
      <p class="apoio">{t["apoio"]}</p>
      <div class="baixar">
        {botoes(t, "topo")}
      </div>
      <p class="nota">{t["nota"]}</p>
    </div>

    <div class="palco">
      <div class="turma">
        <button type="button" class="clicker" id="clicker" aria-label="{t["clicker_aria"]}">
          <span class="onda"></span><span class="onda"></span><span class="onda"></span>
          {clicker}
        </button>
        <img class="pet cachorro" src="{base}assets/pets/cachorro-em-pe-abanando.svg" width="200" height="204" alt="">
        <img class="pet calopsita" src="{base}assets/pets/calopsita-sentado.svg" width="200" height="204" alt="">
        <img class="pet gato" src="{base}assets/pets/gato-sentado.svg" width="200" height="212" alt="">
        <img class="pet coelho" src="{base}assets/pets/coelho-sentado.svg" width="200" height="204" alt="">
        <span class="dica" id="dica" data-um="{t["clique"]}" data-varios="{t["cliques"]}" aria-live="polite">{t["dica"]}</span>
      </div>
    </div>
  </section>

  <section class="trilha">
    <div class="miolo">
      <h2>{t["trilha_h2"]}</h2>
      <ol class="passos">
        <li class="passo">
          <div class="figura"><img src="{base}assets/comandos/loading_clicker.svg" width="240" height="240" alt="" loading="lazy"></div>
          <div><h3>{t["p1_h3"]}</h3><p>{t["p1"]}</p></div>
        </li>
        <li class="passo">
          <div class="figura"><img src="{base}assets/comandos/paw_passo3.svg" width="240" height="240" alt="" loading="lazy"></div>
          <div><h3>{t["p2_h3"]}</h3><p>{t["p2"]}</p></div>
        </li>
        <li class="passo">
          <div class="figura"><img src="{base}assets/comandos/loading_clicker_passo2.svg" width="240" height="240" alt="" loading="lazy"></div>
          <div><h3>{t["p3_h3"]}</h3><p>{t["p3"]}</p></div>
        </li>
      </ol>
    </div>
  </section>

  <section class="app">
    <div class="miolo">
      <h2>{t["app_h2"]}</h2>
      <div class="paineis">
        <div class="painel painel-plano">
          <h3>{t["plano_h3"]}</h3>
          <p>{t["plano"]}</p>
          <div class="tela"><img src="{base}assets/telas/{cod}/plano.webp" width="640" height="1422" alt="{t["plano_alt"]}" loading="lazy"></div>
        </div>
        <div class="painel painel-bolso">
          <h3>{t["bolso_h3"]}</h3>
          <p>{t["bolso"]}</p>
          <div class="tela"><img src="{base}assets/telas/{cod}/bolso.webp" width="640" height="1422" alt="{t["bolso_alt"]}" loading="lazy"></div>
        </div>
      </div>

      <div class="comandos">
        <h2>{t["comandos_h2"]}</h2>
        <p>{t["comandos"]}</p>
        <ul class="mural">
        {mural}
        </ul>
      </div>
    </div>
  </section>

  <section class="final">
    <div class="miolo">
      <h2>{t["final_h2"]}</h2>
      <div class="baixar">
        {botoes(t, "final")}
      </div>
      <p class="nota">{t["final_nota"]}</p>
    </div>
    <div class="fila"><div>
      <img src="{base}assets/pets/gato-em-pe-abanando.svg" width="200" height="212" alt="" loading="lazy">
      <img src="{base}assets/pets/cachorro-comemorando.svg" width="200" height="204" alt="" loading="lazy">
      <img class="menor" src="{base}assets/pets/coelho-comemorando.svg" width="200" height="204" alt="" loading="lazy">
    </div></div>
  </section>
</main>

<footer class="rodape">
  <div class="miolo">
    <a href="{base}privacy-policy.html">{t["privacidade"]}</a>
    <a href="{base}terms.html">{t["termos"]}</a>
    <a href="mailto:montanhajr.dev@gmail.com">{t["contato"]}</a>
    <p>{t["rodape"]} © 2026 MontanhaJr Dev</p>
  </div>
</footer>

<div class="barra">
  {botoes(t, "barra", True)}
</div>

<dialog class="aviso" id="aviso-iphone" aria-labelledby="aviso-titulo">
  <div class="aviso-miolo">
    <img src="{base}assets/pets/cachorro-ops.svg" width="200" height="200" alt="">
    <h2 id="aviso-titulo" tabindex="-1" autofocus>{t["aviso_h2"]}</h2>
    <p>{t["aviso"]}</p>
    <div class="acoes">
      <button type="button" class="botao" id="usar-clicker">{t["usar_clicker"]}</button>
      <a class="botao botao-claro" data-baixar="android" data-local="aviso_iphone" href="{HREF}">{t["tenho_android"]}</a>
    </div>
    <button type="button" class="fechar" data-fechar aria-label="{t["fechar"]}"><svg viewBox="0 0 18 18" aria-hidden="true"><path d="M3 3l12 12M15 3L3 15"/></svg></button>
  </div>
</dialog>

<script src="{base}assets/site.js"></script>
</body>
</html>
'''
    destino = S / pasta / "index.html"
    destino.parent.mkdir(exist_ok=True)
    destino.write_text(html, encoding="utf-8", newline="\n")
    print("ok", destino.relative_to(S))
