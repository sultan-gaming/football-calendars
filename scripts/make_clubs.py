"""Builds clubs/index.html: search any club, see all its matches across ISL, LaLiga,
Premier League and Champions League, with subscribe buttons per competition.
Fixtures are read live from each competition's team feed, so this page never goes stale.
Rebuild only when clubs change (new season): run from the football-calendars repo."""
import html, json, os, runpy, io, contextlib
import share as _share

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = HERE  # everything lives in football-calendars
COMPS = [  # key, label, repo folder, generator script, site path
    ("isl", "🇮🇳 ISL", ".", "scripts/make_isl.py", "football-calendars/isl"),
    ("laliga", "🇪🇸 LaLiga", ".", "scripts/make_laliga.py", "football-calendars/laliga"),
    ("epl", "🏴󠁧󠁢󠁥󠁮󠁧󠁿 Premier League", ".", "scripts/make_epl.py", "football-calendars/epl"),
    ("seriea", "🇮🇹 Serie A", ".", "scripts/make_seriea.py", "football-calendars/seriea"),
    ("bundesliga", "🇩🇪 Bundesliga", ".", "scripts/make_bundesliga.py", "football-calendars/bundesliga"),
    ("ligue1", "🇫🇷 Ligue 1", ".", "scripts/make_ligue1.py", "football-calendars/ligue1"),
    ("ucl", "⭐ Champions League", ".", "scripts/make_ucl.py", "football-calendars/ucl"),
    ("uel", "🟠 Europa League", ".", "scripts/make_uel.py", "football-calendars/uel"),
    ("uecl", "🟢 Conference League", ".", "scripts/make_uecl.py", "football-calendars/uecl"),
    ("spl", "🇸🇦 Saudi Pro League", ".", "scripts/make_spl.py", "football-calendars/spl"),
    ("mls", "🇺🇸 MLS", ".", "scripts/make_mls.py", "football-calendars/mls"),
    ("aclw", "🌏 ACL Elite West", ".", "scripts/make_aclw.py", "football-calendars/aclw"),
    ("acle", "🌏 ACL Elite East", ".", "scripts/make_acle.py", "football-calendars/acle"),
    ("concacaf", "🌎 Concacaf Champions Cup", ".", "scripts/make_concacaf.py", "football-calendars/concacaf"),
    ("facup", "🏆 FA Cup", ".", "scripts/make_facup.py", "football-calendars/facup"),
    ("copadelrey", "👑 Copa del Rey", ".", "scripts/make_copadelrey.py", "football-calendars/copadelrey"),
    ("coppaitalia", "🇮🇹 Coppa Italia", ".", "scripts/make_coppaitalia.py", "football-calendars/coppaitalia"),
    ("dfbpokal", "🇩🇪 DFB-Pokal", ".", "scripts/make_dfbpokal.py", "football-calendars/dfbpokal"),
    ("coupedefrance", "🇫🇷 Coupe de France", ".", "scripts/make_coupedefrance.py", "football-calendars/coupedefrance"),
    ("kingscup", "👑 King's Cup", ".", "scripts/make_kingscup.py", "football-calendars/kingscup"),
    ("supercup", "🏆 Saudi Super Cup", ".", "scripts/make_supercup.py", "football-calendars/supercup"),
]
clubs = {}
for key, label, folder, script, site in COMPS:
    cwd = os.getcwd(); os.chdir(os.path.join(BASE, folder))
    with contextlib.redirect_stdout(io.StringIO()):
        g = runpy.run_path(script)
    os.chdir(cwd)
    for code, name in g["CLUBS"].items():
        c = clubs.setdefault(name, {"name": name, "colour": g["COLOUR"][code], "comps": []})
        c["comps"].append({"k": key, "label": label, "code": code, "site": site})
DATA = json.dumps(sorted(clubs.values(), key=lambda c: c["name"]), ensure_ascii=False)
NAV = '<nav class="lg"><a href="https://sultan-gaming.github.io/football-calendars/isl/">🇮🇳 ISL</a><a href="https://sultan-gaming.github.io/football-calendars/laliga/">🇪🇸 LaLiga</a><a href="https://sultan-gaming.github.io/football-calendars/epl/">🏴\U000e0067\U000e0062\U000e0065\U000e006e\U000e0067\U000e007f Premier League</a><a href="https://sultan-gaming.github.io/football-calendars/seriea/">🇮🇹 Serie A</a><a href="https://sultan-gaming.github.io/football-calendars/bundesliga/">🇩🇪 Bundesliga</a><a href="https://sultan-gaming.github.io/football-calendars/ligue1/">🇫🇷 Ligue 1</a><a href="https://sultan-gaming.github.io/football-calendars/ucl/">⭐ Champions League</a><a href="https://sultan-gaming.github.io/football-calendars/uel/">🟠 Europa League</a><a href="https://sultan-gaming.github.io/football-calendars/uecl/">🟢 Conference League</a><a href="https://sultan-gaming.github.io/football-calendars/spl/">🇸🇦 Saudi Pro League</a><a href="https://sultan-gaming.github.io/football-calendars/aclw/">🌏 ACL Elite West</a><a href="https://sultan-gaming.github.io/football-calendars/acle/">🌏 ACL Elite East</a><a href="https://sultan-gaming.github.io/football-calendars/concacaf/">🌎 Concacaf CC</a><a href="https://sultan-gaming.github.io/football-calendars/#cups">🏆 Cups</a><span class="cur">🔍 Clubs</span></nav>'
page = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Club calendars: every competition</title>
""" + _share.head("clubs") + """
<style>
:root{--bg:#f4f4f2;--card:#fff;--tx:#1a1a1a;--mu:#666;--bd:#e2e2de;--ac:#0b6e4f;--pre:#f1f1ee}
@media(prefers-color-scheme:dark){:root{--bg:#121212;--card:#1e1e1e;--tx:#eee;--mu:#9a9a9a;--bd:#2c2c2c;--ac:#4cc79a;--pre:#262626}}
*{box-sizing:border-box}body{margin:0;font:15px/1.5 -apple-system,system-ui,sans-serif;background:var(--bg);color:var(--tx)}
main{max-width:600px;margin:auto;padding:20px 14px 40px}h1{font-size:22px;margin:0 0 4px}h2{font-size:17px;margin:22px 0 6px}
.sub{color:var(--mu);font-size:13px;margin:0 0 12px}
.lg{display:flex;gap:6px;margin:0 0 12px;flex-wrap:wrap}.lg a,.lg span{padding:6px 12px;border-radius:999px;font-size:13px;font-weight:600;text-decoration:none;border:1px solid var(--bd);color:var(--tx);background:var(--card)}.lg .cur{background:var(--ac);border-color:var(--ac);color:#fff}
.srch{width:100%;padding:12px 14px;font:inherit;font-size:16px;border:1px solid var(--bd);border-radius:12px;background:var(--card);color:var(--tx)}
.res{margin-top:8px}.club{display:flex;justify-content:space-between;align-items:center;gap:8px;width:100%;text-align:left;padding:10px 12px;margin-bottom:6px;border:1px solid var(--bd);border-radius:10px;background:var(--card);color:var(--tx);font:inherit;cursor:pointer}
.club small{color:var(--mu);font-size:12px}
.box{background:var(--card);border:1px solid var(--bd);border-radius:12px;padding:12px;margin:12px 0}
.row{display:flex;gap:8px;flex-wrap:wrap;margin-top:6px}
.btn{display:inline-block;padding:8px 12px;border-radius:10px;background:var(--ac);color:#fff;text-decoration:none;font-weight:600;font-size:13px}
.btn.alt{background:transparent;color:var(--ac);border:1px solid var(--ac)}
.sr{border-top:1px solid var(--bd);padding:10px 0 2px;margin-top:10px}.sr:first-of-type{border-top:0;margin-top:0;padding-top:0}
.day{font-size:12px;color:var(--mu);font-weight:600;margin:14px 0 6px;text-transform:uppercase;letter-spacing:.04em}
.ev{display:flex;gap:12px;background:var(--card);border:1px solid var(--bd);border-radius:10px;padding:10px 12px;margin-bottom:8px}
.t{font-size:13px;font-weight:600;min-width:44px}.n{font-weight:600}.v{font-size:13px;color:var(--mu)}
.tag{font-size:11px;font-weight:700;padding:2px 8px;border-radius:6px;display:inline-block;margin-bottom:4px;background:var(--pre)}
.hide{display:none}footer{color:var(--mu);font-size:12px;margin-top:28px}
</style></head><body><main>
""" + NAV + """
<h1>🔍 Club calendars</h1>
<p class="sub">Search a club to see all its matches in every competition. Times are shown in your phone's time zone.</p>
<input id="q" class="srch" type="search" placeholder="Search a club, e.g. Liverpool, Juventus, Kerala Blasters" autocomplete="off" autofocus>
""" + _share.bar("clubs") + """
<div id="res" class="res"></div>
<div id="club" class="hide">
  <h2 id="cname"></h2>
  <div class="box" id="subs"></div>
  <h2>Upcoming matches</h2>
  <div id="fx"><p class="sub">Loading…</p></div>
</div>
<footer>Each competition is its own calendar: subscribe to every one you want and they all update automatically.<br>Unofficial fan-made calendars, not affiliated with any league, UEFA or club.</footer>
</main>
<script>
const CLUBS = """ + DATA + """;
const ROOT = "sultan-gaming.github.io";
const norm = t => t.normalize('NFD').replace(/[\\u0300-\\u036f]/g, '').toLowerCase();
const q = document.getElementById('q'), res = document.getElementById('res');
function list() {
  const s = norm(q.value.trim());
  const hits = s ? CLUBS.filter(c => norm(c.name + ' ' + c.comps.map(x => x.code).join(' ')).includes(s)) : [];
  res.innerHTML = hits.slice(0, 12).map(c =>
    `<button class="club" data-n="${c.name}"><span>${c.colour} ${c.name}</span><small>${c.comps.map(x => x.label).join(' · ')}</small></button>`).join('')
    + (s && !hits.length ? '<p class="sub">No club found.</p>' : '');
  res.querySelectorAll('.club').forEach(b => b.onclick = () => show(b.dataset.n));
}
function unfold(t) { return t.replace(/\\r?\\n[ \\t]/g, ''); }
function parse(txt, comp) {
  return unfold(txt).split('BEGIN:VEVENT').slice(1).map(b => {
    const g = k => { const m = b.match(new RegExp('^' + k + '[^:]*:(.*)$', 'm')); return m ? m[1].replace(/\\\\,/g, ',').replace(/\\\;/g, ';').trim() : ''; };
    const ds = g('DTSTART'), allDay = /^\\d{8}$/.test(ds);
    const d = allDay ? new Date(+ds.slice(0,4), +ds.slice(4,6) - 1, +ds.slice(6,8))
                     : new Date(Date.UTC(+ds.slice(0,4), +ds.slice(4,6) - 1, +ds.slice(6,8), +ds.slice(9,11), +ds.slice(11,13)));
    return {d, allDay, title: g('SUMMARY'), loc: g('LOCATION'), comp};
  });
}
async function show(name) {
  const c = CLUBS.find(x => x.name === name); if (!c) return;
  history.replaceState(null, '', '#' + encodeURIComponent(name));
  q.value = ''; res.innerHTML = '';
  document.getElementById('club').classList.remove('hide');
  document.getElementById('cname').textContent = c.colour + ' ' + c.name;
  document.getElementById('subs').innerHTML = c.comps.map(x => {
    const p = `${ROOT}/${x.site}/teams/${x.code}.ics`;
    return `<div class="sr"><b>${x.label}</b><div class="row">
      <a class="btn" href="webcal://${p}">Subscribe (iPhone / Mac)</a>
      <a class="btn alt" href="https://calendar.google.com/calendar/r?cid=${encodeURIComponent('webcal://' + p)}">Google</a>
      <a class="btn alt" href="https://outlook.live.com/calendar/0/addfromweb?url=${encodeURIComponent('https://' + p)}&name=${encodeURIComponent(c.name + ' ' + x.label)}">Outlook</a>
      <a class="btn alt" href="https://${ROOT}/${x.site}/#${x.code}">Page</a></div></div>`;
  }).join('') + (c.comps.length > 1 ? '<p class="sub" style="margin:10px 0 0">Add each competition you want; they all update automatically.</p>' : '');
  const fx = document.getElementById('fx'); fx.innerHTML = '<p class="sub">Loading…</p>';
  const all = (await Promise.all(c.comps.map(x =>
    fetch(`https://${ROOT}/${x.site}/teams/${x.code}.ics?t=${Date.now()}`).then(r => r.text()).then(t => parse(t, x.label)).catch(() => []))))
    .flat();
  const today = new Date(); today.setHours(0,0,0,0);
  const up = all.filter(e => e.d >= today).sort((a, b) => a.d - b.d);
  let html = '', last = '';
  for (const e of up) {
    const day = e.d.toLocaleDateString(undefined, {weekday: 'short', day: '2-digit', month: 'short', year: 'numeric'});
    if (day !== last) { html += `<div class="day">${day}</div>`; last = day; }
    const tm = e.allDay ? 'TBC' : e.d.toLocaleTimeString([], {hour: '2-digit', minute: '2-digit'});
    html += `<div class="ev"><div class="t">${tm}</div><div><span class="tag">${e.comp}</span><div class="n">${e.title.replace(/</g,'&lt;')}</div>${e.loc ? `<div class="v">📍 ${e.loc.replace(/</g,'&lt;')}</div>` : ''}</div></div>`;
  }
  fx.innerHTML = html || '<p class="sub">No upcoming matches.</p>';
}
q.addEventListener('input', list);
const h = decodeURIComponent(location.hash.slice(1)); if (h) show(h);
</script>
""" + _share.script("clubs") + """
</body></html>"""
with open(os.path.join(HERE, "clubs", "index.html"), "w", encoding="utf-8") as f:
    f.write(_share.finish(page, "clubs"))
print(len(clubs), "clubs; wrote clubs/index.html")
