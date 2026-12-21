"""Common share button and link previews (WhatsApp, iMessage, Telegram, X, Facebook...).

Used by every page generator:
    import share as _share
    _share.head("epl")      -> <meta> tags for the <head> (title, description, preview image)
    _share.bar("epl")       -> the Share / WhatsApp / Copy link buttons
    _share.script("epl")    -> the JavaScript behind those buttons

Run it on its own to (re)draw the preview images:
    python3 scripts/share.py          # writes img/share/<page>.png (1200x630)

WhatsApp reads the og:* tags when a link is pasted, so the preview shows the page
name, a short description and the picture. WhatsApp caches previews per link for a
while, so a changed picture can take a day or so to show up in chats.
"""
import html as _h
import json as _json
import os
import urllib.parse as _up

BASE = "https://sultan-gaming.github.io/football-calendars"
SITE_NAME = "Football Calendars"
IMG_VERSION = "2"   # bump after redrawing images so apps fetch the new picture

FEATURES = "every match, kit colours, standings and head to head, updated automatically"

# slug: (short name, full name, flag/emoji, accent colour, what the time zone is)
PAGES = {
    "home":          ("Football Calendars", "Football Calendars", "⚽", "#0b6e4f", ""),
    "clubs":         ("Clubs", "Club calendars: every competition", "🔍", "#0b6e4f", ""),
    "isl":           ("ISL", "Indian Super League", "🇮🇳", "#0b6e4f", "India time"),
    "epl":           ("Premier League", "Premier League", "🏴\U000e0067\U000e0062\U000e0065\U000e006e\U000e0067\U000e007f", "#3d195b", "UK time"),
    "laliga":        ("LaLiga", "LaLiga", "🇪🇸", "#c8102e", "Spain time"),
    "seriea":        ("Serie A", "Serie A", "🇮🇹", "#0a3c8c", "Italy time"),
    "bundesliga":    ("Bundesliga", "Bundesliga", "🇩🇪", "#d20515", "Germany time"),
    "ligue1":        ("Ligue 1", "Ligue 1", "🇫🇷", "#0b2d6b", "France time"),
    "spl":           ("Saudi Pro League", "Saudi Pro League", "🇸🇦", "#006c35", "Saudi time"),
    "ucl":           ("Champions League", "UEFA Champions League", "⭐", "#0b1f6b", "Central Europe time"),
    "uel":           ("Europa League", "UEFA Europa League", "🟠", "#d35400", "Central Europe time"),
    "uecl":          ("Conference League", "UEFA Conference League", "🟢", "#0a7d3b", "Central Europe time"),
    "aclw":          ("ACL Elite West", "AFC Champions League Elite · West", "🌏", "#0b5a8c", "Saudi time"),
    "acle":          ("ACL Elite East", "AFC Champions League Elite · East", "🌏", "#0b5a8c", "Japan time"),
    "concacaf":      ("Concacaf Champions Cup", "Concacaf Champions Cup", "🌎", "#1d1d6b", "US Eastern time"),
    "facup":         ("FA Cup", "FA Cup", "🏆", "#7a0019", "UK time"),
    "copadelrey":    ("Copa del Rey", "Copa del Rey", "👑", "#a50f15", "Spain time"),
    "coppaitalia":   ("Coppa Italia", "Coppa Italia", "🇮🇹", "#0a3d91", "Italy time"),
    "dfbpokal":      ("DFB-Pokal", "DFB-Pokal", "🇩🇪", "#1a1a1a", "Germany time"),
    "coupedefrance": ("Coupe de France", "Coupe de France", "🇫🇷", "#002395", "France time"),
    "kingscup":      ("King's Cup", "King's Cup", "🇸🇦", "#006c35", "Saudi time"),
    "supercup":      ("Saudi Super Cup", "Saudi Super Cup", "🇸🇦", "#006c35", "Saudi time"),
}
SEASON = "2026-27"


def url(slug):
    return f"{BASE}/" if slug == "home" else f"{BASE}/{slug}/"


def image(slug):
    return f"{BASE}/img/share/{slug}.png?v={IMG_VERSION}"


def title(slug):
    short, full, emoji, _, _ = PAGES[slug]
    if slug == "home":
        return "⚽ Football Calendars: every league and cup on your phone"
    if slug == "clubs":
        return "🔍 Find your club: every competition in one calendar"
    return f"{emoji} {full} {SEASON} calendar for your phone"


def description(slug):
    if slug == "home":
        return ("All leagues and cups in one place: " + ALL_COMPS + ". Tick your club, add it once. Free: " + FEATURES + ".")
    if slug == "clubs":
        return "Search any club and add all its matches, in every competition, to your phone's calendar. Free, " + FEATURES + "."
    short = PAGES[slug][0]
    return f"Tick your club and add every {short} match to your phone's calendar. Free: {FEATURES}."


ALL_COMPS = ("ISL, Premier League, LaLiga, Serie A, Bundesliga, Ligue 1, Saudi Pro League, "
             "Champions League, Europa League, Conference League, AFC Champions League Elite, "
             "Concacaf Champions Cup, FA Cup, Copa del Rey, Coppa Italia, DFB-Pokal, Coupe de France, "
             "King's Cup and Saudi Super Cup")
COMMON_TEXT = ("⚽ Free football calendars for your phone, all leagues and cups in one place: " + ALL_COMPS +
               ". Pick your club, add it once and every match, kit colours, table and head to head appear automatically 👉")


def share_text(slug):
    """Text sent along with the link (WhatsApp button and the phone's share sheet)."""
    return COMMON_TEXT



def head(slug):
    """<meta> tags that make WhatsApp and other apps show a rich preview."""
    e = lambda s: _h.escape(s, quote=True)
    t, d, img = title(slug), description(slug), image(slug)
    return f"""<meta name="description" content="{e(d)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{SITE_NAME}">
<meta property="og:title" content="{e(t)}">
<meta property="og:description" content="{e(d)}">
<meta property="og:url" content="{url(slug)}">
<meta property="og:image" content="{img}">
<meta property="og:image:secure_url" content="{img}">
<meta property="og:image:type" content="image/png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(PAGES[slug][1])} calendar preview">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(t)}">
<meta name="twitter:description" content="{e(d)}">
<meta name="twitter:image" content="{img}">
<meta name="theme-color" content="{PAGES[slug][3]}">"""


CSS = (".shr{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin:12px 0 4px}"
       ".shr button,.shr a{display:inline-flex;align-items:center;gap:6px;padding:9px 14px;border-radius:10px;"
       "margin:0;font:inherit;font-size:14px;font-weight:600;text-decoration:none;cursor:pointer;border:1px solid var(--ac,#0b6e4f);"
       "background:transparent;color:var(--ac,#0b6e4f)}"
       ".shr .wa{background:#25d366;border-color:#25d366;color:#fff}"
       ".shr-ok{font-size:13px;color:var(--mu,#666);margin:4px 0 0;display:none}")


def bar(slug):
    """The common share buttons: every page shares the same all-leagues home link."""
    wa = "https://wa.me/?text=" + _up.quote(COMMON_TEXT + " " + url("home"))
    return (f'<style>{CSS}</style>'
            '<div class="shr" role="group" aria-label="Share this page">'
            '<button type="button" id="share">📤 Share</button>'
            f'<a class="wa" id="share-wa" href="{wa}" target="_blank" rel="noopener">💬 WhatsApp</a>'
            '<button type="button" id="share-copy">🔗 Copy link</button></div>'
            '<p class="shr-ok" id="copied">✅ Link copied</p>')


def script(slug):
    """JavaScript for the share buttons. Every page shares the common home link."""
    data = _json.dumps({"title": title("home"), "text": COMMON_TEXT, "url": url("home")}, ensure_ascii=False)
    return """<script>
(() => {
  const D = %s;
  const link = () => D.url;
  const msg = () => D.text + " " + link();
  const done = () => { const c = document.getElementById("copied"); c.style.display = "block"; setTimeout(() => c.style.display = "none", 2500); };
  const copy = async () => { try { await navigator.clipboard.writeText(link()); } catch (e) { const t = document.createElement("textarea"); t.value = link(); document.body.appendChild(t); t.select(); try { document.execCommand("copy"); } catch (e2) {} t.remove(); } done(); };
  document.getElementById("share").addEventListener("click", async () => {
    if (navigator.share) { try { await navigator.share({title: D.title, text: D.text, url: link()}); } catch (e) {} return; }
    copy();
  });
  document.getElementById("share-copy").addEventListener("click", copy);
  document.getElementById("share-wa").addEventListener("click", ev => { ev.preventDefault(); window.open("https://wa.me/?text=" + encodeURIComponent(msg()), "_blank", "noopener"); });
})();
</script>""" % data


# ---------------------------------------------------------------- preview images
def _draw_images(out_dir):
    from PIL import Image, ImageDraw, ImageFont

    W, H = 1200, 630
    FONT = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
    FONT_M = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
    EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
    efont = ImageFont.truetype(EMOJI, 109)

    def hexrgb(c):
        c = c.lstrip("#")
        return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))

    def emoji_img(ch, size):
        im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((80, 80), ch, font=efont, embedded_color=True, anchor="mm")
        bb = im.getbbox() or (0, 0, 160, 160)
        im = im.crop(bb)
        s = size / max(im.size)
        return im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)

    def fit(draw, text, path, size, maxw):
        while size > 20:
            f = ImageFont.truetype(path, size)
            if draw.textlength(text, font=f) <= maxw:
                return f
            size -= 2
        return ImageFont.truetype(path, size)

    os.makedirs(out_dir, exist_ok=True)
    for slug, (short, full, emoji, colour, tz) in PAGES.items():
        base = hexrgb(colour)
        dark = tuple(int(v * 0.45) for v in base)
        img = Image.new("RGB", (W, H), base)
        px = ImageDraw.Draw(img)
        for y in range(H):  # diagonal-ish vertical gradient
            t = y / H
            px.line([(0, y), (W, y)], fill=tuple(int(base[i] * (1 - t) + dark[i] * t) for i in range(3)))
        d = ImageDraw.Draw(img, "RGBA")
        # pitch lines in the background, right side
        d.ellipse((790, 120, 1180, 510), outline=(255, 255, 255, 40), width=6)
        d.line((985, -10, 985, 640), fill=(255, 255, 255, 40), width=6)
        d.rectangle((0, 0, W - 1, H - 1), outline=(255, 255, 255, 60), width=4)

        # calendar card on the right
        cx, cy, cw, ch = 830, 150, 300, 330
        d.rounded_rectangle((cx + 10, cy + 14, cx + cw + 10, cy + ch + 14), 28, fill=(0, 0, 0, 70))
        d.rounded_rectangle((cx, cy, cx + cw, cy + ch), 28, fill=(255, 255, 255, 255))
        d.rounded_rectangle((cx, cy, cx + cw, cy + 90), 28, fill=base + (255,))
        d.rectangle((cx, cy + 60, cx + cw, cy + 90), fill=base + (255,))
        for rx in (cx + 70, cx + cw - 70):
            d.rounded_rectangle((rx - 9, cy - 22, rx + 9, cy + 26), 9, fill=(235, 235, 235, 255))
        mf = ImageFont.truetype(FONT, 34)
        d.text((cx + cw / 2, cy + 47), "MATCHDAY", font=mf, fill="white", anchor="mm")
        e = emoji_img(emoji, 150)
        img.paste(e, (int(cx + cw / 2 - e.width / 2), int(cy + 100 + (ch - 100) / 2 - e.height / 2 - 6)), e)
        ball = emoji_img("⚽", 70)
        img.paste(ball, (cx + cw - 50, cy + ch - 55), ball)

        # text block
        x = 70
        f_site = ImageFont.truetype(FONT_M, 30)
        d.text((x, 70), "FOOTBALL CALENDARS", font=f_site, fill=(255, 255, 255, 210))
        if slug == "home":
            l1, l2 = "Your club.", "Your phone."
        elif slug == "clubs":
            l1, l2 = "Find your club", "every competition"
        else:
            l1, l2 = short, f"{SEASON} calendar"
        f1 = fit(d, l1, FONT, 96, 700)
        d.text((x, 120), l1, font=f1, fill="white")
        f2 = fit(d, l2, FONT, 64, 700)
        d.text((x, 120 + f1.size + 18), l2, font=f2, fill=(255, 255, 255, 235))

        y = 360
        fl = ImageFont.truetype(FONT_M, 30)
        for ic, line in (("📅", "Every match, straight to your phone"),
                         ("🎨", "Kit colours, tables & head to head"),
                         ("🔄", "Updates automatically · free, no app")):
            ei = emoji_img(ic, 34)
            img.paste(ei, (x, y + 2), ei)
            d.text((x + 50, y), line, font=fl, fill="white")
            y += 50

        # footer pill
        f_url = ImageFont.truetype(FONT_M, 26)
        u = "sultan-gaming.github.io/football-calendars"
        tw = d.textlength(u, font=f_url)
        d.rounded_rectangle((x - 4, 548, x + tw + 36, 594), 23, fill=(0, 0, 0, 90))
        d.text((x + 16, 571), u, font=f_url, fill="white", anchor="lm")
        if slug == "home":
            img = _home_image(img.size, base, dark, emoji_img, FONT, FONT_M)
        img.save(os.path.join(out_dir, f"{slug}.png"))
        print("wrote", slug)


def _home_image(size, base, dark, emoji_img, FONT, FONT_M):
    """Common preview: every league and cup on one picture."""
    from PIL import Image, ImageDraw, ImageFont
    W, H = size
    img = Image.new("RGB", (W, H), base)
    px = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        px.line([(0, y), (W, y)], fill=tuple(int(base[i] * (1 - t) + dark[i] * t) for i in range(3)))
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle((0, 0, W - 1, H - 1), outline=(255, 255, 255, 60), width=4)
    ball = emoji_img("⚽", 64)
    img.paste(ball, (50, 34), ball)
    d.text((132, 38), "Football Calendars", font=ImageFont.truetype(FONT, 54), fill="white")
    d.text((52, 112), "Every league & cup on your phone · free · updates automatically",
           font=ImageFont.truetype(FONT_M, 28), fill=(255, 255, 255, 225))
    comps = [k for k in PAGES if k not in ("home", "clubs")]
    cols, gx, gy, cw, chh, gap = 4, 44, 172, 270, 70, 10
    f = ImageFont.truetype(FONT, 21)
    for i, k in enumerate(comps):
        short, _, emoji, colour, _ = PAGES[k]
        x0 = gx + (i % cols) * (cw + gap)
        y0 = gy + (i // cols) * (chh + gap)
        d.rounded_rectangle((x0, y0, x0 + cw, y0 + chh), 16, fill=(255, 255, 255, 240))
        d.rounded_rectangle((x0, y0, x0 + 10, y0 + chh), 5, fill=colour)
        e = emoji_img(emoji, 34)
        img.paste(e, (x0 + 20, y0 + (chh - e.height) // 2), e)
        name = {"concacaf": "Concacaf CC", "uecl": "Conference Lg"}.get(k, short)
        while d.textlength(name, font=f) > cw - 72 and len(name) > 4:
            name = name[:-2] + "…"
        d.text((x0 + 62, y0 + chh / 2), name, font=f, fill=(26, 26, 26), anchor="lm")
    fu = ImageFont.truetype(FONT_M, 24)
    u = "sultan-gaming.github.io/football-calendars"
    tw = d.textlength(u, font=fu)
    d.rounded_rectangle((W / 2 - tw / 2 - 20, H - 38, W / 2 + tw / 2 + 20, H - 2), 18, fill=(0, 0, 0, 0))
    d.text((W / 2, H - 22), u, font=fu, fill="white", anchor="mm")
    return img


if __name__ == "__main__":
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    _draw_images(os.path.join(root, "img", "share"))
