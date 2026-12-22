/* ============================================================
   MEDIÇÃO: ID do GA4, do app Web "PetClicker Site" no Firebase.
   Vazio = nada é enviado; os eventos só aparecem no console.

   Eventos (um nome por botão, para aparecerem separados no relatório):
     android_download_click   tocou em "Baixar para Android"
     iphone_download_click    tocou em "Baixar para iPhone" (e viu o aviso)
     clicker_demo             testou o clicker da página (1 vez por visita)
   ============================================================ */
const GA4_ID = 'G-1WJPRHS7VN';

const PLAY = 'https://play.google.com/store/apps/details?id=com.montanhajr.petclicker';
const $$ = (s) => [...document.querySelectorAll(s)];
const os = document.documentElement.dataset.os;
const pasta = new URL('.', document.currentScript.src);   // .../assets/, vale também em /pt/ e /es/

/* ---------- Google Analytics ---------- */
window.dataLayer = window.dataLayer || [];
function gtag() { dataLayer.push(arguments); }
if (GA4_ID && !window.direcionando) {
  gtag('consent', 'default', { ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied', analytics_storage: 'granted' });
  gtag('js', new Date());
  const config = { allow_google_signals: false, allow_ad_personalization_signals: false };
  try { // quem foi direcionado para /pt/ ou /es/ mantém o site de origem verdadeiro
    const veioDe = sessionStorage.getItem('origem');
    if (veioDe) { config.page_referrer = veioDe; sessionStorage.removeItem('origem'); }
  } catch { /* armazenamento bloqueado */ }
  gtag('config', GA4_ID, config);
  const s = document.createElement('script');
  s.async = true;
  s.src = 'https://www.googletagmanager.com/gtag/js?id=' + GA4_ID;
  document.head.append(s);
}

function registrar(evento, dados = {}, depois) {
  const params = { ...dados, visitor_os: os, page_language: document.documentElement.lang };
  if (!GA4_ID) console.info('[medição desligada]', evento, params);
  else gtag('event', evento, depois ? { ...params, event_callback: depois, event_timeout: 800 } : params);
}

/* ---------- Link da Play com a origem da visita ----------
   Os utm_* da URL seguem no "referrer" da Play. O app lê isso na
   instalação (ReferrerManager), então dá para ligar instalação e campanha. */
const url = new URLSearchParams(location.search);
const origem = new URLSearchParams({ utm_source: 'site', utm_medium: 'landing' });
if (url.get('utm_source')) origem.delete('utm_medium');
for (const k of ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term']) {
  const v = (url.get(k) || '').trim().slice(0, 100);
  if (v) origem.set(k, v);
}
const linkPlay = PLAY + '&referrer=' + encodeURIComponent(origem.toString());

$$('[data-baixar="android"]').forEach((a) => {
  a.href = linkPlay;
  a.addEventListener('click', (e) => {
    const dados = { button_location: a.dataset.local };
    const novaAba = e.ctrlKey || e.metaKey || e.shiftKey;
    // Se o Analytics ainda não carregou, segura a saída por no máximo 0,8 s para não perder o clique.
    if (GA4_ID && !window.google_tag_manager && !novaAba) {
      e.preventDefault();
      let foi = false;
      const ir = () => { if (!foi) { foi = true; location.href = linkPlay; } };
      registrar('android_download_click', dados, ir);
      setTimeout(ir, 800);
    } else registrar('android_download_click', dados);
  });
});

/* ---------- Troca de idioma: lembra a escolha e mantém os utm_* ---------- */
$$('[data-idioma]').forEach((a) => {
  const destino = new URL(a.href);
  url.forEach((v, k) => { if (k !== 'lang') destino.searchParams.set(k, v); });
  a.href = destino;
  a.addEventListener('click', () => { try { localStorage.setItem('idioma', a.dataset.idioma); } catch { /* segue sem lembrar */ } });
});

/* ---------- iPhone: registra o interesse e avisa ---------- */
const aviso = document.getElementById('aviso-iphone');
$$('[data-baixar="iphone"]').forEach((b) => b.addEventListener('click', () => {
  registrar('iphone_download_click', { button_location: b.dataset.local });
  aviso.showModal();
}));
aviso.addEventListener('click', (e) => {
  if (e.target === aviso || e.target.closest('[data-fechar]')) aviso.close();
});
document.getElementById('usar-clicker').addEventListener('click', () => {
  aviso.close();
  const r = clicker.getBoundingClientRect();
  const suave = !matchMedia('(prefers-reduced-motion: reduce)').matches;
  window.scrollTo({ top: Math.max(0, scrollY + r.top - (innerHeight - r.height) / 2), behavior: suave ? 'smooth' : 'auto' });
  clicker.focus({ preventScroll: true });
});

/* ---------- Clicker de verdade (mesmo som do app) ---------- */
const clicker = document.getElementById('clicker');
const dica = document.getElementById('dica');
const cachorro = document.querySelector('.turma .cachorro');
const ondas = $$('.onda');
let audio, som, cliques = 0, proximaOnda = 0;

const arquivo = fetch(new URL('som/clicker.mp3', pasta)).then((r) => r.arrayBuffer()).catch(() => null);
async function tocar() {
  try {
    audio = audio || new (window.AudioContext || window.webkitAudioContext)();
    if (audio.state !== 'running') audio.resume();
    som = som || await audio.decodeAudioData((await arquivo).slice(0));
    const n = audio.createBufferSource();
    n.buffer = som; n.connect(audio.destination); n.start();
  } catch { /* sem som, o clique visual continua */ }
}
function reiniciar(el, classe) { el.classList.remove(classe); void el.offsetWidth; el.classList.add(classe); }
function clicar() {
  tocar();
  reiniciar(ondas[proximaOnda++ % ondas.length], 'vai');
  reiniciar(cachorro, 'pula');
  cliques++;
  dica.textContent = cliques + ' ' + (cliques === 1 ? dica.dataset.um : dica.dataset.varios);
  if (cliques === 1) registrar('clicker_demo');
}
const soltar = () => clicker.classList.remove('apertado');
clicker.addEventListener('pointerdown', (e) => { if (e.button === 0) clicker.classList.add('apertado'); });
['pointerup', 'pointercancel', 'pointerleave'].forEach((t) => clicker.addEventListener(t, soltar));
clicker.addEventListener('click', clicar);

/* ---------- Barra fixa: aparece quando os botões grandes saem da tela ---------- */
const barra = document.querySelector('.barra');
const naTela = new Set();
const olho = new IntersectionObserver((es) => {
  es.forEach((e) => (e.isIntersecting ? naTela.add(e.target) : naTela.delete(e.target)));
  barra.classList.toggle('visivel', naTela.size === 0);
});
$$('main .baixar').forEach((b) => olho.observe(b));
document.body.classList.add('com-barra');
