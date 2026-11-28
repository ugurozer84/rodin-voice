"""Saat ekranları (468×468, daire). Koordinatlar piksel; kritik içerik r≤210 içinde."""
import html, math
from core import *

def box(x, y, w, h): return f'left:{x}px;top:{y}px;width:{w}px;height:{h}px'

def tx(top, inner, size=18, cls='', w=None, extra=''):
    ws = f';width:{w}px' if w else ''
    return f'<div class="tx {cls}" style="top:{top}px;font-size:{size}px{ws}{extra}">{inner}</div>'

def title(inner, top=58): return f'<div class="tx title" style="top:{top}px">{inner}</div>'

def btn(s, suffix, label, x, y, w, h, inner, cls='', nav=None, dir='forward', new=None, attrs='', manual=False):
    aid = s.act(suffix, label, new, (x, y, w, h))
    a = f' data-nav="{nav}" data-dir="{dir}"' if nav else ''
    if manual: a += ' data-manual'
    return f'<button type="button" class="btn {cls}" style="{box(x, y, w, h)}" data-action-id="{aid}"{a}{attrs}>{inner}</button>'

def cap(s, suffix, label, inner, nav, dir='back', pos='bottom', cls='', icon='back', attrs=''):
    aid = s.act(suffix, label, None, (55, 388, 358, 80) if pos == 'bottom' else (65, 0, 338, 70))
    return f'<button type="button" class="cap {pos} {cls}" data-action-id="{aid}" data-nav="{nav}" data-dir="{dir}"{attrs}>{ic(icon) if icon else ""}{inner}</button>'

def row(s, suffix, label, y, h, icon, tone, inner, nav=None, x=76, w=316, cls='', end='next', **kw):
    e = f'<span class="end">{ic(end)}</span>' if end else ''
    return btn(s, suffix, label, x, y, w, h, f'<span class="badge {tone}">{ic(icon)}</span><span class="grow">{inner}</span>{e}', 'row ' + cls, nav, **kw)

EDGES = f'<span class="edge l">{ic("back")}</span><span class="edge r">{ic("next")}</span>'
RING_C = 2 * math.pi * 203
RING_ARC = RING_C * 262 / 360

def ring(p, field, color=None):
    c = f' style="stroke:{color}"' if color else ''
    return (f'<svg class="ring" viewBox="0 0 468 468" aria-hidden="true"><g transform="rotate(139 234 234)">'
            f'<circle class="trk" cx="234" cy="234" r="203" stroke-dasharray="{RING_ARC:.1f} {RING_C:.1f}"/>'
            f'<circle class="val" data-ring="{field}" cx="234" cy="234" r="203" stroke-dasharray="{RING_ARC * p:.1f} {RING_C:.1f}"{c}/></g></svg>')

GEST = ' Genel hareketler korunur: yatay kaydırma araç karuseli, yukarı hızlı ayarlar, aşağı yüz.'

# ── Araç tablosu (kaynak: WatchToolsUI.h) ───────────────────────────────
TOOLS = [
 ('clock', 'Masaüstü saat', 'Desk clock', 'Saat, alarm ve gece görünümü', 'Clock, alarm and night view', 'clock', 'c-sun', 'watch.17.clock'),
 ('presentation', 'Sunum kumandası', 'Slide remote', 'Slaytlarını ileri / geri yönet', 'Move your slides back and forth', 'present', 'c-sky', 'watch.03.presentation'),
 ('meeting', 'Toplantı', 'Meeting', 'Sessizce kaydet, bitince not hazırla', 'Record quietly, get notes after', 'mic', 'c-coral', 'watch.10.meeting?state=starting'),
 ('nightclub', 'Disko', 'Disco', 'Müziğe tepki veren yerel ışıklar', 'Local lights that react to music', 'disco', 'c-plum', 'mode:nightclub'),
 ('performance', 'Performans', 'Performance', 'Yalnız cihazda hareket ve ses grafiği', 'On-device motion and sound graph', 'chart', 'c-mint', 'watch.27.performance'),
 ('decision-wheel', 'Karar çarkı', 'Decision wheel', 'Evet mi, hayır mı?', 'Yes or no?', 'wheel', 'c-mint', 'watch.22.decision-wheel?auto=1'),
 ('truth-dare', 'Doğruluk / Cesaret', 'Truth / Dare', 'Bir soru veya eğlenceli bir görev', 'A question or a fun dare', 'truth', 'c-plum', 'watch.23.truth-dare'),
 ('settings', 'Ayarlar', 'Settings', 'Wi-Fi, Bluetooth, ses ve görünüm', 'Wi-Fi, Bluetooth, sound and look', 'sliders', 'c-sun', 'watch.02.settings'),
 ('podcast', 'Gece dinle', 'Night listening', 'Podcast, radyo ve uyku zamanlayıcısı', 'Podcast, radio and sleep timer', 'headphones', 'c-plum', 'watch.24.podcast'),
 ('claude', 'Claude', 'Claude', 'Son yanıtı oku, sesinle cevap ver', 'Read the last reply, answer by voice', 'chat', 'c-sun', 'watch.25.claude-reader'),
 ('accounts', 'Hesaplar', 'Accounts', 'Claude ve ChatGPT kullanım görünümü', 'Claude and ChatGPT usage view', 'bars', 'c-sky', 'watch.26.account-dashboard'),
 ('dice', 'Zar', 'Dice', 'Dokun, salla ve şansını dene', 'Tap, shake and try your luck', 'dice', 'c-sun', 'watch.28.dice?auto=1'),
 ('level', 'Denge ölçer', 'Level', 'Yüzeyin eğimini gör', 'See how level the surface is', 'level', 'c-mint', 'watch.29.level'),
]
def tool_sid(i): return f'watch.16.tool-{TOOLS[i][0]}'

def tool_card(i, s=None):
    key, name, name_en, desc, desc_en, icon, tone, dest = TOOLS[i]
    sid = tool_sid(i)
    if s: s.act('open', 'Aracı aç', None, (95, 100, 278, 230))
    k, al = TA('Aracı aç', 'Open tool')
    dots = ''
    for j in range(13):
        th = math.radians(90 + (6 - j) * 5)
        dots += f'<i{" class=on" if j == i else ""} style="left:{234 + 192 * math.cos(th):.1f}px;top:{234 + 192 * math.sin(th):.1f}px"></i>'
    return (f'<div class="tx title" style="top:56px" data-dyn="tool_title">{T(name, name_en)}</div>'
            f'<button type="button" class="hit" style="{box(95, 100, 278, 230)}" data-action-id="{sid}.open" data-nav="{dest}" data-dir="forward" aria-label="{al}" data-i18n-aria="{k}">'
            f'<span class="tool-ic vis {tone}">{ic(icon)}</span></button>'
            f'<div class="tx" style="top:272px;font-size:18px;width:300px;line-height:24px" data-dyn="tool_description">{T(desc, desc_en)}</div>'
            f'{tx(344, T("Kaydır · dokun ve aç", "Swipe · tap to open"), 16, "hint")}'
            f'<div class="pdots" data-dyn="tool_index">{dots}</div>')

# ── 00 Maylo Kontrol ────────────────────────────────────────────────────
@screen('watch.00.control', 'Maylo Kontrol', [('default', 'Varsayılan')], back='face', group='Menü',
        notes='İki büyük hedef + alt yay "Kapat". Fiziksel tuş ipuçları gerçek metin.' + GEST)
def _(s):
    return (title(T('Maylo', 'Maylo'))
        + row(s, 'araclar.0', 'Araçlar', 108, 80, 'grid', 'sun', T('Araçlar', 'Tools'), 'watch.01.tools-list', x=74, w=320, cls='primary')
        + row(s, 'ayarlar.1', 'Ayarlar', 200, 80, 'sliders', 'sky', T('Ayarlar', 'Settings'), 'watch.02.settings', x=74, w=320)
        + tx(298, f'<span class="dot c-sun"></span>{T("çift tık: Araçlar", "double-click: Tools")}', 16, 'muted')
        + tx(324, f'<span class="dot c-sky"></span>{T("basılı tut: konuş", "hold: talk")}', 16, 'muted')
        + cap(s, 'kapat.2', 'Kapat', T('Kapat', 'Close'), 'face', 'down', icon='close'))

# ── 01 Araçlar – liste ──────────────────────────────────────────────────
@screen('watch.01.tools-list', 'Araçlar – liste', [('default', 'Varsayılan')], back='watch.16.tool-settings', group='Menü',
        notes='Üç satır 72 px; her satırda ikon rozet. Geri: araç karuseli.')
def _(s):
    return (title(T('Araçlar', 'Tools'))
        + row(s, 'sunum-kumandasi.0', 'Sunum Kumandası', 104, 72, 'present', 'sky', T('Sunum kumandası', 'Slide remote'), 'watch.03.presentation')
        + row(s, 'toplanti-kaydi.1', 'Toplantı kaydı', 186, 72, 'mic', 'coral', T('Toplantı kaydı', 'Meeting recording'), 'watch.10.meeting?state=starting')
        + row(s, 'night-club.2', 'Night Club', 268, 72, 'disco', 'plum', T('Night Club', 'Night Club'), 'mode:nightclub')
        + cap(s, 'geri.3', 'Geri', T('Geri', 'Back'), 'watch.16.tool-settings'))

# ── 02 Ayarlar ──────────────────────────────────────────────────────────
@screen('watch.02.settings', 'Ayarlar', [('default', 'Pil %74'), ('charging', 'Şarj oluyor'), ('usb', 'USB güç'), ('battery-unknown', 'Pil ölçülmedi')],
        back='watch.16.tool-settings', group='Ayarlar',
        notes='Pil göstergesi yalnız ayar sayfalarında. 2×2 karo, her biri 148×102.')
def _(s):
    S = lambda st, i: show_inline(st, i, s.default)
    bat = (S('default', f'{ic("battery")} %{dyn("battery_percent", "74")}')
           + S('charging', f'<span class="c-mint">{ic("battery")} %{dyn("battery_percent", "74")} · {T("şarj oluyor", "charging")}</span>')
           + S('usb', f'{ic("battery")} %{dyn("battery_percent", "100")} · USB')
           + S('battery-unknown', T('Pil ölçümü bekleniyor', 'Measuring battery')))
    def tile(suffix, label, x, y, icon, tone, t, nav):
        return btn(s, suffix, label, x, y, 148, 102, f'<span class="{tone}">{ic(icon)}</span>{t}', 'tile', nav)
    return (title(T('Ayarlar', 'Settings'), 52) + tx(88, bat, 16, 'muted')
        + tile('wi-fi.0', 'Wi-Fi', 80, 124, 'wifi', 'c-sky', T('Wi-Fi', 'Wi-Fi'), 'watch.04.wifi')
        + tile('ses.1', 'Ses', 240, 124, 'volume', 'c-sun', T('Ses', 'Sound'), 'watch.09.sound')
        + tile('ekran.2', 'Ekran', 80, 236, 'sun', 'c-plum', T('Ekran', 'Display'), 'watch.31.display-settings')
        + tile('cihaz.3', 'Cihaz', 240, 236, 'watch', 'c-mint', T('Cihaz', 'Device'), 'watch.30.device-settings')
        + cap(s, 'geri.4', 'Geri', T('Geri', 'Back'), 'watch.16.tool-settings'))

# ── 03 Sunum kumandası ──────────────────────────────────────────────────
@screen('watch.03.presentation', 'Sunum kumandası',
        [('connected', 'Bağlı'), ('connecting', 'Bağlanıyor'), ('no-wifi', 'Wi-Fi yok'), ('error', 'Bağlantı hatası')],
        back='watch.01.tools-list', tool=1, group='Araçlar',
        notes='Önceki karosu sarı, Sonraki karosu mavi: fiziksel tuşlarla aynı renk eşlemesi. Fiziksel sarı=önceki, mavi=sonraki değişmedi. Slayt sayacı dinamik.')
def _(s):
    S = lambda st, i: show_inline(st, i, s.default)
    st = (S('connected', f'<span class="c-mint"><span class="dot"></span>{T("Bağlı", "Connected")}</span> · {dyn("presentation_host", "sunum.ornek.com")}')
          + S('connecting', f'<span class="c-sun"><span class="dot"></span>{T("Bağlanıyor…", "Connecting…")}</span>')
          + S('no-wifi', T('Wi-Fi bağlantısı yok', 'No Wi-Fi connection'))
          + S('error', f'<span class="c-coral">{T("Bağlantıyı kontrol et", "Check the connection")}</span>'))
    cnt = S('connected', f'{dyn("slide", "3")} / {dyn("total", "24")}') + S('connecting no-wifi error', '– / –')
    return (title(T('Sunum', 'Slides'), 42) + tx(76, st, 16, 'muted clip1', 290)
        + tx(100, cnt, 40, 'big num')
        + btn(s, 'previous-slide', 'Önceki', 40, 156, 186, 136, f'<span class="c-sun">{ic("back")}</span>{T("Önceki", "Previous")}', 'tile', manual=True, attrs=' style-x')
        + btn(s, 'next-slide', 'Sonraki', 242, 156, 186, 136, f'{ic("next")}{T("Sonraki", "Next")}', 'tile sky', manual=True)
        + btn(s, 'oynat-duraklat.0', 'Oynat / Duraklat', 96, 304, 276, 62, f'{ic("play")}{T("Oynat / Duraklat", "Play / Pause")}', 'plum')
        + cap(s, 'geri.1', 'Geri', T('Geri', 'Back'), 'watch.01.tools-list')).replace(' style-x', '')

# ── 04 Wi-Fi ────────────────────────────────────────────────────────────
@screen('watch.04.wifi', 'Wi-Fi bağlantısı',
        [('connected', 'Bağlı'), ('connecting', 'Kaydedildi, bağlanıyor'), ('disconnected', 'Bağlı değil')],
        back='watch.02.settings', group='Wi-Fi',
        notes='Durum satırı: bağlı (yeşil), bağlanıyor (sarı), bağlı değil (nötr). Kayıtlı ağ sayısı dinamik.')
def _(s):
    S = lambda st, i: show_inline(st, i, s.default)
    st = (S('connected', f'<span class="c-mint"><span class="dot"></span>{dyn("ssid", "Örnek Ev Ağı")}</span>')
          + S('connecting', f'<span class="c-sun"><span class="dot"></span>{T("Kaydedildi, bağlanıyor…", "Saved, connecting…")}</span>')
          + S('disconnected', f'<span class="dot"></span>{T("Bağlı değil", "Not connected")}'))
    ip = S('connected', dyn('ip', '192.168.1.42')) + S('connecting disconnected', f'{T("Kurulum adresi", "Setup address")} {dyn("ip", "192.168.4.1")}')
    return (title(T('Wi-Fi', 'Wi-Fi'), 48) + tx(84, st, 18, 'clip1', 290, ';font-weight:700') + tx(110, ip, 16, 'muted num')
        + row(s, 'aglari-tara.0', 'Ağları tara', 142, 60, 'search', 'sun', T('Ağları tara', 'Scan networks'), 'watch.05.wifi-scan', x=72, w=324, cls='primary')
        + row(s, 'kayitli-aglar-3.1', 'Kayıtlı ağlar (3)', 210, 60, 'wifi', 'sky', f'{T("Kayıtlı ağlar", "Saved networks")} ({dyn("saved_count", "3")})', 'watch.06.wifi-saved', x=72, w=324)
        + row(s, 'elle-ag-ekle.2', 'Elle ağ ekle', 278, 60, 'plus', '', T('Elle ağ ekle', 'Add manually'), 'watch.08.wifi-keyboard-ssid?state=empty', x=72, w=324, cls='ghost')
        + cap(s, 'geri.3', 'Geri', T('Geri', 'Back'), 'watch.02.settings'))

# ── 05 Wi-Fi tarama ─────────────────────────────────────────────────────
@screen('watch.05.wifi-scan', 'Wi-Fi ağ listesi',
        [('found', 'Ağlar bulundu'), ('scanning', 'Taranıyor'), ('none', 'Ağ bulunamadı'), ('long', 'Uzun ağ adı'), ('last-page', 'Son sayfa')],
        back='watch.04.wifi', group='Wi-Fi',
        notes='Ağ adları örnektir; gerçek adlar bayt-bayt korunur ve taşarsa üç nokta ile kırpılır. Sayfalama düğmeleri 64×60.')
def _(s):
    S = lambda st, i: show(st, i, s.default)
    SI = lambda st, i: show_inline(st, i, s.default)
    kit = ['sp548e-1010cd.0', 'superduper2-4.1', 'superduperdeco.2']
    names = ['Örnek Ev Ağı', 'Örnek Ofis', 'Misafir Ağı']
    rows = ''
    for i, k in enumerate(kit):
        nm = names[i]
        inner = dyn(f'network_names[{i}]', nm) if i else (SI('found last-page', dyn('network_names[0]', nm)) + SI('long', dyn('network_names[0]', 'Çok Uzun Adlı Örnek Kablosuz Ağ 5GHz')))
        rows += row(s, k, KIT[s.sid]['controls'][i]['label'] + ' (örnek ağ satırı)', 108 + i * 64, 58, 'wifi', 'sky', inner, 'watch.07.wifi-connect', x=74, w=320, end='lock')
    st = (SI('found long last-page', T('Bağlanmak için ağa dokun', 'Tap a network to connect')) + SI('scanning', f'<span class="c-sun">{T("Taranıyor…", "Scanning…")}</span>')
          + SI('none', T('Ağ bulunamadı', 'No networks found')))
    scan = ('<svg class="ring" viewBox="0 0 468 468" aria-hidden="true"><circle cx="234" cy="200" r="34" fill="none" stroke="#2b2840" stroke-width="3"/><circle cx="234" cy="200" r="66" fill="none" stroke="#2b2840" stroke-width="3"/>'
            '<g class="sweep" style="transform-origin:234px 200px"><path d="M234 200 L234 134 A66 66 0 0 1 291 167 Z" fill="#4f8dff55"/></g><circle cx="234" cy="200" r="7" fill="#4f8dff"/></svg>')
    return (title(T('Ağlar', 'Networks'), 48) + tx(82, st, 16, 'muted')
        + S('found long last-page', rows) + S('scanning', scan)
        + S('none', tx(180, T('Yakında görünen ağ yok. Yenile ile tekrar dene.', 'No visible network nearby. Try Refresh.'), 18, 'muted', 280))
        + btn(s, 'onceki.3', 'Önceki', 78, 304, 64, 60, ic('back'), 'round', attrs=' aria-label="Önceki" data-i18n-aria="%s" data-disabled-in="found long scanning none"' % TA('Önceki', 'Previous')[0])
        + btn(s, 'yenile.4', 'Yenile', 152, 304, 164, 60, f'{ic("refresh")}{T("Yenile", "Refresh")}', 'sky')
        + btn(s, 'sonraki.5', 'Sonraki', 326, 304, 64, 60, ic('next'), 'round', attrs=' aria-label="Sonraki" data-i18n-aria="%s" data-disabled-in="last-page scanning none"' % TA('Sonraki', 'Next')[0])
        + cap(s, 'geri.6', 'Geri', T('Geri', 'Back'), 'watch.04.wifi'))

# ── 06 Kayıtlı ağlar ────────────────────────────────────────────────────
@screen('watch.06.wifi-saved', 'Kayıtlı Wi-Fi ağları', [('two-saved', 'İki kayıt + boş yuva'), ('full', 'Üç kayıt'), ('empty', 'Kayıt yok')],
        back='watch.04.wifi', group='Wi-Fi', notes='Üç profil yuvası. Boş yuva kesik çerçeveli "Yeni ağ ekle".')
def _(s):
    SI = lambda st, i: show_inline(st, i, s.default)
    kit = ['1-s26.0', '2-superduperdeco.1', '3-yeni-ag-ekle.2']
    out = title(T('Kayıtlı ağlar', 'Saved networks'))
    samples = [('Örnek Ev Ağı', 'two-saved full', 'empty'), ('Telefon Hotspot', 'two-saved full', 'empty'), ('Örnek Ofis', 'full', 'two-saved empty')]
    for i, k in enumerate(kit):
        nm, filled, empt = samples[i]
        inner = SI(filled, dyn(f'wifi_profiles[{i}]', nm)) + SI(empt, f'<span class="muted">{T("Yeni ağ ekle", "Add a network")}</span>')
        out += btn(s, k, f'{i + 1}. profil yuvası', 76, 104 + i * 78, 316, 68,
                   f'<span class="badge sky num">{i + 1}</span><span class="grow">{inner}</span><span class="end">{ic("next")}</span>', 'row', 'watch.07.wifi-connect')
    return out + cap(s, 'geri.3', 'Geri', T('Geri', 'Back'), 'watch.04.wifi')

# ── 07 Ağa bağlan ───────────────────────────────────────────────────────
@screen('watch.07.wifi-connect', 'Wi-Fi profili ekle',
        [('empty', 'Şifre boş'), ('filled', 'Şifre kayıtlı'), ('error-password', 'Hata: kısa şifre'), ('error-name', 'Hata: ağ adı'), ('long', 'Uzun ağ adı')],
        back='watch.04.wifi', group='Wi-Fi',
        notes='Form durumları: boş / dolu / hatalı. Hata metni Kaydet düğmesinin altında, mercan renkli. Profil seçici 3×88×56.')
def _(s):
    S = lambda st, i: show(st, i, s.default); SI = lambda st, i: show_inline(st, i, s.default)
    ssid = SI('empty filled error-password', dyn('ssid', 'Örnek Ev Ağı')) + SI('long', dyn('ssid', 'Çok Uzun Adlı Örnek Kablosuz Ağ 5GHz')) + SI('error-name', f'<span class="muted">{T("Ağ adı yok", "No network name")}</span>')
    pw = (SI('empty error-name long', f'<span class="grow">{T("Şifre gir", "Enter password")}<small style="display:block;font-size:16px;font-weight:600" class="muted">{T("açık ağsa boş bırak", "leave empty for open networks")}</small></span>')
          + SI('filled error-password', f'<span class="grow">{T("Şifre kayıtlı · değiştir", "Password saved · change")}</span>'))
    seg = ''
    for i in range(3):
        seg += btn(s, f'{i + 1}.{i + 1}', f'Profil {i + 1}', 96 + i * 94, 208, 88, 56, f'<span class="num">{i + 1}</span>', 'seg',
                   attrs=f' aria-pressed="{"true" if i == 0 else "false"}" data-group="slot" data-value="{i + 1}"')
    return (title(T('Ağa bağlan', 'Join network'), 50) + tx(84, ssid, 18, 'c-sky clip1', 280, ';font-weight:700')
        + btn(s, 'sifre-gir-acik-agsa-bos.0', 'Şifre gir (açık ağsa boş)', 74, 108, 320, 60, f'<span class="badge">{ic("lock")}</span>{pw}<span class="end">{ic("next")}</span>', 'row', 'watch.08.wifi-keyboard-password?state=empty')
        + tx(182, T('Kaydedilecek profil', 'Save to profile'), 16, 'muted') + seg
        + btn(s, 'kaydet-ve-baglan.4', 'Kaydet ve bağlan', 84, 274, 300, 60, T('Kaydet ve bağlan', 'Save and connect'), 'primary', 'watch.04.wifi?state=connecting', 'back')
        + S('error-password', tx(344, dyn('notice', T('Şifre en az 8 karakter', 'Password needs 8+ characters')), 16, 'c-coral'))
        + S('error-name', tx(344, dyn('notice', T('Ağ adı 1–32 bayt olmalı', 'Name must be 1–32 bytes')), 16, 'c-coral'))
        + cap(s, 'geri.5', 'Geri', T('Geri', 'Back'), 'watch.04.wifi'))

# ── 08 Klavye (5 varyant) ───────────────────────────────────────────────
KB_ROWS = {'lower': [10, 9, 7, 10], 'upper': [10, 9, 7, 10], 'symbols': [10, 10, 10, 10], 'turkish': [10, 8, 10, 10]}
KB_VARIANT = {'ssid': ('lower', True), 'password': ('lower', False), 'uppercase': ('upper', True), 'symbols': ('symbols', False), 'turkish': ('turkish', True)}
KB_NEXT = {'lower': 'upper', 'upper': 'symbols', 'symbols': 'turkish', 'turkish': 'lower'}

def kb_keys(variant, s=None):
    """Tuş ızgarası + alt sıra + yaylar. Kimlikler paketteki sırayla birebir."""
    layout, _ = KB_VARIANT[variant]
    sid = f'watch.08.wifi-keyboard-{variant}'
    ctr = KIT[sid]['controls']
    keys, tail = ctr[1:-4], ctr[-4:]
    out, n = '', 0
    for r, count in enumerate(KB_ROWS[layout]):
        pitch = {10: 37.6 if r in (0,) else (39 if r == 3 else 40), 9: 41, 8: 42, 7: 44}[count]
        x0 = 234 - count * pitch / 2
        for c in range(count):
            k = keys[n]; n += 1
            suffix = k['action_id'][len(sid) + 1:]
            ch = k['label']
            if layout == 'symbols' and suffix == 'button.33': ch = ' '
            if s: s.act(suffix, f'Tuş “{k["label"]}”', None, (round(x0 + c * pitch + 1.5), 142 + r * 42, round(pitch - 3), 40))
            out += (f'<button type="button" class="key" style="left:{x0 + c * pitch + 1.5:.1f}px;top:{142 + r * 42}px;width:{pitch - 3:.1f}px;height:40px" '
                    f'data-action-id="{{SID}}.{suffix}" data-ch="{html.escape(ch, quote=True)}" data-manual>{"␣" if ch == " " else html.escape(k["label"])}</button>')
    lay, spc, dele, ok = [t['action_id'][len(sid) + 1:] for t in tail]
    if s:
        s.act(lay, 'Klavye düzeni', None, (84, 316, 84, 60)); s.act(spc, 'Boşluk', None, (174, 316, 120, 60)); s.act(dele, 'Sil', None, (300, 316, 84, 60))
        s.act('vazgec.0', 'Vazgeç', None, (65, 0, 338, 70)); s.act(ok, 'Tamam', None, (55, 388, 358, 80))
    ka, la = TA('Klavye düzeni', 'Keyboard layout'); kd, ld = TA('Sil', 'Delete')
    out += (f'<button type="button" class="btn" style="{box(84, 316, 84, 60)}" data-action-id="{{SID}}.{lay}" data-kb="layout" data-next="{KB_NEXT[layout]}" data-manual aria-label="{la}" data-i18n-aria="{ka}">{html.escape(tail[0]["label"])}</button>'
            f'<button type="button" class="btn" style="{box(174, 316, 120, 60)}" data-action-id="{{SID}}.{spc}" data-kb="space" data-manual>{ic("space")}{T("Boşluk", "Space")}</button>'
            f'<button type="button" class="btn" style="{box(300, 316, 84, 60)}" data-action-id="{{SID}}.{dele}" data-kb="delete" data-manual aria-label="{ld}" data-i18n-aria="{kd}">{ic("backspace")}</button>'
            f'<button type="button" class="cap top" data-action-id="{{SID}}.vazgec.0" data-nav="watch.07.wifi-connect" data-dir="back">{ic("close")}{T("Vazgeç", "Cancel")}</button>'
            f'<button type="button" class="cap bottom primary" data-action-id="{{SID}}.{ok}" data-nav="watch.07.wifi-connect?state=filled" data-dir="back">{ic("check")}{T("Tamam", "Done")}</button>')
    return out

def make_kb(variant):
    layout, is_ssid = KB_VARIANT[variant]
    @screen(f'watch.08.wifi-keyboard-{variant}', f'Wi-Fi klavye – {variant}',
            [('filled', 'Dolu'), ('empty', 'Boş'), ('long', 'Uzun metin'), ('limit', 'Sınırda')],
            back='watch.07.wifi-connect', swipe='none', group='Klavye',
            notes='Üst yay = Vazgeç, alt yay = Tamam. Tuşlar 31×35 yerine en az 34.6×40; basınca 60×60 büyüteç balonu çıkar. '
                  '37–40 tuşlu tam düzen 468 px dairede 56 px hedefe sığmaz; bu bilinçli istisnadır. Düzen tuşu abc→ABC→#?!→TR sırasını korur; '
                  'aynı sayfada tuş ızgarası yerinde değişir ve data-screen-id ilgili varyanta güncellenir. Şifre alanı maskeli gösterilir.')
    def _(s, variant=variant, is_ssid=is_ssid, layout=layout):
        SI = lambda st, i: show_inline(st, i, s.default)
        lab = T('Ağ adı', 'Network name') if is_ssid else T('Wi-Fi şifresi', 'Wi-Fi password')
        if is_ssid:
            val = SI('filled', dyn('value', 'Örnek Ağ')) + SI('long', dyn('value', '…Adlı Örnek Kablosuz Ağ 5GHz')) + SI('limit', dyn('value', '…32 baytlık en uzun ağ adı'))
        else:
            val = SI('filled', dyn('value', '••••••')) + SI('long', dyn('value', '••••••••••••••••••••')) + SI('limit', dyn('value', '…••••••••••••••••••••••'))
        lim = show('limit', tx(76, T('En fazla 32 bayt', 'Up to 32 bytes') if is_ssid else T('En fazla 63 karakter', 'Up to 63 characters'), 16, 'c-coral'), s.default)
        lbl = f'<div data-show="filled empty long"{"" if s.default != "limit" else " hidden"}>{tx(76, lab, 16, "muted")}</div>'
        return (lbl + lim + f'<div class="field" data-field="{"ssid" if is_ssid else "password"}" data-layout="{layout}"><span class="fv">{val}</span><i class="caret"></i></div>'
                + f'<div class="kb">{kb_keys(variant, s).replace("{SID}", s.sid)}</div>')
for v in KB_VARIANT: make_kb(v)

# ── 09 Ses ──────────────────────────────────────────────────────────────
@screen('watch.09.sound', 'Ses seviyesi', [('default', 'Varsayılan'), ('testing', 'Kısa ses çalınıyor'), ('busy', 'Ses meşgul'), ('min', 'En düşük'), ('max', 'En yüksek')],
        back='watch.02.settings', group='Ayarlar',
        notes='Kenar halkası değeri gösterir (yalnız gösterge). Kaydırıcı yatay ve kalın: genel kaydırma hareketiyle karışmaz. −/+ 10’luk adım (kaynakla aynı). Yüzde dinamik.')
def _(s):
    SI = lambda st, i: show_inline(st, i, s.default)
    km, lm = TA('Sesi azalt', 'Volume down'); kp, lp = TA('Sesi artır', 'Volume up'); ks, ls = TA('Ses sürgüsü', 'Volume slider')
    aid = s.act('volume-slider', 'Ses sürgüsü', None, (142, 176, 184, 68))
    note = (SI('default min max', T('Ses sınırlayıcı etkin', 'Volume limiter on')) + SI('testing', f'<span class="c-mint">{T("Kısa ses çalınıyor", "Playing a short tone")}</span>')
            + SI('busy', f'<span class="c-sun">{T("Ses meşgul, tekrar dene", "Audio busy, try again")}</span>'))
    return (ring(.76, 'volume_percent') + title(T('Ses', 'Sound'), 60)
        + tx(92, f'{dyn("volume_percent", "76")}<span style="font-size:.5em">%</span>', 62, 'big num')
        + btn(s, 'button.0', '− (ses azalt)', 62, 176, 68, 68, ic('minus'), 'round', manual=True, attrs=f' aria-label="{lm}" data-i18n-aria="{km}" data-step="-10"')
        + f'<div class="slider" role="slider" tabindex="0" aria-label="{ls}" data-i18n-aria="{ks}" aria-valuemin="0" aria-valuemax="100" aria-valuenow="76" style="{box(142, 176, 184, 68)}" data-action-id="{aid}" data-manual data-drag="x"><span class="bar"><span class="fill" style="width:76%"></span></span><span class="knob" style="left:76%"></span></div>'
        + btn(s, 'button.1', '+ (ses artır)', 338, 176, 68, 68, ic('plus'), 'round primary', manual=True, attrs=f' aria-label="{lp}" data-i18n-aria="{kp}" data-step="10"')
        + btn(s, 'sesi-dene.2', 'Sesi dene', 124, 258, 220, 60, f'{ic("volume")}{T("Sesi dene", "Test sound")}')
        + tx(330, note, 16, 'muted')
        + cap(s, 'geri.3', 'Geri', T('Geri', 'Back'), 'watch.02.settings'))

# ── 10 Toplantı kaydı ───────────────────────────────────────────────────
@screen('watch.10.meeting', 'Toplantı kaydı',
        [('idle', 'Bekliyor'), ('starting', 'Bağlanıyor'), ('recording', 'Kaydediyor'), ('paused', 'Ara verilmiş'), ('finishing', 'Bitiriliyor'),
         ('processing', 'İşleniyor'), ('delegated', 'Notlar iletildi'), ('failed', 'Hata'), ('muted', 'Mikrofon kapalı')],
        back='watch.16.tool-meeting', tool=2, group='Araçlar',
        notes='Kayıt evreleri kaynakla birebir. Kayıtta kırmızı nabız halkası döner; ekran terk edilince durur. "Ara ver / Devam et" ve "Bitir ve e-posta hazırla" '
              'cihazda zaten var, pakette yalnız anlık görüntüde yoktu; yeni action_id ile listelendi. Mikrofon kapalıyken nötr bilgi satırı (hata rengi yok). Aktarım yüzdesi dinamik.')
def _(s):
    S = lambda st, i: show(st, i, s.default); SI = lambda st, i: show_inline(st, i, s.default)
    st = (SI('idle', T('Bitirince otomatik e-posta', 'Emails notes when finished'))
          + SI('starting', f'<span class="c-sun"><span class="dot"></span>{T("Güvenli kayda bağlanıyor…", "Connecting to secure recording…")}</span>')
          + SI('recording', f'<span class="c-coral"><i class="recdot"></i>{T("Kaydediliyor · sessiz", "Recording · silent")}</span>')
          + SI('paused', f'<span class="c-sun">{ic("pause")} {T("Kayıt duraklatıldı", "Recording paused")}</span>')
          + SI('finishing', T('Kayıt tamamlanıyor…', 'Finishing the recording…'))
          + SI('processing', T('Özet ve döküm hazırlanıyor', 'Preparing summary and transcript'))
          + SI('delegated', f'<span class="c-mint">{ic("check")} {T("Notlar OpenClaw’a iletildi", "Notes passed to OpenClaw")}</span>')
          + SI('failed', f'<span class="c-coral">{T("Kayıt / bağlantı hatası", "Recording / connection error")}</span>')
          + SI('muted', f'{ic("mic-off")} {T("Mikrofon kapalı · sarı tuşla aç", "Mic is off · turn on with yellow")}'))
    timer = (SI('idle starting muted failed', dyn('elapsed_seconds', '00:00:00')) + SI('recording', dyn('elapsed_seconds', '00:12:47'))
             + SI('paused finishing processing delegated', dyn('elapsed_seconds', '00:31:05')))
    pause = s.act('ara-ver', 'Ara ver / Devam et', 'Kayıt sırasında duraklat / sürdür. Cihazda mevcut (WatchMeetingUI.h, y 224–275); pakette yalnız anlık görüntüde yoktu.', (80, 196, 308, 62))
    stop = s.act('bitir', 'Bitir ve e-posta hazırla', 'Kaydı bitirir ve not hazırlığını başlatır. Cihazda mevcut (WatchMeetingUI.h, y 291–342).', (80, 268, 308, 62))
    backlbl = SI('idle delegated failed muted processing', T('Geri', 'Back')) + SI('starting recording paused finishing', T('Yüze dön', 'Back to face'))
    return (S('recording', '<span class="pulse" style="left:20px;top:20px;width:428px;height:428px"></span>')
        + title(T('Toplantı', 'Meeting'), 52) + tx(90, timer, 50, 'big num') + tx(156, st, 17, 'muted', 320)
        + S('idle delegated failed muted', btn(s, 'kaydi-baslat.0', 'Kaydı başlat', 80, 208, 308, 72, f'{ic("mic")}{T("Kaydı başlat", "Start recording")}', 'primary', manual=True, attrs=' data-disabled-in="muted"'))
        + S('recording paused', f'<button type="button" class="btn" style="{box(80, 196, 308, 62)}" data-action-id="{pause}" data-manual>'
            + SI('recording', f'{ic("pause")}{T("Ara ver", "Pause")}') + SI('paused', f'{ic("play")}{T("Devam et", "Resume")}') + '</button>'
            + f'<button type="button" class="btn danger" style="{box(80, 268, 308, 62)}" data-action-id="{stop}" data-manual>{ic("stop")}{T("Bitir ve e-posta hazırla", "Finish and prepare email")}</button>')
        + S('starting processing', '<div class="prog indet" style="left:104px;top:232px;width:260px"><i></i></div>')
        + S('finishing', f'<div class="prog" style="left:104px;top:232px;width:260px"><i data-bar="upload_progress" style="width:64%"></i></div>' + tx(254, f'%{dyn("upload_progress", "64")} {T("aktarıldı", "uploaded")}', 18, 'num'))
        + tx(342, T('İnternet üzerinden Mac’te saklanır', 'Stored on your Mac over the internet'), 16, 'muted')
        + cap(s, 'geri.1', 'Geri', backlbl, 'watch.16.tool-meeting'))

# ── 12 Görünüm ──────────────────────────────────────────────────────────
@screen('watch.12.appearance', 'Görünüm ayarları', [('ai_robo', 'AI Robo seçili'), ('maylo', 'Maylo seçili')], back='watch.31.display-settings', group='Ayarlar',
        notes='Yalnız ayar sayfası tasarlandı; yüz çizimi / ifade animasyonu yok ve değiştirilmedi. Kartlarda yüz görseli bilinçli olarak kullanılmadı.')
def _(s):
    def card(suffix, label, x, val, name):
        return btn(s, suffix, label, x, 108, 150, 104, f'{name}<small>' + show_inline(val, f'<span class="c-sky">{ic("check")} {T("Seçili", "Selected")}</span>', s.default)
                   + show_inline('maylo' if val == 'ai_robo' else 'ai_robo', T('Seç', 'Select'), s.default) + '</small>', 'tile',
                   attrs=f' aria-pressed="{"true" if val == s.default else "false"}" data-group="theme" data-value="{val}" data-set-state="{val}"')
    return (title(T('Görünüm', 'Appearance'))
        + card('ai-robo.0', 'AI Robo', 78, 'ai_robo', 'AI Robo') + card('maylo.1', 'Maylo', 240, 'maylo', 'Maylo')
        + btn(s, 'animasyonu-dene.2', 'Animasyonu dene', 78, 226, 312, 72, f'{ic("play")}{T("Animasyonu dene", "Preview animation")}', nav='mode:showcase')
        + tx(314, T('Yüz ifadeleri bu sayfada değişmez', 'Face expressions are not changed here'), 16, 'muted', 290)
        + cap(s, 'geri.3', 'Geri', T('Geri', 'Back'), 'watch.31.display-settings'))

# ── 14 Titreşim ─────────────────────────────────────────────────────────
@screen('watch.14.haptics', 'Titreşim', [('on', 'Açık'), ('off', 'Kapalı')], back='watch.30.device-settings', group='Ayarlar',
        notes='Aç/kapa satırı gerçek anahtar bileşeni (140 ms). Mevcut titreşim geri bildirimi korunur.')
def _(s):
    SI = lambda st, i: show_inline(st, i, s.default)
    return (title(T('Titreşim', 'Haptics'))
        + btn(s, 'titresim-acik.0', 'Titreşim: Açık / Kapalı', 76, 112, 316, 76,
              f'<span class="badge mint">{ic("vibrate")}</span><span class="grow">{T("Titreşim", "Haptics")}<small style="display:block;font-size:16px;font-weight:600" class="muted">'
              + SI('on', T('Açık', 'On')) + SI('off', T('Kapalı', 'Off')) + '</small></span><span class="sw"></span>', 'row tog', manual=True, attrs=' aria-pressed="true" data-toggle-state="on off"')
        + btn(s, 'titresimi-dene.1', 'Titreşimi dene', 76, 200, 316, 72, f'{ic("vibrate")}{T("Titreşimi dene", "Test haptics")}')
        + tx(292, T('Mesajlar, duyurular ve toplantı sonucu', 'Messages, announcements and meeting results'), 16, 'muted', 270, ';line-height:22px')
        + cap(s, 'geri.2', 'Geri', T('Geri', 'Back'), 'watch.30.device-settings'))

# ── 15 Bluetooth ────────────────────────────────────────────────────────
@screen('watch.15.bluetooth', 'Bluetooth bağlantısı',
        [('ready', 'Açık · bağlı değil'), ('pairing', 'Eşleştiriliyor'), ('secure', 'Bağlı · güvenli'), ('off', 'Kapalı'), ('error', 'Hata')],
        back='watch.30.device-settings', group='Ayarlar',
        notes='Bağlantı durumları: bağlı / bağlanıyor (eşleştirme) / bağlı değil / kapalı. Eşleştirme kodu örnektir ve dinamiktir. İki düğme artık üst üste binmiyor.')
def _(s):
    S = lambda st, i: show(st, i, s.default); SI = lambda st, i: show_inline(st, i, s.default)
    st = (SI('ready', T('Eşleşmiş cihaz yeniden bağlanabilir', 'A paired device can reconnect'))
          + SI('pairing', f'<span class="c-sun"><span class="dot"></span>{T("Maylo Watch cihazını seç", "Pick Maylo Watch on your device")}</span>')
          + SI('secure', f'<span class="c-mint"><span class="dot"></span>{T("Eşleşti · güvenli bağlantı", "Paired · secure link")}</span>')
          + SI('off', T('Bluetooth kapalı', 'Bluetooth is off'))
          + SI('error', f'<span class="c-coral">{T("Bluetooth belleği hazır değil", "Bluetooth memory not ready")}</span>'))
    main = (S('ready secure off error', tx(146, dyn('device_name', 'maylo-watch.local'), 22, '', None, ';font-weight:700'))
            + S('pairing', tx(128, dyn('pairing_pin', '123 456'), 54, 'big num') + '<span class="pulse" style="left:20px;top:20px;width:428px;height:428px;border-color:#4f8dff"></span>'))
    return (title(T('Bluetooth', 'Bluetooth'), 52) + tx(90, st, 17, 'muted', 300) + main
        + btn(s, 'yeni-cihaz-eslestir.0', 'Yeni cihaz eşleştir / Eşleştirmeyi kapat', 78, 218, 312, 68,
              SI('ready secure off error', f'{ic("bluetooth")}{T("Yeni cihaz eşleştir", "Pair new device")}') + SI('pairing', T('Eşleştirmeyi kapat', 'Stop pairing')), 'sky', manual=True)
        + S('ready pairing secure', btn(s, 'bluetoothu-kapat.1', 'Bluetooth’u kapat', 96, 298, 276, 62, T('Bluetooth’u kapat', 'Turn Bluetooth off'), manual=True))
        + cap(s, 'geri.2', 'Geri', T('Geri', 'Back'), 'watch.30.device-settings'))

# ── 16 Araç kartları (13) ───────────────────────────────────────────────
def make_tool(i):
    @screen(tool_sid(i), f'Araç kartı – {TOOLS[i][0]}', [('default', 'Varsayılan')], back='face', tool=i, swipe='carousel', group='Araç kartları',
            notes='Karusel: parmakla birlikte kayar, bırakınca 120–220 ms yerine oturur. 13 kart aynı düzeni paylaşır; sayfa noktaları alt yayı izler. Başlık, açıklama ve sıra dinamik.')
    def _(s, i=i):
        return tool_card(i, s) + EDGES
for i in range(13): make_tool(i)

# ── 17 Masaüstü saat ────────────────────────────────────────────────────
@screen('watch.17.clock', 'Masaüstü saat', [('alarm-on', 'Alarm açık'), ('alarm-off', 'Alarm kapalı'), ('unknown', 'Saat bilinmiyor'), ('night', 'Gece (kısık)')],
        back='watch.16.tool-clock', tool=0, cls='black', group='Araçlar',
        notes='Siyah zemin, büyük tabular rakamlar. Saat ve tarih dinamik; görsele gömülmedi. Geri: yatay kaydırma (karusel) – ekrana yeni düğme eklenmedi.')
def _(s):
    SI = lambda st, i: show_inline(st, i, s.default)
    t = SI('alarm-on alarm-off night', dyn('local_time', '09:41')) + SI('unknown', '--:--')
    d = SI('alarm-on alarm-off night', dyn('date', '28.11 · Cumartesi')) + SI('unknown', T('Saat için Wi-Fi bağlantısı gerekli', 'Wi-Fi is needed to set the time'))
    return (tx(70, 'MAYLO', 16, 'muted', None, ';letter-spacing:4px;font-weight:700')
        + f'<div data-dim-in="night">{tx(104, t, 108, "big num")}</div>' + tx(236, d, 20, 'muted', 300)
        + btn(s, 'alarm-18-03.0', 'Alarm (saat) / Alarmı ayarla', 94, 296, 280, 68,
              SI('alarm-on night', f'{ic("bell")}{T("Alarm", "Alarm")} {dyn("alarm_time", "07:30")}') + SI('alarm-off unknown', f'{ic("bell")}{T("Alarmı ayarla", "Set alarm")}'),
              'sky', 'watch.18.alarm-settings', attrs=' data-class-in="alarm-off unknown:ghost"')
        + EDGES)

# ── 18 Alarm ayarları ───────────────────────────────────────────────────
@screen('watch.18.alarm-settings', 'Alarm ayarları', [('on', 'Açık · her gün'), ('weekdays', 'Açık · hafta içi'), ('off', 'Kapalı')], back='watch.17.clock', tool=0, group='Araçlar',
        notes='Saat ve dakika ayrı sütun: + üstte, − altta (96×60). Eskiden 70×43 idi. Saat değeri dinamik.')
def _(s):
    SI = lambda st, i: show_inline(st, i, s.default)
    def step(suffix, label, x, y, icon, field, d):
        k, l = TA(label)
        return btn(s, suffix, label, x, y, 96, 60, ic(icon), '', manual=True, attrs=f' aria-label="{l}" data-i18n-aria="{k}" data-field="{field}" data-step="{d}"')
    return (title(T('Alarm', 'Alarm'), 40)
        + step('button.1', 'Saat +', 110, 78, 'plus', 'hour', 1) + step('button.3', 'Dakika +', 262, 78, 'plus', 'minute', 1)
        + f'<div class="tx big num" style="top:144px;font-size:58px" data-dim-in="off"><span data-dyn="alarm_hour" style="display:inline-block;width:96px">07</span><span style="display:inline-block;width:56px">:</span><span data-dyn="alarm_minute" style="display:inline-block;width:96px">30</span></div>'
        + step('button.0', 'Saat −', 110, 208, 'minus', 'hour', -1) + step('button.2', 'Dakika −', 262, 208, 'minus', 'minute', -1)
        + btn(s, 'alarm-acik.4', 'Alarm: Açık / Kapalı', 72, 284, 164, 62, f'<span class="sw"></span>' + SI('on weekdays', T('Açık', 'On')) + SI('off', T('Kapalı', 'Off')), 'tog', manual=True, attrs=' aria-pressed="true"')
        + btn(s, 'her-gun.5', 'Her gün / Hafta içi', 244, 284, 152, 62, f'{ic("calendar")}' + SI('on off', T('Her gün', 'Daily')) + SI('weekdays', T('Hafta içi', 'Weekdays')), '', manual=True)
        + cap(s, 'geri.6', 'Geri', T('Geri', 'Back'), 'watch.17.clock'))

# ── 19 Renkli mesaj yönergeleri ─────────────────────────────────────────
@screen('watch.19.message-help', 'Renkli mesaj yönergeleri', [('default', 'Varsayılan')], back='watch.16.tool-performance', tool=4, group='Araçlar',
        notes='Bilgi ekranı; kontrol yok. Örnek kelimeler gerçek metindir (resim değil). Adres dinamik alan.')
def _(s):
    words = f'<span class="words"><b class="c-sun">{T("Bugün", "What")}</b><b class="c-mint">{T("çok", "a")}</b><b class="c-plum">{T("güzel!", "day!")}</b></span>'
    return (title(T('Renkli mesaj', 'Colour message'))
        + tx(106, words, 34, 'big', None, ';letter-spacing:0')
        + tx(164, T('Telefondan bir mesaj gönder. Her kelime kocaman ve rengarenk görünsün.', 'Send a message from your phone. Every word shows up huge and colourful.'), 19, '', 310, ';line-height:26px')
        + tx(266, f'<span style="display:inline-block;padding:10px 20px;border-radius:999px;background:#ffc24d22;font-weight:700" class="c-sun">{dyn("device_name", "maylo-watch.local")}</span>', 20)
        + tx(328, T('Bluetooth panelinden de gönderebilirsin', 'You can also send from the Bluetooth panel'), 16, 'muted', 300)
        + EDGES)

# ── 20 Alarm çalıyor ────────────────────────────────────────────────────
@screen('watch.20.alarm-ringing', 'Alarm uyarı ekranı', [('ringing', 'Çalıyor'), ('silent-test', 'Sessiz deneme')], back='watch.17.clock', tool=0, swipe='none', cls='alarmbg', group='Araçlar',
        notes='Nabız halkaları 1,6 sn döngü; ekran terk edilince durur. Kapat daha büyük ve birincil; Ertele süresi dinamik. Alarm çalarken kaydırma kapalı (kaynakla aynı).')
def _(s):
    SI = lambda st, i: show_inline(st, i, s.default)
    return ('<span class="pulse" style="left:34px;top:34px;width:400px;height:400px;border-color:#ffc24d"></span><span class="pulse" style="left:34px;top:34px;width:400px;height:400px;border-color:#ffc24d;animation-delay:.8s"></span>'
        + tx(70, SI('ringing', T('Günaydın!', 'Good morning!')) + SI('silent-test', T('Sessiz alarm denemesi', 'Silent alarm test')), 26, '', 260, ';font-weight:800')
        + tx(114, dyn('alarm_time', '07:30'), 96, 'big num')
        + tx(228, f'{T("Ertele", "Snooze")}: {dyn("snooze_minutes", "5")} {T("dk", "min")}', 17, '', None, ';color:#e7d6f5')
        + btn(s, 'ertele.0', 'Ertele', 62, 268, 154, 80, T('Ertele', 'Snooze'), '', 'watch.17.clock', 'back', attrs=' style-bg')
        + btn(s, 'kapat.1', 'Kapat', 228, 268, 178, 80, f'{ic("check")}{T("Kapat", "Dismiss")}', 'primary', 'watch.17.clock', 'back')).replace(' style-bg', '')

# ── 21 Hızlı ayarlar ────────────────────────────────────────────────────
@screen('watch.21.quick-settings', 'Hızlı ayarlar', [('mic-off', 'Mikrofon kapalı'), ('mic-on', 'Mikrofon açık'), ('charging', 'Şarj oluyor'), ('battery-unknown', 'Pil ölçülmedi')],
        back='face', group='Ayarlar',
        notes='Mikrofon kapalı durumu nötr gridir; hata/bozuk bağlantı gibi görünmez ve sürekli "MIC OFF" yazısı yoktur. Parlaklık karosu 4 kademe arasında döner (kaynakla aynı), değer dinamik. Pil yalnız ayar sayfalarında.')
def _(s):
    SI = lambda st, i: show_inline(st, i, s.default)
    bat = (SI('mic-off mic-on', f'{ic("battery")} %{dyn("battery_percent", "74")}') + SI('charging', f'<span class="c-mint">{ic("battery")} %{dyn("battery_percent", "74")} · {T("şarj oluyor", "charging")}</span>')
           + SI('battery-unknown', T('Pil ölçümü bekleniyor', 'Measuring battery')))
    mic = (SI('mic-off charging battery-unknown', f'<span class="muted">{ic("mic-off")}</span>{T("Mik. aç", "Mic on")}<small>{T("şu an kapalı", "currently off")}</small>')
           + SI('mic-on', f'<span class="c-sky">{ic("mic")}</span>{T("Mik. kapat", "Mic off")}<small>{T("şu an açık", "currently on")}</small>'))
    return (title(T('Hızlı ayarlar', 'Quick settings'), 52) + tx(88, bat, 16, 'muted')
        + btn(s, 'mik-ac.0', 'Mik. aç / Mik. kapat', 78, 122, 150, 98, mic, 'tile', manual=True)
        + btn(s, 'parlaklik.1', 'Parlaklık (kademe değiştir)', 240, 122, 150, 98, f'<span class="c-sun">{ic("sun")}</span>{T("Parlaklık", "Brightness")}<small class="num">%{dyn("brightness_percent", "70")}</small>', 'tile', manual=True)
        + btn(s, 'ses.2', 'Ses', 78, 230, 150, 98, f'<span class="c-sun">{ic("volume")}</span>{T("Ses", "Sound")}<small class="num">%{dyn("volume_percent", "76")}</small>', 'tile', 'watch.09.sound')
        + btn(s, 'bluetooth.3', 'Bluetooth', 240, 230, 150, 98, f'<span class="c-sky">{ic("bluetooth")}</span>{T("Bluetooth", "Bluetooth")}', 'tile', 'watch.15.bluetooth')
        + tx(344, f'{ic("down")} {T("Aşağı kaydır: yüze dön", "Swipe down: back to face")}', 16, 'muted'))

# ── 22 Karar çarkı ──────────────────────────────────────────────────────
@screen('watch.22.decision-wheel', 'Karar çarkı', [('yes', 'Sonuç: EVET'), ('no', 'Sonuç: HAYIR'), ('spinning', 'Dönüyor')], back='watch.16.tool-decision-wheel', tool=5, cls='dw', group='Araçlar',
        notes='Sağ yarı yeşil = EVET, sol yarı kırmızı = HAYIR (WatchPlayCore.h ile aynı). Ok ve sonuç aynı açıdan hesaplanır; bitişte tüm zemin 240 ms içinde sonucun tonuna döner, kaybeden yarı soluklaşır. '
              'Prototipte hedef açı dikey sınırın ±8° yakınına düşmez; böylece okun durduğu renk gözle de nettir. Tüm ekran tek dokunma hedefidir.')
def _(s):
    SI = lambda st, i: show_inline(st, i, s.default)
    aid = s.act('spin', 'Çarkı çevir', None, (44, 46, 380, 380))
    k, l = TA('Çarkı çevir', 'Spin the wheel')
    svg = ('<svg viewBox="0 0 468 468" aria-hidden="true"><path class="half no" d="M234 94A140 140 0 0 0 234 374Z" fill="#e5484d"/><path class="half yes" d="M234 94A140 140 0 0 1 234 374Z" fill="#30a46c"/>'
           '<g class="arrow" data-arrow transform="rotate(-38 234 234)"><line x1="176" y1="234" x2="344" y2="234" stroke="#fff" stroke-width="12" stroke-linecap="round"/><path d="M388 234L340 208V260Z" fill="#fff"/></g>'
           '<circle cx="234" cy="234" r="22" fill="#0b0a12" stroke="#fff" stroke-width="3"/></svg>')
    return (f'<button type="button" class="hit" style="{box(0, 0, 468, 468)}" data-action-id="{aid}" data-manual aria-label="{l}" data-i18n-aria="{k}">{svg}</button>'
        + tx(296, T('HAYIR', 'NO'), 19, '', 90, ';left:-110px;font-weight:800') + tx(296, T('EVET', 'YES'), 19, '', 90, ';left:110px;font-weight:800')
        + tx(46, SI('yes no', T('Dokun: yeniden çevir', 'Tap: spin again')) + SI('spinning', T('Çevriliyor…', 'Spinning…')), 17, '', 180, ';font-weight:700')
        + tx(386, f'<span data-dyn="result">' + SI('yes', T('EVET', 'YES')) + SI('no', T('HAYIR', 'NO')) + '</span>', 32, 'big', None, ';letter-spacing:1px')
        + EDGES)

# ── 23 Doğruluk / Cesaret ───────────────────────────────────────────────
@screen('watch.23.truth-dare', 'Doğruluk / Cesaret',
        [('idle', 'Bekliyor'), ('spinning', 'Şişe dönüyor'), ('truth', 'Doğruluk sorusu'), ('dare', 'Cesaret görevi'), ('long', 'Uzun metin')],
        back='watch.16.tool-truth-dare', tool=6, group='Araçlar',
        notes='Şişe 3,3 sn döner ve 12 noktadan birini tam gösterecek açıda durur; işaret edilen nokta yanar ve 650 ms görünür kalır, sonra soru kartı 240 ms’de gelir. '
              'Dönüş sırasında iki düğme gizlenir (kaynakla aynı). Sorular cihazdaki yerel listeden gelir; buradakiler o listeden örnektir. '
              '"spin-bottle" kaynakta ayrı bir dokunma işleyicisine sahip değil: prototipte olayı üretir ve son seçilen türle yeniden çevirir; seçim yoksa iki düğmeyi vurgular.')
def _(s):
    S = lambda st, i: show(st, i, s.default); SI = lambda st, i: show_inline(st, i, s.default)
    aid = s.act('spin-bottle', 'Şişeyi çevir', None, (84, 84, 300, 220))
    k, l = TA('Şişeyi çevir', 'Spin the bottle')
    dots = ''.join(f'<circle data-dotn="{i}" cx="{234 + 112 * math.cos(math.radians(i * 30)):.1f}" cy="{192 + 112 * math.sin(math.radians(i * 30)):.1f}" r="5" fill="#5b5675"/>' for i in range(12))
    bottle = ('<g data-bottle transform="rotate(-30 234 192)"><rect x="166" y="169" width="106" height="46" rx="23" fill="#12b5a5"/><rect x="266" y="182" width="62" height="20" rx="8" fill="#39d8c8"/>'
              '<rect x="316" y="180" width="18" height="24" rx="6" fill="#ffc24d"/><rect x="186" y="178" width="56" height="5" rx="2.5" fill="#b9fff3" opacity=".8"/></g>')
    q = (SI('truth', dyn('question', T('Bir süper gücün olsa hangisini seçerdin?', 'If you had one superpower, which would you pick?')))
         + SI('dare', dyn('question', T('Bir hayvanı taklit et, diğerleri tahmin etsin.', 'Imitate an animal and let the others guess.')))
         + SI('long', dyn('question', T('Yirmi saniye boyunca komik bir robot dansı yap ve sonunda en sevdiğin süper kahraman pozunu göster.', 'Do a funny robot dance for twenty seconds and finish with your favourite superhero pose.'))))
    return (title(T('Doğruluk / Cesaret', 'Truth / Dare'), 44).replace('style="', 'style="font-size:20px;')
        + S('idle spinning', f'<button type="button" class="hit" style="{box(84, 84, 300, 220)}" data-action-id="{aid}" data-manual aria-label="{l}" data-i18n-aria="{k}"><svg viewBox="84 84 300 220" width="300" height="220" aria-hidden="true">{dots}{bottle}</svg></button>')
        + S('truth dare long', tx(92, f'<span data-dyn="truth_or_dare">' + SI('truth', f'<span class="c-mint">{T("DOĞRULUK", "TRUTH")}</span>') + SI('dare long', f'<span class="c-sun">{T("CESARET", "DARE")}</span>') + '</span>', 16, '', None, ';letter-spacing:2px;font-weight:800')
            + f'<div class="tx" data-qcard style="top:122px;font-size:22px;width:304px;line-height:28px;font-weight:700">{q}</div>')
        + S('idle truth dare long', btn(s, 'dogruluk.0', 'Doğruluk', 84, 312, 146, 62, T('Doğruluk', 'Truth'), 'sky', manual=True, attrs=' data-kind="truth"')
            + btn(s, 'cesaret.1', 'Cesaret', 238, 312, 146, 62, T('Cesaret', 'Dare'), 'plum', manual=True, attrs=' data-kind="dare"'))
        + tx(384, SI('idle', T('Birini seç, şişeyi çevir', 'Pick one to spin the bottle')) + SI('spinning', T('Şişe kime dönecek?', 'Who will it point at?')), 16, 'muted', 230))

# ── 24 Gece dinle ───────────────────────────────────────────────────────
@screen('watch.24.podcast', 'Gece dinle',
        [('idle', 'Boş'), ('ready', 'Hazır (adres var)'), ('preparing', 'Hazırlanıyor'), ('playing', 'Çalıyor'), ('paused', 'Duraklatıldı'), ('stopping', 'Durduruluyor'), ('error', 'Hata'), ('long', 'Uzun başlık')],
        back='watch.16.tool-podcast', tool=8, group='Araçlar',
        notes='Kenar halkası uyku zamanlayıcısının kalan süresini gösterir (dinamik). Ekolayzır çubukları yalnız çalarken hareket eder; ekran terk edilince durur. Süre ve başlık dinamik.')
def _(s):
    S = lambda st, i: show(st, i, s.default); SI = lambda st, i: show_inline(st, i, s.default)
    ttl = (SI('idle', f'<span class="muted">{T("Podcast / radyo", "Podcast / radio")}</span>') + SI('ready preparing playing paused stopping error', dyn('title', 'Örnek Bilim Sohbetleri'))
           + SI('long', dyn('title', 'Çok Uzun Adlı Örnek Gece Podcast Yayını – Bölüm 128')))
    st = (SI('idle', T('MP3 veya podcast adresini telefondan ekle', 'Add an MP3 or podcast address from your phone')) + SI('ready', T('Çalmaya hazır', 'Ready to play'))
          + SI('preparing', f'<span class="c-sun">{T("Yayın hazırlanıyor…", "Preparing the stream…")}</span>')
          + SI('playing long', f'<span class="c-mint">{T("Çalıyor · mikrofon kullanılmıyor", "Playing · mic not in use")}</span>') + SI('paused', T('Duraklatıldı', 'Paused'))
          + SI('stopping', T('Durduruluyor…', 'Stopping…')) + SI('error', f'<span class="c-coral">{dyn("error", T("Yayına erişilemedi", "Could not reach the stream"))}</span>'))
    tm = (SI('idle ready preparing error', dyn('seconds', '00:00')) + SI('playing paused stopping long', f'{dyn("seconds", "12:04")} <span class="muted" style="font-size:16px">· {dyn("sleep_minutes", "18")} {T("dk sonra duracak", "min until stop")}</span>'))
    eq = '<span class="eqbars c-plum" style="left:209px;top:168px"><i></i><i></i><i></i><i></i><i></i></span>'
    return (S('playing paused long', ring(.6, 'sleep_minutes', '#9a6bff'))
        + title(T('Gece dinle', 'Night listening'), 50) + tx(86, ttl, 18, 'clip1', 270, ';font-weight:700')
        + f'<div data-live-in="playing long" class="{"live" if s.default in ("playing", "long") else ""}"><div class="tx c-plum" style="top:124px;font-size:100px;line-height:1">{ic("headphones")}</div>{eq}</div>'
        + tx(236, st, 16, 'muted', 290, ';line-height:21px') + tx(284, tm, 22, 'num', None, ';font-weight:700')
        + btn(s, 'oynat.0', 'Oynat / Duraklat / Devam et', 84, 318, 146, 60,
              SI('idle ready error', f'{ic("play")}{T("Oynat", "Play")}') + SI('preparing playing stopping long', f'{ic("pause")}{T("Duraklat", "Pause")}') + SI('paused', f'{ic("play")}{T("Devam et", "Resume")}'),
              'plum', manual=True, attrs=' data-disabled-in="idle"')
        + btn(s, 'durdur.1', 'Durdur', 238, 318, 146, 60, f'{ic("stop")}{T("Durdur", "Stop")}', manual=True, attrs=' data-disabled-in="idle ready error"'))

# ── 25 Claude okuyucu ───────────────────────────────────────────────────
READER_SAMPLE = ('Örnek yanıt: Yarınki sunum için üç başlık öneriyorum.\n\n1) Sorunu tek cümleyle anlat.\n2) Çözümü küçük bir örnekle göster.\n3) Bir sonraki adımı net söyle.\n\n'
                 'Her başlık için birer slayt yeterli. Açılışta kısa bir soru sormak dinleyiciyi içeri çeker; kapanışta ise tek bir çağrı bırak.\n\n'
                 'İstersen konuşma notlarını da madde madde çıkarabilirim. Süre on dakikayı geçmesin diye her bölüme yaklaşık üç dakika ayır.')
@screen('watch.25.claude-reader', 'Claude yanıt okuyucu',
        [('reply', 'Yanıt (uzun metin)'), ('connecting', 'Bağlanıyor'), ('empty', 'Bağlı · içerik yok'), ('recording', 'Dinliyor'), ('uploading', 'Mac’e gönderiliyor'),
         ('transcribing', 'Yazıya çevriliyor'), ('draft', 'Taslak'), ('sending', 'Sohbete gönderiliyor'), ('error', 'Hata'), ('muted', 'Mikrofon kapalı')],
        back='watch.16.tool-claude', tool=9, swipe='horizontal', group='Araçlar',
        notes='Metin parmakla birlikte dikey kayar (ataletli); bu ekranda dikey kaydırma metne aittir, yatay kaydırma karusele. Sağ kenardaki ince yay kaydırma konumunu gösterir. '
              'Mikrofon 80 px; dinlerken nabız, çalışırken dönen yay. Mikrofon kapalı durumu nötr; hata gibi görünmez. Örnek metin kurgudur, gerçek sohbet içeriği yoktur.')
def _(s):
    S = lambda st, i: show(st, i, s.default); SI = lambda st, i: show_inline(st, i, s.default)
    aid = s.act('dictation-toggle', 'Mikrofona dokun: kaydı başlat / bitir ve gönder', None, (194, 326, 80, 80))
    k, l = TA('Mikrofon: kaydı başlat / bitir ve gönder', 'Microphone: start / finish and send')
    st = (SI('reply empty uploading transcribing draft sending error muted', f'<span class="c-mint"><span class="dot"></span>{T("Bağlı", "Connected")}</span>')
          + SI('connecting', f'<span class="c-sun"><span class="dot"></span>{T("Bağlanıyor", "Connecting")}</span>') + SI('recording', f'<span class="c-coral"><i class="recdot"></i>{T("Dinliyorum", "Listening")}</span>'))
    note = (SI('reply', f'<span data-dyn="scroll_offset" class="num">1–7 / 19</span> · {T("kaydır", "scroll")}') + SI('recording', f'<span class="c-coral num">{dyn("recorded_seconds", "8")} sn</span>')
            + SI('uploading', T('Kayıt Mac’e gönderiliyor…', 'Sending the recording to your Mac…')) + SI('transcribing', T('Mac’te yazıya çevriliyor…', 'Transcribing on your Mac…'))
            + SI('sending', T('Sohbete gönderiliyor…', 'Sending to the chat…')) + SI('draft', T('Taslak · gönderilmeden önce', 'Draft · before sending'))
            + SI('error', f'<span class="c-sun">{dyn("error", T("Gönderim belirsiz. Sohbeti kontrol et.", "Delivery unclear. Check the chat."))}</span>') + SI('muted', T('Mikrofon kapalı', 'Mic is off')))
    mic = (f'<svg viewBox="0 0 88 88" width="88" height="88" style="position:absolute;left:-4px;top:-4px" aria-hidden="true">'
           + S('uploading transcribing sending', '<circle class="spinarc" cx="44" cy="44" r="42" fill="none" stroke="#ffc24d" stroke-width="4" stroke-linecap="round" stroke-dasharray="70 194"/>').replace('<div', '<g').replace('</div>', '</g>')
           + '</svg>')
    return (title(f'<span class="c-sun">{T("Claude", "Claude")}</span>', 42) + tx(74, st, 16, 'muted')
        + S('reply error', f'<div class="reader" data-drag="y" data-reader><div class="body" data-dyn="reply_text">{html.escape(READER_SAMPLE)}</div></div>'
            '<svg class="ring" viewBox="0 0 468 468" aria-hidden="true"><path d="M436.6 190A208 208 0 0 1 436.6 278" fill="none" stroke="#2b2840" stroke-width="5" stroke-linecap="round"/><path data-scrollbar d="M436.6 190A208 208 0 0 1 440 212" fill="none" stroke="#aca7c2" stroke-width="5" stroke-linecap="round"/></svg>')
        + S('draft sending', f'<div class="reader draft"><div class="body" data-dyn="draft_text">{T("Teşekkürler. İkinci başlık için kısa bir örnek de ekler misin?", "Thanks. Could you add a short example for the second point?")}</div></div>')
        + S('connecting empty', tx(140, T('Hesabındaki sohbeti Chrome uzantısından bağla. Son yanıt burada görünsün.', 'Link your chat from the Chrome extension. The last reply will show here.'), 19, '', 300, ';line-height:26px'))
        + S('recording', tx(150, T('Konuş; bitirmek için mikrofona tekrar dokun.', 'Speak; tap the mic again to finish.'), 20, '', 290, ';line-height:27px')
            + '<span class="pulse" style="left:184px;top:316px;width:100px;height:100px"></span>')
        + S('uploading transcribing', '<div class="prog indet" style="left:104px;top:200px;width:260px"><i></i></div>')
        + S('muted', tx(150, T('Sesle yanıt için mikrofonu hızlı ayarlardan aç.', 'Turn the mic on in quick settings to answer by voice.'), 19, 'muted', 290, ';line-height:26px'))
        + tx(302, note, 16, 'muted', 300)
        + f'<button type="button" class="btn round plum" style="{box(194, 326, 80, 80)}" data-action-id="{aid}" data-manual aria-label="{l}" data-i18n-aria="{k}" '
          f'data-class-in="recording:danger;uploading transcribing sending muted:ghost">{mic}'
          + SI('reply connecting empty recording uploading transcribing draft sending error', f'<span style="font-size:34px;display:grid">{ic("mic")}</span>') + SI('muted', f'<span style="font-size:34px;display:grid" class="muted">{ic("mic-off")}</span>') + '</button>')

# ── 26 Hesaplar ─────────────────────────────────────────────────────────
@screen('watch.26.account-dashboard', 'Hesaplar', [('data', 'Veri var'), ('empty', 'Veri yok'), ('partial', 'Yalnız biri'), ('long', 'Uzun metin')],
        back='watch.16.tool-accounts', tool=10, cls='black', group='Araçlar',
        notes='Kullanım değerleri tarayıcı sayfasında görünen serbest metindir; sayı varsayılmaz, grafik uydurulmaz. Veri yoksa nötr boş durum. Kontrol yok; saat dinamik.')
def _(s):
    SI = lambda st, i: show_inline(st, i, s.default)
    def card(y, name, tone, field, filled, sample, longs=None):
        empty = ' '.join(x for x in ('data', 'empty', 'partial', 'long') if x not in filled.split())
        body = SI(filled.replace('long', '').strip() if longs else filled, dyn(field, sample)) + (SI('long', dyn(field, longs)) if longs else '') + SI(empty, f'<span class="muted">{T("Görünür kullanım bilgisi yok", "No visible usage info")}</span>')
        return f'<div class="usage" style="{box(70, y, 328, 100)}"><b class="{tone}"><span class="dot"></span>{name}</b><span>{body}</span></div>'
    return (tx(52, dyn('local_time', '09:41'), 46, 'big num')
        + card(118, 'Claude', 'c-sun', 'claude_usage', 'data partial long', T('Haftalık sınırın %42’si kullanıldı', '42% of the weekly limit used'),
               T('Haftalık sınırın %42’si kullanıldı · sıfırlanma Pazartesi 09:00', '42% of weekly limit used · resets Monday 09:00'))
        + card(228, 'ChatGPT', 'c-mint', 'chatgpt_usage', 'data long', T('Bugün 18 mesaj · sınır görünmüyor', '18 messages today · no limit shown'))
        + tx(342, T('Değerler tarayıcı uzantısından okunur', 'Values are read from the browser extension'), 16, 'muted', 310)
        + EDGES)

# ── 27 Performans ───────────────────────────────────────────────────────
@screen('watch.27.performance', 'Performans', [('idle', 'Bekliyor'), ('active', 'Ölçülüyor'), ('rhythm', 'Ritim bulundu'), ('finished', 'Bitti · puan'), ('error', 'Hata')],
        back='watch.16.tool-performance', tool=4, group='Araçlar',
        notes='Canlı grafik: camgöbeği = hareket, pembe = ses seviyesi. Okunmayan dip not ("Eğlencelik · detaylar telefonda") saatten kaldırıldı; aynı bilgi telefon sayfasında duruyor. Hata metni durum satırında gösterilir.')
def _(s):
    SI = lambda st, i: show_inline(st, i, s.default)
    st = (SI('idle', T('Cihazı sabit zemine koy', 'Place the device on a steady surface')) + SI('active', T('Ritim bekleniyor', 'Waiting for a rhythm'))
          + SI('rhythm', f'<span class="num">{dyn("bpm", "96")}</span> {T("ritim / dk", "beats / min")}') + SI('finished', f'{T("Hareket puanı", "Motion score")}: <b class="num">{dyn("score", "72")}</b> / 100')
          + SI('error', f'<span class="c-coral">{dyn("error", T("Kayıt belleği dolu", "Session memory is full"))}</span>'))
    chart = ('<svg viewBox="0 0 332 104" style="position:absolute;left:68px;top:160px;width:332px;height:104px" aria-hidden="true"><path d="M0 102H332" stroke="#3d3954" stroke-width="2"/>'
             '<polyline data-line="motion" fill="none" stroke="#22d3ee" stroke-width="3" stroke-linejoin="round" points="0,80 30,62 60,70 90,40 120,58 150,30 180,52 210,44 240,66 270,36 300,50 332,42"/>'
             '<polyline data-line="sound" fill="none" stroke="#f472d0" stroke-width="3" stroke-linejoin="round" points="0,92 30,84 60,88 90,70 120,80 150,60 180,76 210,82 240,64 270,74 300,58 332,70"/></svg>')
    return (title(T('Performans', 'Performance'), 46) + tx(80, T('Yalnız cihazda · ham ses kaydedilmez', 'On-device only · no raw audio saved'), 16, 'muted', 290)
        + tx(104, SI('idle error', dyn('elapsed_seconds', '0:00')) + SI('active rhythm', dyn('elapsed_seconds', '1:24')) + SI('finished', dyn('elapsed_seconds', '3:10')), 40, 'big num')
        + f'<div data-dim-in="idle error">{chart}</div>'
        + tx(270, f'<span style="color:#22d3ee"><span class="dot"></span>{T("Hareket", "Motion")}</span> &nbsp; <span style="color:#f472d0"><span class="dot"></span>{T("Ses seviyesi", "Sound level")}</span>', 16)
        + tx(296, st, 17, '', 300)
        + btn(s, 'baslat.0', 'Başlat / Bitir', 110, 326, 248, 58, SI('idle finished error', f'{ic("play")}{T("Başlat", "Start")}') + SI('active rhythm', f'{ic("stop")}{T("Bitir", "Finish")}'), 'primary', manual=True,
              attrs=' data-class-in="active rhythm:danger"'))

# ── 28 Zar ──────────────────────────────────────────────────────────────
PIPS = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, -1), (-1, 1), (1, 1)], 5: [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)], 6: [(-1, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (1, 1)]}
def die(n, cx, cy, size, value):
    pips = ''.join(f'<i style="left:{50 + px * 27 - 6.5:.1f}%;top:{50 + py * 27 - 6.5:.1f}%;width:13%;height:13%"></i>' for px, py in PIPS[value])
    return f'<div class="die" data-die="{n}" data-value="{value}" style="left:{cx - size // 2}px;top:{cy - size // 2}px;width:{size}px;height:{size}px;border-radius:{round(size * .17)}px">{pips}</div>'
@screen('watch.28.dice', 'Zar', [('one', 'Tek zar'), ('two', 'İki zar'), ('rolling', 'Atılıyor')], back='watch.16.tool-dice', tool=11, group='Araçlar',
        notes='Atış 1300 ms: yüzler 85 ms’de bir değişir, zar hafifçe sallanır; bitişte 160 ms "oturma". Gösterilen son yüz(ler) ile toplam aynı değerden hesaplanır. Zar alanına dokunmak veya sallamak atar; 1 zar / 2 zar seçimi de atar (kaynakla aynı).')
def _(s):
    S = lambda st, i: show(st, i, s.default); SI = lambda st, i: show_inline(st, i, s.default)
    aid = s.act('roll', 'Zar at', None, (90, 106, 288, 190))
    k, l = TA('Zar at', 'Roll')
    return (title(SI('one rolling', T('Zar', 'Dice')) + SI('two', T('İki zar', 'Two dice')), 44)
        + f'<div data-total hidden>{tx(78, f"{T("Toplam", "Total")}: <b class=num data-dyn=total>7</b>", 18)}</div>'
        + f'<button type="button" class="hit" style="{box(90, 106, 288, 190)}" data-action-id="{aid}" data-manual aria-label="{l}" data-i18n-aria="{k}"></button>'
        + f'<div data-dice style="pointer-events:none">{die(1, 234, 200, 170, 5)}</div>'
        + btn(s, '1-zar.0', '1 zar', 88, 306, 140, 60, T('1 zar', '1 die'), '', manual=True, attrs=' aria-pressed="true" data-count="1"')
        + btn(s, '2-zar.1', '2 zar', 240, 306, 140, 60, T('2 zar', '2 dice'), '', manual=True, attrs=' aria-pressed="false" data-count="2"')
        + tx(378, T('Dokun veya salla', 'Tap or shake'), 16, 'muted'))

# ── 29 Denge ölçer ──────────────────────────────────────────────────────
@screen('watch.29.level', 'Denge ölçer', [('tilted', 'Eğik'), ('flat', 'Düz')], back='watch.16.tool-level', tool=12, group='Araçlar',
        notes='Kabarcık eğimi 80 ms yumuşatmayla izler; ±0,04 g içinde yeşile döner ve "Düz" yazar. Prototipte eğim, ekranda sürükleyerek benzetilir. Açılar dinamik.')
def _(s):
    SI = lambda st, i: show_inline(st, i, s.default)
    svg = ('<svg class="ring" viewBox="0 0 468 468" aria-hidden="true"><circle cx="234" cy="218" r="120" fill="none" stroke="#55506f" stroke-width="2"/><circle cx="234" cy="218" r="60" fill="none" stroke="#3d3954" stroke-width="2"/>'
           '<circle cx="234" cy="218" r="30" fill="none" stroke="#35d39a" stroke-width="2" stroke-dasharray="4 6"/><path d="M114 218H354M234 98V338" stroke="#3d3954" stroke-width="2"/></svg>')
    return (title(T('Denge ölçer', 'Level'), 46) + svg
        + f'<div data-drag="xy" data-level style="position:absolute;{box(104, 88, 260, 260)};touch-action:none"></div>'
        + '<span data-bubble style="position:absolute;left:208px;top:192px;width:52px;height:52px;border-radius:50%;background:#ffc24d;box-shadow:inset 0 0 0 3px #fff;transform:translate(38px,-22px);pointer-events:none"></span>'
        + tx(356, SI('tilted', f'X <span data-dyn="tilt_x" class="num">2.4</span>° &nbsp; Y <span data-dyn="tilt_y" class="num">-1.4</span>°') + SI('flat', f'<span class="c-mint">{ic("check")} {T("Düz", "Level")}</span>'), 21, '', None, ';font-weight:700')
        + EDGES)

# ── 30 / 31 alt menüler ─────────────────────────────────────────────────
@screen('watch.30.device-settings', 'Cihaz ayarları', [('default', 'Varsayılan')], back='watch.02.settings', group='Ayarlar', notes='Üç satır 72 px, ikon rozetli.')
def _(s):
    return (title(T('Cihaz', 'Device'))
        + row(s, 'bluetooth.0', 'Bluetooth', 104, 72, 'bluetooth', 'sky', T('Bluetooth', 'Bluetooth'), 'watch.15.bluetooth')
        + row(s, 'titresim.1', 'Titreşim', 186, 72, 'vibrate', 'mint', T('Titreşim', 'Haptics'), 'watch.14.haptics')
        + row(s, 'saat-ve-alarm.2', 'Saat ve alarm', 268, 72, 'bell', 'sun', T('Saat ve alarm', 'Clock and alarm'), 'watch.17.clock')
        + cap(s, 'geri.3', 'Geri', T('Geri', 'Back'), 'watch.02.settings'))

@screen('watch.31.display-settings', 'Ekran ve görünüm', [('default', 'Varsayılan')], back='watch.02.settings', group='Ayarlar', notes='Üç satır 72 px, ikon rozetli.')
def _(s):
    return (title(T('Ekran', 'Display'))
        + row(s, 'parlaklik.0', 'Parlaklık', 104, 72, 'sun', 'sun', T('Parlaklık', 'Brightness'), 'watch.32.brightness')
        + row(s, 'yuz-gorunumu.1', 'Yüz görünümü', 186, 72, 'face', 'plum', T('Yüz görünümü', 'Face style'), 'watch.12.appearance')
        + row(s, 'saat-ve-gece.2', 'Saat ve gece', 268, 72, 'moon', 'sky', T('Saat ve gece', 'Clock and night'), 'watch.17.clock')
        + cap(s, 'geri.3', 'Geri', T('Geri', 'Back'), 'watch.02.settings'))

# ── 32 Parlaklık ────────────────────────────────────────────────────────
@screen('watch.32.brightness', 'Parlaklık', [('default', 'Varsayılan'), ('min', 'En düşük'), ('max', 'En yüksek')], back='watch.31.display-settings', group='Ayarlar',
        notes='−/+ 96 px daire, 10’luk adım; alt sınır korunur (kaynakta 10/255). Kenar halkası ve yüzde dinamik.')
def _(s):
    km, lm = TA('Parlaklığı azalt', 'Brightness down'); kp, lp = TA('Parlaklığı artır', 'Brightness up')
    return (ring(.7, 'brightness_percent') + title(T('Parlaklık', 'Brightness'), 62)
        + tx(98, f'{dyn("brightness_percent", "70")}<span style="font-size:.5em">%</span>', 76, 'big num')
        + btn(s, 'button.0', '− (parlaklık azalt)', 78, 206, 96, 96, ic('minus'), 'round', manual=True, attrs=f' aria-label="{lm}" data-i18n-aria="{km}" data-step="-10"')
        + tx(232, f'<span class="c-sun">{ic("sun")}</span>', 44)
        + btn(s, 'button.1', '+ (parlaklık artır)', 294, 206, 96, 96, ic('plus'), 'round primary', manual=True, attrs=f' aria-label="{lp}" data-i18n-aria="{kp}" data-step="10"')
        + cap(s, 'geri.2', 'Geri', T('Geri', 'Back'), 'watch.31.display-settings'))
