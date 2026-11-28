#!/usr/bin/env python3
"""Tüm statik çıktıları üretir:  python3 tools/build.py
Çıktı: watch/screens/*.html, phone/screens/*.html, index.html, shared/data.js,
shared/i18n.en.js, assets/icons/*.svg, manifest-return.json, animations.json"""
import json, os, sys, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core
from core import *
import watch, phone

def w(path, text):
    p = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8', newline='\n').write(text)

WATCH = [s for s in SCREENS if s.surface == 'watch']
PHONE = [s for s in SCREENS if s.surface == 'phone']
SCRIPTS = '<script src="../../shared/data.js"></script>\n<script src="../../shared/i18n.en.js"></script>\n<script src="../../shared/ui.js"></script>'

def states_json(s):
    return html.escape(json.dumps([{'id': a, 'label': b} for a, b in s.states], ensure_ascii=False), quote=True)

# ── animasyon tanımları ────────────────────────────────────────────────
ALLW = 'watch.*'
MENUS = [s.sid for s in WATCH if s.sid[6:8] in ('00', '01', '02', '04', '05', '06', '07', '09', '12', '14', '15', '30', '31', '32')]
KB = [s.sid for s in WATCH if s.sid.startswith('watch.08')]
CARDS = [s.sid for s in WATCH if s.sid.startswith('watch.16')]
E_OUT = 'cubic-bezier(.2,.8,.2,1)'
def A(i, sc, trig, dur, ease, frm, to, rep, cancel, impl):
    return {'animation_id': i, 'screen_id': sc, 'trigger': trig, 'duration_ms': dur, 'easing': ease, 'from': frm, 'to': to, 'repeat': rep, 'cancel': cancel, 'implementation': impl}
ANIMS = [
 A('nav.forward', ALLW, 'data-nav taşıyan düğmeye dokunma (alt sayfaya giriş)', 220, E_OUT, {'translateX_px': 96, 'opacity': 0}, {'translateX_px': 0, 'opacity': 1}, 'yok',
   'Önce eski ekran 90 ms’de çıkar (translateX −48, opacity 0, ease-in). Animasyon sırasında yeni dokunma gelirse hedef ekran son durumuna atlar; işlev gecikmez.', 'styles.css: .ws.enter-forward / .ws.leave-forward · ui.js: go()'),
 A('nav.back', ALLW, 'Geri / Kapat / Vazgeç / Tamam yayına dokunma', 220, E_OUT, {'translateX_px': -96, 'opacity': 0}, {'translateX_px': 0, 'opacity': 1}, 'yok', 'nav.forward ile aynı; yön ters.', 'styles.css: .ws.enter-back / .ws.leave-back'),
 A('nav.vertical', ['watch.00.control', 'watch.21.quick-settings'], 'Kapat (aşağı, yüze dönüş) veya hızlı ayarlara giriş (yukarı)', 220, E_OUT, {'translateY_px': '±96', 'opacity': 0}, {'translateY_px': 0, 'opacity': 1}, 'yok', 'nav.forward ile aynı.', 'styles.css: .ws.enter-up / .ws.enter-down'),
 A('press', '*', 'pointerdown (dokunma anı)', 100, 'ease-out', {'scale': 1, 'brightness': 1, 'inner_outline_alpha': 0}, {'scale': 0.955, 'brightness': 1.28, 'inner_outline_alpha': 0.4}, 'yok',
   'Parmak hedefin 8 px dışına çıkarsa veya kaydırma başlarsa 100 ms’de geri döner ve eylem tetiklenmez. Bırakınca 100 ms’de normale döner. Mevcut titreşim geri bildirimi aynı anda çalışır.', 'styles.css: .is-pressed · ui.js: press()'),
 A('swipe.drag', ALLW, 'Parmak 10 px’ten fazla hareket edince (eksen kilitlenir)', 0, 'doğrusal (parmağı birebir izler)', {'offset_px': 0}, {'offset_px': '±468 (parmak konumu)'}, 'yok',
   'Bırakıldığında eşik (84 px, ya da en az 42 px’lik hızlı fiske) aşılmadıysa swipe.settle ile 0’a döner; hiçbir araç başlatılmaz / kayıt durdurulmaz (WatchSwipe.h ile aynı güvence).', 'ui.js: swipe()'),
 A('swipe.settle', ALLW, 'Kaydırma bırakılınca', '120 + kalan_px × 100 / 468  (120–220)', 'ease-out cubic: 1−(1−t)³', {'offset_px': 'bırakma anındaki değer'}, {'offset_px': '±468 (onay) veya 0 (iptal)'}, 'yok',
   'Yerleşme sırasında yeni dokunma gelirse animasyon hedef konuma atlar.', 'ui.js: settle() · kaynak: WatchSwipe.h release()/compose()'),
 A('carousel.dots', CARDS, 'Araç kartı değişince', 120, 'ease-out', {'dot_px': 6}, {'dot_px': 12}, 'yok', 'Yok; anlık durum.', 'styles.css: .pdots i.on'),
 A('ring.value', ['watch.09.sound', 'watch.32.brightness', 'watch.24.podcast'], 'Değer değişince (− / + / sürgü / zamanlayıcı)', 160, E_OUT, {'arc': 'eski değer'}, {'arc': 'yeni değer (0–262°)'}, 'yok', 'Yeni değer gelirse hedef güncellenir, baştan başlamaz.', 'styles.css: .ring .val'),
 A('slider.drag', ['watch.09.sound'], 'Sürgü üzerinde yatay sürükleme', 0, 'doğrusal (parmağı izler)', {'value': 'eski'}, {'value': '0–100'}, 'yok', 'Parmak kalkınca son değer kalır.', 'ui.js: sound()'),
 A('switch.toggle', ['watch.14.haptics', 'watch.18.alarm-settings'], 'Aç/kapa satırına dokunma', 140, E_OUT, {'knob_x_px': 0, 'track': '#4a4660'}, {'knob_x_px': 24, 'track': '#4f8dff'}, 'yok', 'Ters dokunuşta bulunduğu yerden geri döner.', 'styles.css: .sw'),
 A('key.pop', KB, 'Klavye tuşuna basma', 90, 'ease-out', {'scale': 0.9}, {'scale': 1}, 'yok', 'Parmak kalkınca balon hemen kaybolur.', 'styles.css: .keypop · ui.js: keyboard()'),
 A('caret.blink', KB, 'Klavye ekranı açıkken', 1000, 'steps(1)', {'opacity': 1}, {'opacity': 0}, 'sonsuz', 'Ekran terk edilince durur.', 'styles.css: .caret'),
 A('wifi.scan-sweep', ['watch.05.wifi-scan'], 'Tarama başlayınca (state=scanning)', 1400, 'linear', {'rotate_deg': 0}, {'rotate_deg': 360}, 'sonsuz', 'Tarama bitince veya ekran terk edilince durur.', 'styles.css: .sweep'),
 A('meeting.rec-pulse', ['watch.10.meeting'], 'Kayıt başlayınca (state=recording)', 1600, 'ease-out', {'scale': 0.86, 'opacity': 0.75}, {'scale': 1.12, 'opacity': 0}, 'sonsuz', 'Ara ver / Bitir / ekranı terk etme anında durur.', 'styles.css: .pulse'),
 A('rec.dot-blink', ['watch.10.meeting', 'watch.25.claude-reader'], 'Kayıt / dinleme sürerken', 1200, 'ease-in-out', {'opacity': 1}, {'opacity': 0.25}, 'sonsuz (gidiş-dönüş)', 'Durum değişince veya ekran terk edilince durur.', 'styles.css: .recdot'),
 A('progress.indeterminate', ['watch.10.meeting', 'watch.25.claude-reader'], 'Süresi bilinmeyen işlem (bağlanıyor / işleniyor / gönderiliyor)', 1200, 'ease-in-out', {'translateX': '-100%'}, {'translateX': '260%'}, 'sonsuz', 'İşlem bitince veya ekran terk edilince durur.', 'styles.css: .prog.indet'),
 A('meeting.upload-progress', ['watch.10.meeting'], 'upload_progress değeri değişince', 200, 'linear', {'width_pct': 'eski'}, {'width_pct': 'upload_progress'}, 'yok', 'Yeni değer hedefi günceller.', 'styles.css: .prog>i'),
 A('bluetooth.pairing-pulse', ['watch.15.bluetooth'], 'Eşleştirme açıkken (state=pairing)', 1600, 'ease-out', {'scale': 0.86, 'opacity': 0.75}, {'scale': 1.12, 'opacity': 0}, 'sonsuz', 'Eşleşme tamamlanınca / kapatılınca / ekran terk edilince durur.', 'styles.css: .pulse'),
 A('alarm.pulse', ['watch.20.alarm-ringing'], 'Alarm çalmaya başlayınca', 1600, 'ease-out', {'scale': 0.86, 'opacity': 0.75}, {'scale': 1.12, 'opacity': 0}, 'sonsuz (iki halka, 800 ms faz farkı)', 'Ertele / Kapat anında durur.', 'styles.css: .pulse'),
 A('decision.spin', ['watch.22.decision-wheel'], 'Ekrana dokunma veya araç açılışı', 3300, 'ease-out quart: 1−(1−t)⁴', {'angle_rad': 'şimdiki açı'}, {'angle_rad': 'şimdiki + 5 tur + hedefe kalan fark'}, 'yok',
   'Dönerken yeniden dokunulursa o anki açıdan yeni dönüş başlar (kaynakla aynı). Ekran terk edilirse durur; sonuç üretilmez.', 'ui.js: decision() · kaynak: WatchPlayCore.h Spin'),
 A('decision.result', ['watch.22.decision-wheel'], 'decision.spin bitince', 240, 'ease-out', {'background': '#0b0a12', 'losing_half_opacity': 1}, {'background': 'EVET #0c6b4b / HAYIR #8f1f2c', 'losing_half_opacity': 0.28}, 'yok',
   'Yeni dönüş başlarsa zemin 240 ms’de nötre döner. Sonuç, okun son açısından hesaplanır: cos(açı) > 0 ⇒ EVET.', 'styles.css: .dw[data-result]'),
 A('bottle.spin', ['watch.23.truth-dare'], 'Doğruluk veya Cesaret düğmesi', 3300, 'ease-out quart: 1−(1−t)⁴', {'angle_deg': 'şimdiki açı'}, {'angle_deg': 'şimdiki + 5 tur + hedef (30°’nin katı)'}, 'yok', 'Dönüş sırasında düğmeler gizlidir; ekran terk edilirse durur ve soru seçilmez.', 'ui.js: truth()'),
 A('bottle.point-hold', ['watch.23.truth-dare'], 'bottle.spin bitince', 650, 'yok (bekleme)', {'dot': '#5b5675, r 5'}, {'dot': '#ffc24d, r 9'}, 'yok', 'Ekran terk edilirse iptal.', 'ui.js: truth()'),
 A('bottle.reveal', ['watch.23.truth-dare'], 'bottle.point-hold bitince', 240, E_OUT, {'translateY_px': 16, 'opacity': 0}, {'translateY_px': 0, 'opacity': 1}, 'yok', 'Yok.', 'ui.js: truth()'),
 A('dice.roll', ['watch.28.dice'], 'Zar alanına dokunma, sallama, 1 zar / 2 zar seçimi veya araç açılışı', 1300, 'doğrusal; yüz 85 ms’de bir (ikinci zar 75 ms), sallanma sin(t×0,02)×9°', {'face': 'rastgele dizi'}, {'face': 'die_1 / die_2'}, 'yok',
   'Atış sırasında yeni tetikleme atışı baştan başlatır (kaynakla aynı). Bitişte gösterilen yüz ile bildirilen değer aynı değişkendir.', 'ui.js: dice() · kaynak: WatchExtraUI.h'),
 A('dice.settle', ['watch.28.dice'], 'dice.roll bitince', 160, 'ease-out', {'scale': 0.9}, {'scale': 1, 'overshoot': 1.06}, 'yok', 'Yok.', 'styles.css: .die.settle'),
 A('podcast.eq', ['watch.24.podcast'], 'Yayın çalarken (state=playing)', 900, 'ease-in-out', {'scaleY': 0.3}, {'scaleY': 1}, 'sonsuz (5 çubuk, 150 ms kaydırmalı)', 'Duraklat / Durdur / ekranı terk etme anında durur.', 'styles.css: .live .eqbars i'),
 A('reader.scroll', ['watch.25.claude-reader'], 'Metin üzerinde dikey sürükleme', 0, 'parmağı izler; bırakınca 300 ms ease-out atalet', {'offset_px': 'şimdiki'}, {'offset_px': '0 … içerik − 194'}, 'yok', 'Yeni dokunma ataleti keser. Uçlarda sınırlanır.', 'ui.js: reader()'),
 A('reader.mic-pulse', ['watch.25.claude-reader'], 'Dinleme sürerken (state=recording)', 1600, 'ease-out', {'scale': 0.86, 'opacity': 0.75}, {'scale': 1.12, 'opacity': 0}, 'sonsuz', 'Kayıt bitince veya ekran terk edilince durur.', 'styles.css: .pulse'),
 A('reader.working-arc', ['watch.25.claude-reader'], 'Gönderme / yazıya çevirme sürerken', 1200, 'linear', {'rotate_deg': 0}, {'rotate_deg': 360}, 'sonsuz', 'İşlem bitince veya ekran terk edilince durur.', 'styles.css: .spinarc'),
 A('performance.live-chart', ['watch.27.performance'], 'Ölçüm başlayınca (state=active)', 200, 'linear (her örnekte sola kayar)', {'points': 'son 40 örnek'}, {'points': 'yeni örnek eklenmiş'}, 'sonsuz', 'Bitir veya ekranı terk etme anında durur.', 'ui.js: performance()'),
 A('level.bubble', ['watch.29.level'], 'Eğim değeri değişince', 80, 'üstel yumuşatma', {'x_y_px': 'eski'}, {'x_y_px': 'eğim × 160, ±115 px ile sınırlı'}, 'sürekli', 'Ekran terk edilince örnekleme durur. |eğim| < 0,04 ⇒ yeşil ve "Düz".', 'ui.js: level()'),
 A('phone.page-enter', 'web.*', 'Sayfa açılınca', 200, E_OUT, {'translateY_px': 10, 'opacity': 0}, {'translateY_px': 0, 'opacity': 1}, 'yok', 'Yok.', 'styles.css: .app section'),
 A('phone.drawer', 'web.*', 'Menü düğmesi / Menüyü kapat / karartıya dokunma', 240, E_OUT, {'translateX': '-102%', 'scrim_opacity': 0}, {'translateX': '0', 'scrim_opacity': 1}, 'yok', 'Ters komut gelirse bulunduğu yerden geri döner.', 'styles.css: #nav, .scrim'),
 A('phone.marquee-preview', ['web.marquee'], 'Önizleme görünürken', 'wordDuration (350–2000)', 'steps', {'word': 'n'}, {'word': 'n+1'}, 'sonsuz', 'Sayfa gizlenince veya Duraklat durumunda durur.', 'ui.js: marquee()'),
 A('phone.connecting-blink', 'web.*', 'Bağlanıyor durumunda üst bilgi noktası', 1200, 'ease-in-out', {'opacity': 1}, {'opacity': 0.25}, 'sonsuz (gidiş-dönüş)', 'Bağlantı durumu değişince durur.', 'styles.css: #dot.wait'),
 A('phone.mic-live', ['web.companion'], 'Dinleme sürerken', 1200, 'ease-in-out', {'opacity': 1}, {'opacity': 0.25}, 'sonsuz (gidiş-dönüş)', 'Dinleme bitince durur.', 'styles.css: .micbtn.live'),
 A('phone.disco-spin', ['web.nightclub'], 'Disko açıkken', 6000, 'linear', {'rotate_deg': 0}, {'rotate_deg': 360}, 'sonsuz', 'Disko kapanınca durur.', 'styles.css: .disco.on .ic'),
]
def anims_for(sid):
    out = []
    for a in ANIMS:
        sc = a['screen_id']
        if sc == '*' or (isinstance(sc, str) and sc.endswith('.*') and sid.startswith(sc[:-1])) or (isinstance(sc, list) and sid in sc):
            out.append(a['animation_id'])
    return out

# ── saat sayfaları ─────────────────────────────────────────────────────
for i, s in enumerate(WATCH):
    prev, nxt = WATCH[i - 1].sid, WATCH[(i + 1) % len(WATCH)].sid
    w(page_file(s.sid), f'''<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(s.title)} · {s.sid} · Maylo Watch</title>
<link rel="stylesheet" href="../../shared/styles.css">
</head>
<body class="proto proto-watch">
<!-- Tasarım referansı: 468×468 daire, merkez (234,234). Kritik içerik r≤210. HTML cihazda çalışmaz; ESP32 çizimine aktarılır. -->
<main class="watch" data-screen-id="{s.sid}" data-surface="watch" data-title="{html.escape(s.title, quote=True)}" data-state="{s.default}" data-states="{states_json(s)}" data-back="{s.back}" data-tool-index="{s.tool}" data-swipe="{s.swipe}" data-prev="{prev}" data-next="{nxt}">
<div class="ws {s.cls}">
{s.body}
</div>
</main>
{SCRIPTS}
</body>
</html>
''')

# ── telefon sayfaları ──────────────────────────────────────────────────
for i, s in enumerate(PHONE):
    prev, nxt = PHONE[i - 1].sid, PHONE[(i + 1) % len(PHONE)].sid
    active = 'home' if s.page == 'navigation-drawer' else s.page
    head, nav, bottom = phone.shell(s, active)
    drawer = ' drawer-open' if s.page == 'navigation-drawer' else ''
    w(page_file(s.sid), f'''<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#0d0c14">
<title>{html.escape(s.title)} · {s.sid} · Maylo Watch</title>
<link rel="stylesheet" href="../../shared/styles.css">
</head>
<body class="proto proto-phone{drawer}">
<div class="app shell" data-screen-id="{s.sid}" data-surface="phone" data-title="{html.escape(s.title, quote=True)}" data-state="{s.default}" data-states="{states_json(s)}" data-prev="{prev}" data-next="{nxt}">
{head}
<div class="layout">
{nav}
<main>
{s.body}
<div class="footer">Made by IGNOBLE · Maylo Watch</div>
</main>
</div>
{bottom}
<div class="scrim" data-scrim></div>
</div>
{SCRIPTS}
</body>
</html>
''')

# ── paylaşılan veri ────────────────────────────────────────────────────
kb = {}
for variant, (layout, is_ssid) in watch.KB_VARIANT.items():
    if layout in kb: continue
    kb[layout] = {'html': watch.kb_keys(variant), 'screenIds': {'ssid': f'watch.08.wifi-keyboard-{"ssid" if layout == "lower" else variant}', 'password': f'watch.08.wifi-keyboard-{"password" if layout == "lower" else variant}'}}
assert watch.kb_keys('ssid') == watch.kb_keys('password')
data = {
    'icons': {k: core.ic(k) for k in ICONS},
    'tools': [{'screenId': watch.tool_sid(i), 'title': watch.TOOLS[i][1], 'html': watch.tool_card(i) + watch.EDGES} for i in range(13)],
    'kb': kb,
    'titles': {s.sid: s.title for s in SCREENS},
    'order': {'watch': [s.sid for s in WATCH], 'phone': [s.sid for s in PHONE]},
}
w('shared/data.js', '/* Üretilmiş dosya (tools/build.py). Araç kartları, klavye düzenleri ve ikonlar: ui.js bunları kaydırma önizlemesi ve yerinde düzen değişimi için kullanır. */\nwindow.MAYLO_DATA=' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n')
en = {k: v[1] for k, v in sorted(I18N.items()) if v[1]}
tr = {k: v[0] for k, v in sorted(I18N.items())}
w('shared/i18n.en.js', '/* İsteğe bağlı İngilizce sözlük. Türkçe varsayılandır ve HTML içinde durur; bu dosya silinirse arayüz Türkçe çalışmaya devam eder. */\nwindow.MAYLO_I18N_EN=' + json.dumps(en, ensure_ascii=False, indent=1) + ';\n')
w('shared/i18n.tr.json', json.dumps(tr, ensure_ascii=False, indent=1) + '\n')
for k, v in ICONS.items():
    w(f'assets/icons/{k}.svg', f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#f6f3fc" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{v.replace("currentColor", "#f6f3fc")}</svg>\n')

# ── doğrulama: paket kimlikleri ────────────────────────────────────────
problems = []
for sid, k in KIT.items():
    s = next((x for x in SCREENS if x.sid == sid), None)
    if not s: problems.append(f'eksik ekran {sid}'); continue
    page = open(os.path.join(ROOT, page_file(sid)), encoding='utf-8').read()
    if f'data-screen-id="{sid}"' not in page: problems.append(f'{sid}: data-screen-id yok')
    for c in k['controls']:
        if f'data-action-id="{c["action_id"]}"' not in page: problems.append(f'{sid}: action yok {c["action_id"]}')
        if c.get('dom_id') and f'id="{c["dom_id"]}"' not in page: problems.append(f'{sid}: dom id yok {c["dom_id"]}')
    have = {a['action_id'] for a in s.actions}
    for c in k['controls']:
        if c['action_id'] not in have: problems.append(f'{sid}: manifest listesinde yok {c["action_id"]}')
    for a in s.actions:
        if a['origin'] == 'existing' and a['action_id'] not in {c['action_id'] for c in k['controls']}:
            problems.append(f'{sid}: pakette olmayan kimlik "existing" işaretli {a["action_id"]}')
DOM_IDS = '''menuToggle dot state nav closeMenu message home connectionPill batteryPill wake mute conversation tools marquee marqueeText messageMode wordOptions wordDurationValue wordDuration scrollOptions
marqueeSize marqueeColor marqueeSpeedValue marqueeSpeed sendMarquee pauseMarquee stopMarquee marqueeState wordPreview nightclub startNightclub stopNightclub nightclubState clock clockPreview clockDate alarmEnabled alarmTime alarmDays
allDays weekDays alarmSnooze nightDim saveAlarm testAlarm snoozeAlarm stopAlarm podcast podcastExample podcastTitle podcastUrl podcastSleep playPodcast pausePodcast stopPodcast podcastState youtubeUrl openYoutube connections
connectBluetooth disconnectBluetooth transportState bluetoothHelp nativeNetwork deviceHost connectWifi wifi scanWifi saveWifi scanNames profiles ssid0 pass0 ssid1 pass1 ssid2 pass2 voice volValue volume voiceName model apiKey keyState saveVoice testVoice appearance avatarTheme
saveAvatar faceButtons roboButtons device brightness hapticEnabled saveDevice testHaptic batteryDetails diag companion companionUrl companionKey saveCompanion companionKeyState openCompanion desktopCompanion closeCompanion
companionState companionReply companionUp companionDown companionMic bridge bridgeUrl bridgeToken saveBridge performance loadPerformance performanceSessions performanceDetail performanceTitle performanceSummary
performanceGraph performanceCursor performancePoint performancePeaks'''.split()
allphone = ''.join(open(os.path.join(ROOT, page_file(s.sid)), encoding='utf-8').read() for s in PHONE)
for d in DOM_IDS:
    if f'id="{d}"' not in allphone: problems.append(f'web DOM id yok: {d}')
if problems:
    print('\n'.join(problems)); sys.exit(1)

# ── manifest-return.json ───────────────────────────────────────────────
def rgb565(h):
    r, g, b = int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)
    return '0x%04X' % (((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3))
TOKENS = {'bg': '#0b0a12', 'surface': '#1b1926', 'surface-2': '#282537', 'surface-3': '#353149', 'line': '#3d3954', 'text': '#f6f3fc', 'muted': '#aca7c2', 'sun': '#ffc24d', 'sun-ink': '#2b1c00',
          'sky': '#4f8dff', 'plum': '#9a6bff', 'mint': '#35d39a', 'coral': '#ff6b6b', 'yes-bg': '#0c6b4b', 'no-bg': '#8f1f2c', 'wheel-yes': '#30a46c', 'wheel-no': '#e5484d'}
screens = []
for s in SCREENS:
    e = {'screen_id': s.sid, 'title': s.title, 'surface': 'watch' if s.surface == 'watch' else 'phone + web-desktop (aynı responsive HTML)', 'html': page_file(s.sid),
         'design_size': {'width': 468, 'height': 468, 'clip': 'circle', 'safe_radius': 210} if s.surface == 'watch' else {'phone': [390, 844], 'desktop': [1440, 1000], 'responsive_breakpoint_px': 900},
         'status': s.status, 'reference_image': KIT[s.sid]['image'], 'default_state': s.default, 'states': [{'id': a, 'label': b} for a, b in s.states],
         'actions': s.actions, 'dynamic_fields': s.dynamic, 'animations': anims_for(s.sid), 'notes': s.notes}
    if s.surface == 'watch':
        e['back_destination'] = s.back; e['gestures'] = {'none': 'kaydırma kapalı', 'carousel': 'yatay: araç kartları arasında yerinde; dikey: hızlı ayarlar / yüz', 'horizontal': 'yatay: araç karuseli; dikey: metin kaydırma', 'global': 'yatay: araç karuseli; yukarı: hızlı ayarlar; aşağı: yüz'}[s.swipe]
    screens.append(e)
new_actions = [dict(a, screen_id=s.sid) for s in SCREENS for a in s.actions if a['origin'] == 'new']
mr = {
 'format_version': 1, 'product': 'Maylo Watch', 'kit': 'Maylo-UI-Redesign-Kit-2026-11-28', 'scope': 'Yalnız menü, araç ve ayar arayüzleri. Robot yüzleri ve yüz/avatar animasyonları tasarlanmadı ve değiştirilmedi.',
 'counts': {'watch_screens': len(WATCH), 'phone_web_screens': len(PHONE), 'existing_actions_preserved': sum(len(k['controls']) for k in KIT.values()), 'new_actions': len(new_actions) + len(phone.GLOBAL_ACTIONS), 'animations': len(ANIMS)},
 'i18n': {'default': 'tr', 'attribute': 'data-i18n (metin), data-i18n-aria (aria-label), data-i18n-ph (placeholder)', 'dictionaries': {'tr': 'shared/i18n.tr.json (HTML içindeki varsayılanla aynı)', 'en': 'shared/i18n.en.js (isteğe bağlı)'}},
 'prototype_event': {'name': 'maylo:action', 'target': 'window', 'detail': ['screenId', 'actionId', 'value'], 'note': 'Parola alanlarında value her zaman null’dur. Gerçek API, OAuth, Bluetooth veya ev cihazı çağrısı yoktur; başarı mesajı üretilmez, yalnız "örnek durum" seçicisi ile durumlar gösterilir.'},
 'hardware_simulation': {'event': 'maylo:hardware', 'detail': ['screenId', 'button', 'gesture'], 'mapping': {'presentation': {'yellow click': 'watch.03.presentation.previous-slide', 'blue click': 'watch.03.presentation.next-slide', 'blue hold': 'sunumdan çık'},
                         'other_screens': {'blue hold': 'bas-konuş (başlat/bitir)', 'yellow double-click': 'Araçlar'}}, 'note': 'Yalnız prototip kabuğundaki fiziksel tuş benzetimi; ekrana yeni kontrol eklenmedi, tuş anlamları değişmedi.'},
 'design_tokens': {k: {'hex': v, 'rgb565': rgb565(v)} for k, v in TOKENS.items()},
 'layout_rules': {'watch': {'title_center_y': '56–74', 'content_band_y': '100–380', 'bottom_cap': {'y': 388, 'height': 80, 'use': 'Geri / Kapat / Tamam'}, 'top_cap': {'y': 0, 'height': 70, 'use': 'Vazgeç (klavye)'},
                            'min_touch_target': '56×56 (çoğu 60–100)', 'exception': 'Klavye harf tuşları 34.6–41×40 px: tam düzen 468 px daireye 56 px hedefle sığmaz; 60 px büyüteç balonu ile telafi edildi.', 'value_ring': {'radius': 203, 'stroke': 10, 'start_deg': 139, 'sweep_deg': 262}},
                  'phone': {'min_touch_target': '48 px', 'breakpoint': '900 px: altında çekmece + alt gezinme, üstünde kalıcı kenar çubuğu'}},
 'screens': screens,
 'global_controls': {'note': 'Telefon/web kabuğundaki gezinme kontrolleri her sayfada bulunur. Mevcut panelde vardı (data-page / #menuToggle / #closeMenu) ancak pakette action_id verilmemişti.', 'actions': phone.GLOBAL_ACTIONS},
 'new_actions': new_actions,
 'migration_map': [],
 'removed_or_merged_screens': [],
 'text_changes': [
   {'screen_id': 'watch.27.performance', 'change': '"Eğlencelik · detaylar telefonda" dip notu saatten kaldırıldı (0.58× yazı, okunmuyordu). Bilgi telefon Performans sayfasında duruyor. Performance.error metni durum satırına taşındı.'},
   {'screen_id': 'watch.14.haptics', 'change': 'Başlık "Titreşimli bildirimler" → "Titreşim"; düğme metni "Titreşim: Açık/Kapalı" yerine anahtar + Açık/Kapalı.'},
   {'screen_id': 'watch.*', 'change': 'Uzun başlıklar daire üst kısmına sığacak şekilde kısaltıldı (ör. "Wi-Fi bağlantısı" → "Wi-Fi", "Bluetooth bağlantısı" → "Bluetooth", "Cihaz ayarları" → "Cihaz").'},
   {'screen_id': 'watch.22.decision-wheel', 'change': '"Kararın hazır" yerine üstte "Dokun: yeniden çevir"; sonuç altta büyük EVET / HAYIR.'},
   {'screen_id': 'web.*', 'change': 'Üst bilgideki durum çipi yalnız bağlantıyı gösterir; "Mikrofon kapalı" artık kırmızı nokta ile gösterilmez.'}],
 'shared_assets': ['shared/styles.css', 'shared/ui.js', 'shared/data.js', 'shared/i18n.en.js', 'shared/i18n.tr.json'] + [f'assets/icons/{k}.svg' for k in ICONS],
 'open_questions': [
   'watch.23.truth-dare.spin-bottle: kaynakta şişe alanı için ayrı dokunma işleyicisi görünmüyor. Prototip olayı üretir ve son seçilen türle çevirir. Cihazda nasıl davranması istendiğini doğrulayın.',
   'Araç ekranlarında (17, 19, 21–29) geri dönüş yalnız kaydırma ile. Mevcut gezinme modeli korunarak ekrana Geri düğmesi eklenmedi; kenar okları ipucu olarak çizildi. İstenirse yeni bir action_id ile eklenebilir.',
   'Night Club / Disko ve "Animasyonu dene" yüz/ışık moduna geçer; bu modlar kapsam dışı olduğundan prototipte yer tutucu gösterilir.'],
 'notes': 'Tüm ekranlar korundu; silinen veya birleştirilen ekran yok (migration_map boş). 62 HTML dosyasının her biri data-screen-id taşır; paketteki 443 action_id (saat 314 + telefon/web 129) aynen bulunur. Telefon ve masaüstü aynı HTML dosyasını kullanır.',
}
w('manifest-return.json', json.dumps(mr, ensure_ascii=False, indent=1) + '\n')
w('animations.json', json.dumps({'format_version': 1, 'timing_tokens': {'press_ms': 100, 'menu_transition_ms': 220, 'menu_exit_ms': 90, 'swipe_settle_ms': '120–220', 'switch_ms': 140},
                                 'rules': ['Tekrarlayan her animasyon ekran terk edilince durur (ui.js: pagehide / visibilitychange ⇒ .paused; JS döngüleri iptal edilir).',
                                           'Animasyonlar işlevi geciktirmez: eylem dokunma bırakıldığı anda tetiklenir, geçiş onu beklemez.', 'Yalnız transform, opacity, renk ve yay uzunluğu canlandırılır; hepsi ESP32 çiziminde doğrudan karşılığı olan değerlerdir.',
                                           'prefers-reduced-motion açıkken tekrarlayan animasyonlar kapatılır, geçişler 1 ms’ye iner.'],
                                 'animations': ANIMS}, ensure_ascii=False, indent=1) + '\n')

# ── galeri ─────────────────────────────────────────────────────────────
def card(s):
    cls = 'th' if s.surface == 'watch' else 'th ph'
    extra = '&state=open' if s.sid == 'web.navigation-drawer' else ''
    return (f'<a class="gc" href="{page_file(s.sid)}"><div class="{cls}"><iframe loading="lazy" tabindex="-1" aria-hidden="true" title="" src="{page_file(s.sid)}?embed=1{extra}"></iframe></div>'
            f'<b>{html.escape(s.title)}</b><code>{s.sid}</code><small>{len(s.states)} durum · {len(s.actions)} kontrol</small></a>')
groups = [('Menü', 'Ana menü ve araç listesi.'), ('Ayarlar', 'Ayar sayfaları. Pil yalnız burada gösterilir.'), ('Wi-Fi', 'Ağ tarama, kayıtlı ağlar ve profil formu.'),
          ('Klavye', 'Beş varyant: ağ adı, şifre, büyük harf, semboller, Türkçe. Üst yay Vazgeç, alt yay Tamam.'), ('Araç kartları', 'Karusel: 13 kart, parmakla birlikte kayar.'),
          ('Araçlar', 'Araç ekranları. Çark, şişe, zar ve ilerleme göstergeleri gerçek animasyonla çalışır.')]
body = ''
for g, d in groups:
    cards = ''.join(card(s) for s in WATCH if s.group == g)
    body += f'<h2>{g}</h2><p>{d}</p><div class="gg">{cards}</div>'
body += '<h2>Telefon ve web paneli</h2><p>Aynı HTML 390 px telefonda ve geniş ekranda çalışır; tarayıcı penceresini genişletince kenar çubuklu masaüstü düzenine geçer.</p><div class="gg">' + ''.join(card(s) for s in PHONE) + '</div>'
w('index.html', f'''<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Maylo Watch · Arayüz Galerisi</title>
<link rel="stylesheet" href="shared/styles.css">
</head>
<body>
<div class="gal">
<h1>Maylo Watch · Arayüz Galerisi</h1>
<p>Menü, araç ve ayar ekranlarının yeniden tasarımı. {len(WATCH)} saat görünümü (468×468, daire) ve {len(PHONE)} telefon/web sayfası. Her kart canlı önizlemedir; dokununca ekran, durum seçicisi ve olay günlüğüyle birlikte açılır.</p>
<p>Robot yüzleri ve yüz ifadesi animasyonları kapsam dışıdır; tasarlanmadı ve değiştirilmedi. Tüm ekran ve kontrol kimlikleri korundu.</p>
<p class="links"><a href="manifest-return.json">manifest-return.json</a> · <a href="animations.json">animations.json</a> · <a href="README.md">README.md</a></p>
{body}
</div>
</body>
</html>
''')
print(f'ok: {len(WATCH)} saat + {len(PHONE)} telefon ekranı, {len(I18N)} metin anahtarı ({len(en)} İngilizce), {len(ANIMS)} animasyon, {len(new_actions) + len(phone.GLOBAL_ACTIONS)} yeni kimlik')
