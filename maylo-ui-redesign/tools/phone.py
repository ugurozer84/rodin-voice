"""Telefon / web paneli sayfaları. Aynı HTML 390 px telefonda ve geniş ekranda çalışır.
Mevcut DOM id değerleri ve action_id kimlikleri korunur."""
import html
from core import *

NAV = [('home', 'Ana sayfa', 'Home', 'home'), ('tools', 'Araçlar', 'Tools', 'grid'), ('performance', 'Performans', 'Performance', 'chart'),
       ('marquee', 'Renkli mesaj', 'Colour message', 'text'), ('clock', 'Saat ve alarm', 'Clock and alarm', 'clock'), None,
       ('connections', 'Bağlantılar', 'Connections', 'bluetooth'), ('wifi', 'Wi-Fi ağları', 'Wi-Fi networks', 'wifi'), ('voice', 'Ses ve konuşma', 'Voice and speech', 'volume'),
       ('appearance', 'Yüz ve görünüm', 'Face and look', 'face'), ('device', 'Cihaz', 'Device', 'watch'), ('companion', 'Bilgisayar', 'Computer', 'monitor'),
       ('bridge', 'Ev bağlantısı', 'Home link', 'link')]
BOTTOM = [('home', 'Ana sayfa', 'Home', 'home'), ('tools', 'Araçlar', 'Tools', 'grid'), ('marquee', 'Mesaj', 'Message', 'text'), ('device', 'Ayarlar', 'Settings', 'sliders')]
GLOBAL_ACTIONS = []

def _g(aid, label, desc):
    if not any(a['action_id'] == aid for a in GLOBAL_ACTIONS):
        GLOBAL_ACTIONS.append({'action_id': aid, 'label': label, 'origin': 'new', 'description': desc})
    return aid

def shell(s, active):
    """Üst bilgi + gezinme + alt gezinme. Bu kontroller mevcut panelde var; pakette action_id verilmediği için web.nav.* kimlikleri eklendi."""
    nav = ''
    for n in NAV:
        if n is None:
            nav += f'<div class="group">{T("Ayarlar", "Settings")}</div>'; continue
        p, tr, en, icon = n
        aid = _g(f'web.nav.{p}', tr, f'Gezinme menüsü: “{tr}” sayfasına gider (mevcut data-page="{p}").')
        nav += f'<button type="button" data-page="{p}" data-action-id="{aid}"{" class=on aria-current=page" if p == active else ""}>{ic(icon)}{T(tr, en)}</button>'
    bn = ''
    for p, tr, en, icon in BOTTOM:
        aid = _g(f'web.bottomnav.{p}', tr, f'Alt gezinme: “{tr}” (mevcut data-page="{p}").')
        bn += f'<button type="button" data-page="{p}" data-action-id="{aid}"{" class=on aria-current=page" if p == active else ""}>{ic(icon)}{T(tr, en)}</button>'
    km, lm = TA('Menüyü aç', 'Open menu')
    mt = _g('web.nav.menu-toggle', 'Menüyü aç', 'Gezinme çekmecesini açar (mevcut #menuToggle).')
    mc = _g('web.nav.menu-close', 'Menüyü kapat', 'Gezinme çekmecesini kapatır (mevcut #closeMenu).')
    head = (f'<header><div class="brand"><button type="button" id="menuToggle" class="iconbtn ghost" data-action-id="{mt}" aria-label="{lm}" data-i18n-aria="{km}">{ic("menu")}</button>'
            f'<div class="brandmark" aria-hidden="true"><i></i><i></i></div><div style="min-width:0"><h1>Maylo <span>Watch</span></h1><small>{T("Sevimli dostun, hep yanında.", "Your friendly buddy, always close.")}</small></div></div>'
            f'<div class="status"><span id="dot" class="{s.dot}"></span><span id="state">{s.state_html}</span></div></header>')
    navh = f'<nav id="nav"><button type="button" class="drawerclose b" id="closeMenu" data-action-id="{mc}">{ic("close")}{T("Menüyü kapat", "Close menu")}</button>{nav}</nav>'
    return head, navh, f'<div class="bottomnav">{bn}</div>'

def pscreen(page, title, states, dot='ok', state_html=None, **kw):
    sid = f'web.{page}'
    def deco(fn):
        @screen(sid, title, states, **kw)
        def _(s):
            s.page = page; s.dot = dot
            s.state_html = state_html or T('Bağlı', 'Connected')
            return fn(s)
        return fn
    return deco

def kit_suffixes(s):
    return [c['action_id'][len(s.sid) + 1:] for c in KIT[s.sid]['controls']]

def pb(s, suffix, label, inner, cls='b', id=None, attrs='', new=None, tag='button'):
    aid = s.act(suffix, label, new)
    i = f' id="{id}"' if id else ''
    return f'<button type="button" class="{cls}"{i} data-action-id="{aid}"{attrs}>{inner}</button>'

def fld(s, id, label_html, typ='text', attrs='', new=None, lab_attrs=''):
    aid = s.act(id, id, new)
    return f'<label for="{id}"{lab_attrs}>{label_html}</label><input id="{id}" type="{typ}" data-action-id="{aid}"{attrs}>'

def sel(s, id, label_html, options, attrs=''):
    aid = s.act(id, id)
    o = ''.join(f'<option value="{v}"{" selected" if d else ""}>{t}</option>' for v, t, d in options)
    return f'<label for="{id}">{label_html}</label><select id="{id}" data-action-id="{aid}"{attrs}>{o}</select>'

def msg(s, variants):
    """#message: yalnız örnek durumlarda dolar. variants = [(states, html, cls)]"""
    allst = ' '.join(v[0] for v in variants)
    inner = ''.join(show_inline(st, h, s.default) for st, h, c in variants)
    cls = ';'.join(f'{st}:{c}' for st, h, c in variants if c)
    hidden = '' if s.default in allst.split() else ' hidden'
    return f'<div id="message" role="status" aria-live="polite" data-show="{allst}" data-class-in="{cls}"{hidden}>{inner}</div>'

def tile(s, suffix, label, icon, tone, t, d, attrs):
    aid = s.act(suffix, label)
    return f'<button type="button" class="tile" data-action-id="{aid}" {attrs}><span class="icon {tone}">{ic(icon)}</span><strong>{t}</strong><span>{d}</span></button>'

# ── web.home ────────────────────────────────────────────────────────────
@pscreen('home', 'Merhaba, ben Maylo.',
         [('connected', 'Bağlı'), ('connecting', 'Bağlanıyor'), ('disconnected', 'Bağlı değil'), ('long', 'Uzun konuşma'), ('note-draft', 'Telefon notu: taslak açıldı'), ('note-error', 'Telefon notu: açılamadı')],
         group='Telefon', notes='Bağlantı: bağlı / bağlanıyor / bağlı değil. Mikrofon durumu nötr bir düğmedir; üst bilgide artık "Mikrofon kapalı" kırmızı nokta ile gösterilmez. '
         'Telefon notu Samsung Notes’a taslak aktarımıdır: mesaj "taslak açıldı" der, kalıcı kayıt doğrulanmadan "kaydedildi" denmez.')
def _(s):
    S = lambda st, i: show(st, i, s.default); SI = lambda st, i: show_inline(st, i, s.default)
    s.dot = 'ok'
    s.state_html = (SI('connected long note-draft note-error', T('Bağlı', 'Connected')) + SI('connecting', T('Bağlanıyor', 'Connecting')) + SI('disconnected', T('Bağlantı yok', 'No connection')))
    conn = (SI('connected long note-error', f'<span class="pill ok" >{ic("wifi")} {dyn("wifi_ssid", "Örnek Ev Ağı")}</span>') + SI('note-draft', f'<span class="pill ok">{ic("bluetooth")} Bluetooth</span>')
            + SI('connecting', f'<span class="pill warn">{T("Bağlantı bekleniyor", "Waiting for connection")}</span>') + SI('disconnected', f'<span class="pill mutedp">{T("Wi-Fi bağlı değil", "Wi-Fi not connected")}</span>'))
    bat = SI('connected long note-draft note-error', f'{ic("battery")} {T("Pil", "Battery")} ~%{dyn("battery_percent", "74")}') + SI('connecting disconnected', T('Pil ölçülüyor', 'Measuring battery'))
    conv = (SI('connected connecting disconnected note-draft note-error', T('Konuşma bekleniyor.', 'Waiting for a conversation.'))
            + SI('long', T('Sen: Yarın hava nasıl olacak?\nMaylo: Örnek yanıt — yarın parçalı bulutlu, öğleden sonra hafif rüzgâr bekleniyor. Dışarı çıkacaksan ince bir ceket yeterli olur. İstersen sabah sekizde sana hatırlatayım; alarmı Saat ve alarm sayfasından da kurabilirsin.',
                           'You: What will the weather be like tomorrow?\nMaylo: Sample reply — partly cloudy tomorrow with a light breeze in the afternoon. A thin jacket is enough if you go out. I can remind you at eight; you can also set the alarm on the Clock page.')))
    return (msg(s, [('note-draft', T('Samsung Notes taslağı açıldı. Kalıcı kaydı Samsung Notes içinde tamamla.', 'Samsung Notes draft opened. Finish saving inside Samsung Notes.'), ''),
                    ('note-error', T('Samsung Notes açılamadı; not kaydedilmedi.', 'Samsung Notes could not be opened; the note was not saved.'), 'err'),
                    ('disconnected', T('Maylo’ya ulaşılamıyor. Bağlantılar sayfasından yeniden bağlan.', 'Cannot reach Maylo. Reconnect from the Connections page.'), 'err')])
        + f'<section id="home" class="on"><div class="hero card"><div class="mark" aria-hidden="true"><i></i><i></i></div><div><h2>{T("Merhaba, ben Maylo.", "Hi, I’m Maylo.")}</h2>'
          f'<p>{T("Mavi tuşa basılı tutarak konuş. Sarıya çift basarak araçları aç. Sunumda tuşlar ileri / geri çalışır.", "Hold the blue button to talk. Double-press yellow for tools. In slides the buttons go forward / back.")}</p>'
          f'<div class="pills"><span id="connectionPill" style="display:contents">{conn}</span><span class="pill" id="batteryPill">{bat}</span></div></div></div>'
        + '<div class="row">' + pb(s, 'wake', 'Yüze dön', f'{ic("face")}{T("Yüze dön", "Back to face")}', 'b primary', 'wake')
        + pb(s, 'mute', 'Mikrofonu aç / kapat', f'{ic("mic-off")}{T("Mikrofonu aç", "Turn mic on")}', 'b', 'mute', ' aria-pressed="false" data-toggle') + '</div>'
        + '<div class="grid" style="margin-top:14px">'
        + tile(s, 'control-2', 'Birlikte ne yapalım?', 'sparkle', '', T('Birlikte ne yapalım?', 'What shall we do?'), T('Tüm araçlar ve eğlenceli modlar', 'All tools and fun modes'), 'data-page="tools"')
        + tile(s, 'control-3', 'Bir şey söyle', 'text', 'plum', T('Bir şey söyle', 'Say something'), T('Ekranımda kocaman renkli kelimeler', 'Huge colourful words on my screen'), 'data-page="marquee"')
        + f'</div><div class="card" style="margin-top:14px"><h3>{T("Son konuşma", "Last conversation")}</h3><div id="conversation" class="sub" style="white-space:pre-wrap;margin:0" data-dyn="conversation">{conv}</div></div></section>')

# ── web.tools ───────────────────────────────────────────────────────────
@pscreen('tools', 'Bir mod seç.', [('default', 'Bağlı'), ('opened', 'İşlem: Maylo’da açıldı'), ('busy', 'İşlem: meşgul / hata')], group='Telefon',
         notes='13 karo; ikonlar SVG. data-ui karoları yalnız olay üretir, data-page karoları sayfa değiştirir (mevcut davranış).')
def _(s):
    t = [('clock', 'sun', 'Masaüstü saat', 'Desk clock', 'Saati cihazda göster', 'Show the clock on the device', 'data-ui="clock"'),
         ('present', 'sky', 'Sunum kumandası', 'Slide remote', 'Slaytlarını kontrol et', 'Control your slides', 'data-ui="presentation"'),
         ('mic', 'coral', 'Toplantı', 'Meeting', 'Sessiz kayıt ve toplantı notu', 'Silent recording and meeting notes', 'data-ui="meeting"'),
         ('disco', 'plum', 'Disko', 'Disco', 'Müziğe tepki veren renkli ışıklar', 'Colourful lights that react to music', 'data-page="nightclub"'),
         ('wheel', 'mint', 'Evet / Hayır', 'Yes / No', 'Kararı çarka bırak', 'Let the wheel decide', 'data-ui="decision"'),
         ('truth', 'plum', 'Doğruluk / Cesaret', 'Truth / Dare', 'İnternetsiz eğlenceli sorular', 'Fun questions, no internet needed', 'data-ui="truth"'),
         ('bell', 'sun', 'Alarm', 'Alarm', 'Uyanma saati, tekrar ve erteleme', 'Wake-up time, repeat and snooze', 'data-page="clock"'),
         ('headphones', 'plum', 'Gece dinle', 'Night listening', 'Podcast, radyo ve uyku zamanlayıcısı', 'Podcast, radio and sleep timer', 'data-page="podcast"'),
         ('chat', 'sun', 'Claude ve hesaplar', 'Claude and accounts', 'Son yanıt, sesli giriş ve kullanım görünümü', 'Last reply, voice input and usage view', 'data-page="companion"'),
         ('face', 'plum', 'Yüz ifadeleri', 'Face expressions', 'Maylo’nun duygularını dene', 'Try Maylo’s emotions', 'data-page="appearance"'),
         ('chart', 'mint', 'Performans', 'Performance', 'Süre, ritim ve özel oturum grafikleri', 'Time, rhythm and private session graphs', 'data-page="performance"'),
         ('dice', 'sun', 'Zar', 'Dice', 'Dokun veya Watch’ı salla', 'Tap or shake the Watch', 'data-ui="dice"'),
         ('level', 'mint', 'Denge ölçer', 'Level', 'Yüzeyin eğimini gör', 'See the tilt of a surface', 'data-ui="level"')]
    tiles = ''.join(tile(s, f'control-{i}', x[2], x[0], x[1], T(x[2], x[3]), T(x[4], x[5]), x[6]) for i, x in enumerate(t))
    return (msg(s, [('opened', T('Maylo ekranında açıldı.', 'Opened on Maylo’s screen.'), 'ok'), ('busy', T('Maylo şu an meşgul; önce çalan yayını veya kaydı bitir.', 'Maylo is busy; finish the stream or recording first.'), 'err')])
        + f'<section id="tools" class="on"><div class="pagehead"><h2>{T("Bir mod seç.", "Pick a mode.")}</h2><p>{T("Maylo’da da sağa–sola kaydırarak aynı araçlara gidebilirsin.", "On Maylo you can swipe left–right to reach the same tools.")}</p></div><div class="grid">{tiles}</div></section>')

# ── web.marquee ─────────────────────────────────────────────────────────
@pscreen('marquee', 'Kelimelerin parlasın.',
         [('empty', 'Boş'), ('filled', 'Dolu'), ('showing', 'Gösteriliyor'), ('paused', 'Duraklatıldı'), ('long', 'Uzun metin'), ('scroll', 'Kayan yazı seçenekleri'), ('error', 'Hata: boş mesaj')],
         group='Telefon', notes='Form: boş / dolu / hatalı / uzun metin. Önizleme kelimeleri seçilen sürede sırayla gösterir; sayfa gizlenince durur. Süre ve hız değerleri dinamik.')
def _(s):
    S = lambda st, i: show(st, i, s.default); SI = lambda st, i: show_inline(st, i, s.default)
    kp, lp = TA('Bugün çok güzel bir gün!', 'What a lovely day!')
    aid = s.act('marqueeText', 'Mesaj metni')
    st = (SI('empty filled long scroll error', T('Mesaj kapalı.', 'Message is off.')) + SI('showing', f'<span class="c-mint">{T("Maylo’da gösteriliyor.", "Showing on Maylo.")}</span>') + SI('paused', T('Duraklatıldı.', 'Paused.')))
    return (f'<section id="marquee" class="on"><div class="pagehead"><h2>{T("Kelimelerin parlasın.", "Let your words shine.")}</h2><p>{T("Her kelimeyi kocaman, rengarenk ve okunacak kadar uzun göster.", "Show each word huge, colourful and long enough to read.")}</p></div><div class="two">'
        f'<div class="card"><label for="marqueeText">{T("Mesajın", "Your message")}</label><textarea id="marqueeText" maxlength="800" placeholder="{lp}" data-i18n-ph="{kp}" data-action-id="{aid}" data-class-in="error:err" '
        f'data-values=\'{{"filled":"Bugün çok güzel bir gün!","showing":"Bugün çok güzel bir gün!","paused":"Bugün çok güzel bir gün!","scroll":"Bugün çok güzel bir gün!","long":"Örnek uzun mesaj: Yarınki buluşma saat dörtte, kütüphanenin önünde. Yanına defterini ve en sevdiğin kalemi almayı unutma; sonra birlikte dondurma yemeğe gideriz."}}\'></textarea>'
        + S('error', f'<p class="errmsg">{T("Önce bir mesaj yaz.", "Write a message first.")}</p>')
        + sel(s, 'messageMode', T('Gösterim', 'Display'), [('words', 'Tek tek renkli kelimeler', s.default != 'scroll'), ('scroll', 'Kayan yazı', False)], ' data-mode')
        + f'<div id="wordOptions" data-show="empty filled showing paused long error">'
        + fld(s, 'wordDuration', f'{T("Kelime süresi", "Word duration")} · <span id="wordDurationValue" class="num" data-dyn="word_duration">750</span> ms', 'range', ' min="350" max="2000" step="50" value="750" data-output="wordDurationValue"')
        + f'<p class="sub">{T("Uzun kelimelerde ve noktalama işaretlerinde biraz daha bekler.", "Waits a little longer on long words and punctuation.")}</p></div>'
        + f'<div id="scrollOptions" data-show="scroll" hidden><div class="row"><div>'
        + sel(s, 'marqueeSize', T('Yazı boyutu', 'Text size'), [('medium', 'Orta', False), ('large', 'Büyük', True), ('huge', 'Çok büyük', False)]) + '</div><div>'
        + sel(s, 'marqueeColor', T('Renk', 'Colour'), [('white', 'Beyaz', True), ('amber', 'Kehribar', False), ('cyan', 'Turkuaz', False)]) + '</div></div>'
        + fld(s, 'marqueeSpeed', f'{T("Kayma hızı", "Scroll speed")} · <span id="marqueeSpeedValue" class="num" data-dyn="marquee_speed">85</span>', 'range', ' min="20" max="180" value="85" data-output="marqueeSpeedValue"') + '</div>'
        + '<div class="row">' + pb(s, 'sendMarquee', 'Ekrana gönder', f'{ic("send")}{T("Ekrana gönder", "Send to screen")}', 'b primary', 'sendMarquee')
        + pb(s, 'pauseMarquee', 'Duraklat', SI('empty filled showing long scroll error', f'{ic("pause")}{T("Duraklat", "Pause")}') + SI('paused', f'{ic("play")}{T("Devam et", "Resume")}'), 'b', 'pauseMarquee', ' data-disabled-in="empty filled long scroll error"') + '</div>'
        + '<div class="row" style="margin-top:10px">' + pb(s, 'stopMarquee', 'Kapat ve yüze dön', f'{ic("face")}{T("Kapat ve yüze dön", "Close and back to face")}', 'b wide', 'stopMarquee') + '</div>'
        + f'<p class="sub" id="marqueeState">{st}</p></div>'
        + f'<div class="card"><h3>{T("Önizleme", "Preview")}</h3><div class="wordpreview" id="wordPreview" style="margin-top:0">{T("Merhaba!", "Hello!")}</div><p class="sub">{T("Önizleme telefondadır; Maylo’da renkler ve boyut cihaza göre uyarlanır.", "Preview is on the phone; Maylo adapts colours and size to the device.")}</p></div></div></section>')

# ── web.nightclub ───────────────────────────────────────────────────────
@pscreen('nightclub', 'Biraz dans edelim.', [('off', 'Kapalı'), ('starting', 'Açılıyor'), ('on', 'Açık'), ('busy', 'Hata: meşgul')], group='Telefon',
         notes='İşlem: bekliyor / çalışıyor / açık / hatalı. Disko ışık deseni ve yüz bu kapsamda tasarlanmadı; yalnız kumanda sayfası.')
def _(s):
    SI = lambda st, i: show_inline(st, i, s.default)
    st = (SI('off', T('Mod kapalı.', 'Mode is off.')) + SI('starting', f'<span class="c-sun">{T("Açılıyor…", "Starting…")}</span>') + SI('on', f'<span class="c-mint">{T("Disko açık.", "Disco is on.")}</span>')
          + SI('busy', f'<span class="c-coral">{T("Açılamadı: Maylo şu an kayıtta veya yayında.", "Could not start: Maylo is recording or streaming.")}</span>'))
    return (f'<section id="nightclub" class="on"><div class="pagehead"><h2>{T("Biraz dans edelim.", "Let’s dance a little.")}</h2><p>{T("Telefonunda müziği aç; Maylo’nun dış ışıkları ritme katılsın.", "Play music on your phone; Maylo’s outer lights join the rhythm.")}</p></div>'
        f'<div class="card"><div class="disco" data-class-in="on:on">{ic("disco")}</div><div class="row">'
        + pb(s, 'startNightclub', 'Diskoyu aç', T('Diskoyu aç', 'Start disco'), 'b primary', 'startNightclub', ' data-disabled-in="starting on"')
        + pb(s, 'stopNightclub', 'Diskoyu kapat', T('Diskoyu kapat', 'Stop disco'), 'b', 'stopNightclub', ' data-disabled-in="off busy"')
        + f'</div><p id="nightclubState" class="sub">{st}</p><p class="sub">{T("Mikrofon bu modda yalnız cihazın içinde ses analizi yapar. Konuşma buluta gitmez. Cihazın bir tuşuna basınca veya ekrana dokununca çıkar; mikrofon önceki durumuna döner.", "In this mode the mic only analyses sound on the device. Speech is not sent to the cloud. Press a button or touch the screen to leave; the mic returns to its previous state.")}</p></div></section>')

# ── web.clock ───────────────────────────────────────────────────────────
@pscreen('clock', 'Güzel bir sabaha.', [('alarm-on', 'Alarm açık'), ('alarm-off', 'Alarm kapalı'), ('ringing', 'Alarm çalıyor'), ('saving', 'Kaydediliyor'), ('error', 'Hata: gün seçilmedi'), ('unknown', 'Saat bilinmiyor')],
         group='Telefon', notes='Saat ve tarih dinamik. Gün düğmeleri 48 px. Alarm çalarken Ertele / Kapat öne çıkar.')
def _(s):
    S = lambda st, i: show(st, i, s.default); SI = lambda st, i: show_inline(st, i, s.default)
    days = ''.join(f'<button type="button" class="day" data-action-id="{s.act(f"control-{i + 3}", d)}" aria-pressed="{"true" if 1 <= i <= 5 else "false"}" data-toggle data-off-in="error">{T(d, e)}</button>'
                   for i, (d, e) in enumerate([('Paz', 'Sun'), ('Pzt', 'Mon'), ('Sal', 'Tue'), ('Çar', 'Wed'), ('Per', 'Thu'), ('Cum', 'Fri'), ('Cmt', 'Sat')]))
    a_en = s.act('alarmEnabled', 'Alarm açık'); a_nd = s.act('nightDim', 'Gece ekranı kıs')
    return (msg(s, [('ringing', T('Alarm çalıyor.', 'The alarm is ringing.'), ''), ('error', T('En az bir gün seç.', 'Pick at least one day.'), 'err')])
        + f'<section id="clock" class="on"><div class="pagehead"><h2>{T("Güzel bir sabaha.", "To a good morning.")}</h2><p>{T("Cihaz açıkken alarm internetsiz de çalışır. Saat İstanbul saatidir.", "The alarm works offline while the device is on. Time is Istanbul time.")}</p></div><div class="two">'
        f'<div class="card"><div class="clock num" id="clockPreview" data-dyn="local_time">' + SI('alarm-on alarm-off ringing saving error', '09:41') + SI('unknown', '--:--') + '</div>'
        f'<p class="sub" id="clockDate" data-dyn="date">' + SI('alarm-on alarm-off ringing saving error', '28 Kasım 2026 Cumartesi') + SI('unknown', T('Saat bekleniyor', 'Waiting for the time')) + '</p><div class="row">'
        + pb(s, 'control-0', 'Saati Maylo’da göster', f'{ic("clock")}{T("Saati Maylo’da göster", "Show clock on Maylo")}', 'b', None, ' data-ui="clock"') + '</div>'
        + S('ringing', '<div class="row">' + '</div>')
        + '</div>'
        f'<div class="card"><div class="switchrow"><h3 style="margin:0">{T("Uyanma alarmı", "Wake-up alarm")}</h3><label class="inline" style="margin:0"><input type="checkbox" id="alarmEnabled" data-action-id="{a_en}" checked data-unchecked-in="alarm-off">{T("Açık", "On")}</label></div>'
        + fld(s, 'alarmTime', T('Saat', 'Time'), 'time', ' value="07:30"')
        + f'<label id="alarmDaysLabel">{T("Tekrar günleri", "Repeat days")}</label><div class="days" id="alarmDays" role="group" aria-labelledby="alarmDaysLabel">{days}</div>'
        + '<div class="row" style="margin-top:10px">' + pb(s, 'allDays', 'Her gün', T('Her gün', 'Every day'), 'b', 'allDays') + pb(s, 'weekDays', 'Hafta içi', T('Hafta içi', 'Weekdays'), 'b', 'weekDays') + '</div>'
        + fld(s, 'alarmSnooze', T('Erteleme · dakika', 'Snooze · minutes'), 'number', ' min="1" max="30" value="5" inputmode="numeric"')
        + f'<label class="inline"><input type="checkbox" id="nightDim" data-action-id="{a_nd}" checked>{T("Gece masaüstü ekranını kıs", "Dim the desk screen at night")}</label>'
        + '<div class="row">' + pb(s, 'saveAlarm', 'Alarmı kaydet', SI('alarm-on alarm-off ringing error unknown', T('Alarmı kaydet', 'Save alarm')) + SI('saving', T('Kaydediliyor…', 'Saving…')), 'b primary', 'saveAlarm', ' data-disabled-in="saving"')
        + pb(s, 'testAlarm', 'Alarmı dene', T('Alarmı dene', 'Test alarm'), 'b', 'testAlarm', ' data-disabled-in="ringing saving"') + '</div>'
        + '<div class="row" style="margin-top:10px">' + pb(s, 'snoozeAlarm', 'Ertele', T('Ertele', 'Snooze'), 'b', 'snoozeAlarm', ' data-disabled-in="alarm-on alarm-off saving error unknown"')
        + pb(s, 'stopAlarm', 'Alarmı kapat', T('Alarmı kapat', 'Dismiss alarm'), 'b', 'stopAlarm', ' data-class-in="ringing:primary" data-disabled-in="alarm-on alarm-off saving error unknown"') + '</div>'
        + f'<p class="sub">{T("Kapalı cihazı açma veya pil/şarj ayarlarını değiştirmez.", "Does not power on a switched-off device or change battery/charging settings.")}</p></div></div></section>').replace('<div data-show="ringing" hidden><div class="row"></div></div>', '')

# ── web.podcast ─────────────────────────────────────────────────────────
@pscreen('podcast', 'Geceye eşlik etsin.', [('empty', 'Boş'), ('filled', 'Dolu'), ('preparing', 'Hazırlanıyor'), ('playing', 'Çalıyor'), ('paused', 'Duraklatıldı'), ('error-url', 'Hata: adres'), ('error-stream', 'Hata: yayın')],
         group='Telefon', notes='Form boş / dolu / hatalı; işlem hazırlanıyor / çalıyor / duraklatıldı / hata. Örnek adres kurgu (example).')
def _(s):
    S = lambda st, i: show(st, i, s.default); SI = lambda st, i: show_inline(st, i, s.default)
    st = (SI('empty filled', T('Yayın kapalı.', 'Stream is off.')) + SI('preparing', f'<span class="c-sun">{T("Yayın hazırlanıyor…", "Preparing the stream…")}</span>')
          + SI('playing', f'<span class="c-mint">{T("Çalıyor", "Playing")} · <span class="num" data-dyn="seconds">12:04</span> · <span data-dyn="sleep_minutes">18</span> {T("dk sonra duracak", "min until stop")}</span>')
          + SI('paused', T('Duraklatıldı.', 'Paused.')) + SI('error-url', f'<span class="c-coral">{T("Doğrudan MP3 veya podcast RSS adresi gerekli.", "A direct MP3 or podcast RSS address is needed.")}</span>')
          + SI('error-stream', f'<span class="c-coral">{T("Yayına erişilemedi.", "Could not reach the stream.")}</span>'))
    return (msg(s, [('filled', T('İngilizce podcast örneği seçildi. Çalmak için Maylo’da çal düğmesine bas.', 'English podcast example selected. Press Play on Maylo to start.'), '')])
        + f'<section id="podcast" class="on"><div class="pagehead"><h2>{T("Geceye eşlik etsin.", "Company for the night.")}</h2><p>{T("MP3 yayınını veya bir podcast’in RSS adresini ekle. Sesi doğrudan Maylo çalar; Mac açık olmak zorunda değil.", "Add an MP3 stream or a podcast RSS address. Maylo plays it directly; your Mac does not need to be on.")}</p></div><div class="two">'
        '<div class="card"><div class="row" style="margin-top:0">' + pb(s, 'podcastExample', 'Örnek podcast', 'BBC: In Our Time · İngilizce', 'b', 'podcastExample') + '</div>'
        + fld(s, 'podcastTitle', T('Yayın adı', 'Stream name'), 'text', ' maxlength="48" value="Podcast / radyo"')
        + fld(s, 'podcastUrl', T('Doğrudan MP3 veya RSS adresi', 'Direct MP3 or RSS address'), 'url', ' maxlength="768" placeholder="https://…/podcast.rss" data-class-in="error-url:err" '
              'data-values=\'{"filled":"https://ornek.example/podcast.rss","preparing":"https://ornek.example/podcast.rss","playing":"https://ornek.example/podcast.rss","paused":"https://ornek.example/podcast.rss","error-stream":"https://ornek.example/podcast.rss","error-url":"ornek adres"}\'')
        + S('error-url', f'<p class="errmsg">{T("Adres https:// ile başlamalı ve MP3 ya da RSS olmalı.", "The address must start with https:// and be MP3 or RSS.")}</p>')
        + sel(s, 'podcastSleep', T('Uyku zamanlayıcısı', 'Sleep timer'), [('15', '15 dakika', False), ('30', '30 dakika', True), ('45', '45 dakika', False), ('60', '1 saat', False), ('90', '90 dakika', False), ('0', 'Ben durdurana kadar', False)])
        + '<div class="row">' + pb(s, 'playPodcast', 'Maylo’da çal', f'{ic("play")}{T("Maylo’da çal", "Play on Maylo")}', 'b primary', 'playPodcast', ' data-disabled-in="preparing"')
        + pb(s, 'pausePodcast', 'Duraklat', SI('empty filled preparing playing error-url error-stream', f'{ic("pause")}{T("Duraklat", "Pause")}') + SI('paused', f'{ic("play")}{T("Devam et", "Resume")}'), 'b', 'pausePodcast', ' data-disabled-in="empty filled preparing error-url error-stream"')
        + pb(s, 'stopPodcast', 'Durdur', f'{ic("stop")}{T("Durdur", "Stop")}', 'b', 'stopPodcast', ' data-disabled-in="empty filled error-url error-stream"') + '</div>'
        + f'<p id="podcastState" class="sub">{st}</p><p class="sub">{T("Podcast açıkken ses buluta gönderilmez. Konuşmaya dönmek için yayını durdur. AAC, Spotify ve YouTube bağlantıları doğrudan MP3 yayını değildir.", "No audio is sent to the cloud while a podcast plays. Stop the stream to talk again. AAC, Spotify and YouTube links are not direct MP3 streams.")}</p></div>'
        + f'<div class="card"><h3>{T("YouTube · telefonda dinle", "YouTube · listen on phone")}</h3><p class="sub" style="margin-top:0">{T("YouTube’un resmi sayfasında oynar; bu ses Maylo’nun hoparlöründen çıkmaz. Telefonunda gece dinlemek için kullanabilirsin.", "Plays on YouTube’s own page; this audio does not come from Maylo’s speaker. Use it for night listening on your phone.")}</p>'
        + fld(s, 'youtubeUrl', T('Video veya çalma listesi bağlantısı', 'Video or playlist link'), 'url', ' placeholder="https://www.youtube.com/watch?v=…"')
        + '<div class="row">' + pb(s, 'openYoutube', 'YouTube’da aç', T('YouTube’da aç', 'Open on YouTube'), 'b', 'openYoutube') + '</div></div></div></section>')

# ── web.connections ─────────────────────────────────────────────────────
@pscreen('connections', 'Her zaman yakınında.', [('wifi-panel', 'Wi-Fi paneli (bağlı)'), ('bt-connecting', 'Bluetooth: bağlanıyor'), ('bt-connected', 'Bluetooth: bağlı'), ('disconnected', 'Bağlı değil'), ('native', 'Telefon uygulaması'), ('error', 'Hata: adres')],
         group='Telefon', notes='Bağlantı: bağlı / bağlanıyor / bağlı değil. Gerçek Bluetooth veya ağ bağlantısı kurulmaz; düğmeler yalnız olay üretir.')
def _(s):
    S = lambda st, i: show(st, i, s.default); SI = lambda st, i: show_inline(st, i, s.default)
    s.state_html = SI('wifi-panel bt-connected native', T('Bağlı', 'Connected')) + SI('bt-connecting', T('Bağlanıyor', 'Connecting')) + SI('disconnected error', T('Bağlantı yok', 'No connection'))
    tr = (SI('wifi-panel', f'<span class="pill ok">{ic("wifi")} {T("Wi-Fi paneli", "Wi-Fi panel")}</span>') + SI('bt-connecting', f'<span class="pill warn">{T("Kayıtlı Maylo’ya bağlanılıyor…", "Connecting to saved Maylo…")}</span>')
          + SI('bt-connected', f'<span class="pill ok">{ic("bluetooth")} {T("Bluetooth · güvenli bağlantı", "Bluetooth · secure link")}</span>') + SI('disconnected error', f'<span class="pill mutedp">{T("Bağlantı yok", "No connection")}</span>')
          + SI('native', f'<span class="pill ok">{T("Telefon uygulaması", "Phone app")}</span>'))
    return (f'<section id="connections" class="on"><div class="pagehead"><h2>{T("Her zaman yakınında.", "Always close by.")}</h2><p>{T("IP adresi yerine sabit adrese veya Bluetooth’a bağlan.", "Connect by a fixed address or Bluetooth instead of an IP address.")}</p></div><div class="two">'
        f'<div class="card"><h3>Bluetooth</h3><p class="sub" style="margin-top:0">{T("Maylo’da Ayarlar → Bluetooth → Yeni cihaz eşleştir yolunu aç. Sonra cihazı seçip ekrandaki kodla eşleş.", "On Maylo open Settings → Bluetooth → Pair new device. Then pick the device and pair with the code on screen.")}</p><div class="row">'
        + pb(s, 'connectBluetooth', 'Bluetooth ile bağlan', f'{ic("bluetooth")}{T("Bluetooth ile bağlan", "Connect with Bluetooth")}', 'b primary', 'connectBluetooth', ' data-disabled-in="bt-connecting" data-hide-in="bt-connected"')
        + pb(s, 'disconnectBluetooth', 'Bağlantıyı kes', T('Bağlantıyı kes', 'Disconnect'), 'b', 'disconnectBluetooth', ' data-show="bt-connected" hidden')
        + f'</div><p id="transportState" class="sub">{tr}</p><p class="sub" id="bluetoothHelp">{T("Mac’te Chrome ile localhost:8871 üzerinden Bluetooth kullanılabilir. Android uygulaması aynı paneli doğrudan Bluetooth ile yönetir.", "On a Mac, Bluetooth works in Chrome via localhost:8871. The Android app drives the same panel directly over Bluetooth.")}</p></div>'
        f'<div class="card"><h3>{T("Aynı Wi-Fi ağından", "From the same Wi-Fi")}</h3><p class="metric" style="font-size:20px">maylo-watch.local</p><p class="sub">{T("Kurulum ağı", "Setup network")}: <strong>MayloWatch-Setup</strong><br>{T("Kurulum adresi", "Setup address")}: <strong>192.168.4.1</strong></p>'
        f'<div id="nativeNetwork" data-show="native error" hidden>' + fld(s, 'deviceHost', T('Cihaz adresi', 'Device address'), 'text', ' value="maylo-watch.local" data-class-in="error:err"')
        + S('error', f'<p class="errmsg">{T("Bu adreste Maylo bulunamadı.", "No Maylo found at this address.")}</p>')
        + '<div class="row">' + pb(s, 'connectWifi', 'Wi-Fi ile bağlan', f'{ic("wifi")}{T("Wi-Fi ile bağlan", "Connect with Wi-Fi")}', 'b', 'connectWifi') + '</div></div></div></div></section>')

# ── web.wifi ────────────────────────────────────────────────────────────
@pscreen('wifi', 'Gittiğin yere gelsin.', [('filled', 'Dolu'), ('empty', 'Boş'), ('scanning', 'Taranıyor'), ('found', 'Ağlar bulundu'), ('saving', 'Kaydediliyor'), ('error', 'Hata: kısa parola')],
         group='Telefon', notes='Üç profil. Parolalar asla gösterilmez; kayıtlı parola yer tutucu ile belirtilir. Örnek ağ adları kurgu.')
def _(s):
    S = lambda st, i: show(st, i, s.default); SI = lambda st, i: show_inline(st, i, s.default)
    prof = ''
    names = ['Örnek Ev Ağı', 'Telefon Hotspot', '']
    for i in range(3):
        kp, lp = TA('Kayıtlı parola korunur' if i < 2 else 'Parola', 'Saved password is kept' if i < 2 else 'Password')
        vals = '' if not names[i] else f' data-values=\'{{"filled":"{names[i]}","scanning":"{names[i]}","found":"{names[i]}","saving":"{names[i]}","error":"{names[i]}"}}\''
        prof += (f'<div class="profile"><h3 style="margin:16px 0 0">{T("Profil", "Profile")} {i + 1}</h3>'
                 + fld(s, f'ssid{i}', T('Ağ adı', 'Network name'), 'text', f' maxlength="32" autocomplete="off"{vals}')
                 + fld(s, f'pass{i}', T('Parola', 'Password'), 'password', f' maxlength="63" autocomplete="off" placeholder="{lp}" data-i18n-ph="{kp}"' + (' data-class-in="error:err"' if i == 0 else ''))
                 + (S('error', f'<p class="errmsg">{T("Şifre en az 8 karakter olmalı.", "Password needs at least 8 characters.")}</p>') if i == 0 else '') + '</div>')
    nets = ''.join(f'<span class="pill">{ic("wifi")} {n}</span>' for n in ['Örnek Ev Ağı', 'Örnek Ofis', 'Misafir Ağı'])
    return (f'<section id="wifi" class="on"><div class="pagehead"><h2>{T("Gittiğin yere gelsin.", "Take it where you go.")}</h2><p>{T("Üç ağ kaydet. Ev veya telefon ağı görünürse Maylo bağlanmayı dener.", "Save three networks. Maylo tries to join when home or phone hotspot is in range.")}</p></div>'
        '<div class="card"><div class="row" style="margin-top:0">'
        + pb(s, 'scanWifi', 'Yakındaki ağları bul', SI('filled empty found saving error', f'{ic("search")}{T("Yakındaki ağları bul", "Find nearby networks")}') + SI('scanning', T('Taranıyor…', 'Scanning…')), 'b', 'scanWifi', ' data-disabled-in="scanning"')
        + pb(s, 'saveWifi', 'Ağları kaydet', SI('filled empty scanning found error', T('Ağları kaydet', 'Save networks')) + SI('saving', T('Kaydediliyor…', 'Saving…')), 'b primary', 'saveWifi', ' data-disabled-in="saving"')
        + f'</div><p id="scanNames" class="sub" data-dyn="network_names">' + SI('found', f'<span class="netlist">{nets}</span>') + SI('scanning', T('Yakındaki ağlar aranıyor…', 'Looking for nearby networks…')) + '</p>'
        + f'<div id="profiles">{prof}</div><p class="sub">{T("Parolayı boş bırakırsan kayıtlı parola korunur.", "Leave the password empty to keep the saved one.")}</p></div></section>')

# ── web.voice ───────────────────────────────────────────────────────────
@pscreen('voice', 'Sesim ve konuşmam.', [('key-saved', 'Anahtar kayıtlı'), ('key-missing', 'Anahtar yok'), ('testing', 'Hoparlör deneniyor'), ('saving', 'Kaydediliyor'), ('error', 'Hata: model adı')],
         group='Telefon', notes='API anahtarı alanı hiçbir zaman değer göstermez; örnek anahtar eklenmedi. Ses yüzdesi dinamik.')
def _(s):
    S = lambda st, i: show(st, i, s.default); SI = lambda st, i: show_inline(st, i, s.default)
    kp, lp = TA('Kayıtlı anahtarı değiştirmek için', 'To replace the saved key')
    ks = (SI('key-saved testing saving error', T('API anahtarı cihazda kayıtlı.', 'API key is stored on the device.')) + SI('key-missing', f'<span class="c-sun">{T("Henüz API anahtarı yok.", "No API key yet.")}</span>'))
    voices = [(v, v, v == 'Sulafat') for v in ['Aoede', 'Sulafat', 'Leda', 'Achird', 'Kore', 'Puck', 'Charon', 'Zephyr']]
    return (f'<section id="voice" class="on"><div class="pagehead"><h2>{T("Sesim ve konuşmam.", "My voice and speech.")}</h2><p>{T("Ses seviyesini güvenli sınırlayıcı korunarak ayarla.", "Adjust the volume while the safety limiter stays on.")}</p></div><div class="card">'
        + fld(s, 'volume', f'{T("Ses", "Volume")} · <span id="volValue" class="num" data-dyn="volume_percent">76</span>%', 'range', ' min="0" max="255" value="194" data-output="volValue" data-output-scale="255"')
        + sel(s, 'voiceName', T('Ses', 'Voice'), voices)
        + fld(s, 'model', T('Konuşma modeli', 'Speech model'), 'text', ' placeholder="gemini-3.8-live" data-class-in="error:err" data-values=\'{"error":"bilinmeyen model"}\'')
        + S('error', f'<p class="errmsg">{T("Model adı tanınmadı.", "Model name not recognised.")}</p>')
        + fld(s, 'apiKey', T('Gemini API anahtarı · isteğe bağlı', 'Gemini API key · optional'), 'password', f' autocomplete="off" placeholder="{lp}" data-i18n-ph="{kp}"')
        + f'<p id="keyState" class="sub">{ks}</p><div class="row">'
        + pb(s, 'saveVoice', 'Kaydet', SI('key-saved key-missing testing error', T('Kaydet', 'Save')) + SI('saving', T('Kaydediliyor…', 'Saving…')), 'b primary', 'saveVoice', ' data-disabled-in="saving"')
        + pb(s, 'testVoice', 'Hoparlörü dene', SI('key-saved key-missing saving error', f'{ic("volume")}{T("Hoparlörü dene", "Test speaker")}') + SI('testing', T('Kısa ses çalınıyor…', 'Playing a short tone…')), 'b', 'testVoice', ' data-disabled-in="testing"')
        + '</div></div></section>')

# ── web.appearance ──────────────────────────────────────────────────────
@pscreen('appearance', 'Bir yüz, bir sürü duygu.', [('ai_robo', 'AI Robo seçili'), ('maylo', 'Klasik Maylo seçili'), ('saving', 'Kaydediliyor'), ('disconnected', 'Bağlı değil')],
         group='Telefon', notes='Yalnız ayar sayfası yeniden düzenlendi. Yüzler ve ifade animasyonları tasarlanmadı / değiştirilmedi; düğme adları ve sırası aynen korundu (29 ifade düğmesi).')
def _(s):
    SI = lambda st, i: show_inline(st, i, s.default)
    faces = [('Mutlu', 'Happy'), ('Sevgi', 'Love'), ('Şaşkın', 'Surprised'), ('Üzgün', 'Sad'), ('Kızgın', 'Angry'), ('Başı dönmüş', 'Dizzy'), ('Düşünceli', 'Thoughtful'), ('Göz kırp', 'Wink'), ('Not alıyor', 'Taking notes'), ('Uykulu', 'Sleepy'), ('Meraklı', 'Curious'), ('Sakin', 'Calm')]
    robo = [('Sola bak', 'Look left'), ('Sağa bak', 'Look right'), ('Öpücük', 'Kiss'), ('Evet', 'Yes'), ('Hayır', 'No'), ('Şaşır', 'Be surprised'), ('Düşün', 'Think'), ('Dinle', 'Listen'), ('Teşekkür', 'Thanks'), ('Gururlu', 'Proud'),
            ('Kararsız', 'Unsure'), ('Utan', 'Blush'), ('Sevgi', 'Love'), ('Uykulu', 'Sleepy'), ('Başı dönmüş', 'Dizzy'), ('Not al', 'Take a note'), ('Hepsini göster', 'Show all')]
    fb = ''.join(pb(s, f'control-{i + 2}', f'İfade: {t}', T(t, e), 'b', None, ' data-disabled-in="disconnected"') for i, (t, e) in enumerate(faces))
    rb = ''.join(pb(s, f'control-{i + 14}', f'Hareket: {t}', T(t, e), 'b' + (' primary' if t == 'Hepsini göster' else ''), None, ' data-disabled-in="disconnected"') for i, (t, e) in enumerate(robo))
    return (msg(s, [('disconnected', T('Maylo bağlı değil; ifadeler denenemez.', 'Maylo is not connected; expressions cannot be tried.'), 'err')])
        + f'<section id="appearance" class="on"><div class="pagehead"><h2>{T("Bir yüz, bir sürü duygu.", "One face, many feelings.")}</h2><p>{T("Boştayken sakin, konuşurken anlamına uygun.", "Calm when idle, matching the meaning when talking.")}</p></div><div class="card">'
        + sel(s, 'avatarTheme', T('Temel görünüm', 'Base look'), [('ai_robo', 'AI Robo + Maylo ifadeleri', s.default != 'maylo'), ('maylo', 'Klasik Maylo', False)], ' data-select-state="ai_robo maylo"')
        + '<div class="row">' + pb(s, 'saveAvatar', 'Görünümü kaydet', SI('ai_robo maylo disconnected', T('Görünümü kaydet', 'Save look')) + SI('saving', T('Kaydediliyor…', 'Saving…')), 'b primary', 'saveAvatar', ' data-disabled-in="saving disconnected"') + '</div></div>'
        + f'<div class="card"><h3>{T("İfadeleri dene", "Try expressions")}</h3><div class="row" id="faceButtons" style="margin-top:0">{fb}</div><h3 style="margin-top:24px">{T("Hareketler", "Gestures")}</h3><div class="row" id="roboButtons" style="margin-top:0">{rb}</div></div></section>')

# ── web.device ──────────────────────────────────────────────────────────
@pscreen('device', 'Küçük ayarlar, büyük fark.', [('default', 'Pil %74'), ('charging', 'Şarj oluyor'), ('battery-unknown', 'Pil ölçülmedi'), ('saving', 'Kaydediliyor')],
         group='Telefon', notes='Pil bilgisi yalnız bu ayar sayfasında (ve ana sayfa özetinde) kalır. Parlaklık değeri dinamik.')
def _(s):
    SI = lambda st, i: show_inline(st, i, s.default)
    t = [('wifi', 'sky', 'Wi-Fi', 'Wi-Fi', 'Ev ve telefon ağları', 'Home and phone networks', 'wifi'), ('bluetooth', 'sky', 'Bluetooth', 'Bluetooth', 'IP olmadan bağlan', 'Connect without an IP', 'connections'),
         ('volume', 'sun', 'Ses', 'Sound', 'Ses seviyesi ve konuşma', 'Volume and speech', 'voice'), ('headphones', 'plum', 'Gece dinle', 'Night listening', 'Podcast, radyo ve uyku zamanlayıcısı', 'Podcast, radio and sleep timer', 'podcast'),
         ('chat', 'sun', 'Claude ve hesaplar', 'Claude and accounts', 'Son yanıt, sesli giriş ve kullanım görünümü', 'Last reply, voice input and usage view', 'companion'), ('face', 'plum', 'Görünüm', 'Appearance', 'Yüzler ve hareketler', 'Faces and gestures', 'appearance')]
    tiles = ''.join(tile(s, f'control-{i}', x[2], x[0], x[1], T(x[2], x[3]), T(x[4], x[5]), f'data-page="{x[6]}"') for i, x in enumerate(t))
    a_h = s.act('hapticEnabled', 'Kısa titreşimli bildirimler')
    bat = (SI('default saving', f'~%{dyn("battery_percent", "74")} · {dyn("battery_voltage", "3.92")} V') + SI('charging', f'<span class="c-mint">~%{dyn("battery_percent", "74")} · {T("şarj oluyor", "charging")}</span>')
           + SI('battery-unknown', T('Ölçüm bekleniyor', 'Waiting for a reading')))
    return (f'<section id="device" class="on"><div class="pagehead"><h2>{T("Küçük ayarlar, büyük fark.", "Small settings, big difference.")}</h2></div><div class="grid">{tiles}</div>'
        f'<div class="two" style="margin-top:14px"><div class="card"><h3>{T("Ekran ve bildirimler", "Display and notifications")}</h3>'
        + fld(s, 'brightness', f'{T("Parlaklık", "Brightness")} · <span id="brightnessValue" class="num" data-dyn="brightness_percent">70</span>%', 'range', ' min="10" max="255" value="180" data-output="brightnessValue" data-output-scale="255"')
        + f'<label class="inline"><input type="checkbox" id="hapticEnabled" data-action-id="{a_h}" checked>{T("Kısa titreşimli bildirimler", "Short haptic notifications")}</label><div class="row">'
        + pb(s, 'saveDevice', 'Kaydet', SI('default charging battery-unknown', T('Kaydet', 'Save')) + SI('saving', T('Kaydediliyor…', 'Saving…')), 'b primary', 'saveDevice', ' data-disabled-in="saving"')
        + pb(s, 'testHaptic', 'Titreşimi dene', f'{ic("vibrate")}{T("Titreşimi dene", "Test haptics")}', 'b', 'testHaptic') + '</div></div>'
        + f'<div><div class="card"><h3>{T("Pil bilgisi", "Battery")}</h3><p class="metric num" id="batteryDetails">{bat}</p><p class="sub">{T("Yüzde, pil voltajından hesaplanan yumuşatılmış bir tahmindir. Bu gösterge şarj akımını, voltajını veya güç ayarlarını değiştirmez.", "The percentage is a smoothed estimate from battery voltage. This readout does not change charge current, voltage or power settings.")}</p></div>'
        + f'<details class="card"><summary>{T("Teknik durum", "Technical status")}</summary><pre id="diag" data-dyn="diagnostics">{{\n  "ornek": true,\n  "wifi_ssid": "Örnek Ev Ağı",\n  "uptime_s": 5421\n}}</pre></details></div></div></section>')

# ── web.companion ───────────────────────────────────────────────────────
@pscreen('companion', 'Sohbetin yanında olsun.',
         [('reply', 'Bağlı · yanıt var (uzun)'), ('unconfigured', 'Boş · ayarlanmamış'), ('connecting', 'Bağlanıyor'), ('connected-empty', 'Bağlı · içerik yok'), ('listening', 'Dinliyor'), ('sending', 'Gönderiliyor'), ('error', 'Hata: anahtar')],
         group='Telefon', notes='Örnek yanıt kurgudur; gerçek sohbet içeriği, adres veya anahtar yoktur. Yeni hesap / API tasarlanmadı. Mikrofon düğmesi 84 px.')
def _(s):
    S = lambda st, i: show(st, i, s.default); SI = lambda st, i: show_inline(st, i, s.default)
    kp, lp = TA('Wi-Fi kontrolünde oturum için anahtarı gir', 'Enter the key for a Wi-Fi control session')
    km, lm = TA('Konuşmaya başla', 'Start talking')
    cs = (SI('reply connected-empty', f'<span class="c-mint">{T("Bağlı", "Connected")}</span>') + SI('unconfigured', T('Önce Mac bağlantısını kaydet.', 'Save the Mac connection first.')) + SI('connecting', f'<span class="c-sun">{T("Bağlanıyor…", "Connecting…")}</span>')
          + SI('listening', f'<span class="c-coral">{T("Dinliyorum", "Listening")} · <span class="num" data-dyn="recorded_seconds">8</span> sn</span>') + SI('sending', T('Sohbete gönderiliyor…', 'Sending to the chat…'))
          + SI('error', f'<span class="c-coral">{T("Bilgisayar eşleştirme anahtarını kontrol et.", "Check the computer pairing key.")}</span>'))
    ks = SI('reply connecting connected-empty listening sending', T('Eşleştirme anahtarı kayıtlı.', 'Pairing key is saved.')) + SI('unconfigured', T('Henüz anahtar yok.', 'No key yet.')) + SI('error', f'<span class="c-coral">{T("Anahtar kabul edilmedi.", "Key was not accepted.")}</span>')
    from watch import READER_SAMPLE
    aid = s.act('companionMic', 'Konuşmaya başla')
    return (f'<section id="companion" class="on"><div class="pagehead"><h2>{T("Sohbetin yanında olsun.", "Keep your chat close.")}</h2><p>{T("Mevcut Claude hesabındaki seçili sohbeti Watch’ta oku, kaydır ve sesinle cevap ver. Bu mod ayrı bir model API’si kullanmaz.", "Read and scroll the selected chat of your existing Claude account on the Watch and answer by voice. This mode uses no separate model API.")}</p></div><div class="two">'
        f'<div class="card"><h3>{T("Mac bağlantısı", "Mac connection")}</h3><p class="sub" style="margin-top:0">{T("Mac açık ve internete bağlı kalmalı. Kaydedilen güvenli HTTPS adresiyle dışarıdan da ulaşabilirsin. Chrome uzantısında kendi sohbetini bağla. İlk Watch kurulumunu güvenli Bluetooth bağlantısıyla yap.", "Your Mac must stay on and online. With the saved secure HTTPS address you can reach it from outside too. Link your chat in the Chrome extension. Do the first Watch setup over secure Bluetooth.")}</p>'
        + fld(s, 'companionUrl', T('Mac bağlantı adresi', 'Mac connection address'), 'text', ' placeholder="https://Mac-adresi:10000" maxlength="220" data-values=\'{"reply":"https://ornek.example:10000","connecting":"https://ornek.example:10000","connected-empty":"https://ornek.example:10000","listening":"https://ornek.example:10000","sending":"https://ornek.example:10000","error":"https://ornek.example:10000"}\'')
        + fld(s, 'companionKey', T('Eşleştirme anahtarı', 'Pairing key'), 'password', f' autocomplete="off" maxlength="64" placeholder="{lp}" data-i18n-ph="{kp}" data-class-in="error:err"')
        + '<div class="row">' + pb(s, 'saveCompanion', 'Bağlantıyı kaydet', T('Bağlantıyı kaydet', 'Save connection'), 'b primary', 'saveCompanion') + f'</div><p class="sub" id="companionKeyState">{ks}</p></div>'
        + '<div class="card"><div class="row" style="margin-top:0">' + pb(s, 'openCompanion', 'Claude’u aç', f'{ic("chat")}{T("Claude’u aç", "Open Claude")}', 'b', 'openCompanion', ' data-disabled-in="unconfigured"')
        + pb(s, 'desktopCompanion', 'Hesapları göster', f'{ic("bars")}{T("Hesapları göster", "Show accounts")}', 'b', 'desktopCompanion', ' data-disabled-in="unconfigured"')
        + pb(s, 'closeCompanion', 'Normal moda dön', T('Normal moda dön', 'Back to normal mode'), 'b', 'closeCompanion') + f'</div><p id="companionState" class="sub">{cs}</p>'
        + f'<div id="companionReply" class="replybox" data-dyn="reply_text" data-empty="{TA("Son yanıt burada görünür.", "The last reply shows here.")[1]}">' + SI('reply listening sending', html.escape(READER_SAMPLE)) + '</div>'
        + '<div class="row">' + pb(s, 'companionUp', '↑ Önceki satırlar', f'{ic("up")}{T("Önceki satırlar", "Previous lines")}', 'b', 'companionUp', ' data-disabled-in="unconfigured connecting connected-empty error"')
        + pb(s, 'companionDown', '↓ Sonraki satırlar', f'{ic("down")}{T("Sonraki satırlar", "Next lines")}', 'b', 'companionDown', ' data-disabled-in="unconfigured connecting connected-empty error"') + '</div>'
        + f'<div style="display:flex;justify-content:center;margin:20px 0 4px"><button type="button" id="companionMic" class="micbtn" data-action-id="{aid}" aria-label="{lm}" data-i18n-aria="{km}" title="{lm}" data-class-in="listening:live" data-disabled-in="unconfigured connecting sending error">{ic("mic")}</button></div></div></div>'
        + f'<div class="card"><h3>{T("Kullanım göstergeleri", "Usage readouts")}</h3><p class="sub" style="margin-top:0">{T("Uzantıda kullanım sayfasını ayrıca bağla. Yalnız sayfada gerçekten görünen değerler gösterilir; erişilmeyen kota veya kalan kullanım tahmin edilmez.", "Link the usage page separately in the extension. Only values actually visible on the page are shown; unreachable quota or remaining usage is never guessed.")}</p></div></section>')

# ── web.bridge ──────────────────────────────────────────────────────────
@pscreen('bridge', 'Ev bağlantısı.', [('saved', 'Kayıtlı'), ('empty', 'Boş'), ('saving', 'Kaydediliyor'), ('error', 'Hata: adres')], group='Telefon',
         notes='Mevcut köprü ayarı; yeni ev cihazı bağlantısı veya servis tasarlanmadı. Anahtar alanı değer göstermez.')
def _(s):
    S = lambda st, i: show(st, i, s.default); SI = lambda st, i: show_inline(st, i, s.default)
    return (f'<section id="bridge" class="on"><div class="pagehead"><h2>{T("Ev bağlantısı.", "Home link.")}</h2><p>{T("Mevcut bağlantı ayarları korunur. Gece çalışmasında yeni OpenClaw bağlantısı kurulmaz.", "Existing connection settings are kept. No new OpenClaw connection is made during night operation.")}</p></div><div class="card">'
        + fld(s, 'bridgeUrl', T('Maylo Watch köprü adresi', 'Maylo Watch bridge address'), 'text', ' placeholder="http://yerel-adres:18768/delegate" data-class-in="error:err" data-values=\'{"saved":"http://ornek.local:18768/delegate","saving":"http://ornek.local:18768/delegate","error":"ornek adres"}\'')
        + S('error', f'<p class="errmsg">{T("Adres http:// veya https:// ile başlamalı.", "The address must start with http:// or https://.")}</p>')
        + fld(s, 'bridgeToken', T('Yeni erişim anahtarı · isteğe bağlı', 'New access key · optional'), 'password', ' autocomplete="off"')
        + f'<p class="sub">' + SI('saved saving error', T('Bir erişim anahtarı kayıtlı; boş bırakırsan korunur.', 'An access key is saved; leave empty to keep it.')) + SI('empty', T('Henüz köprü adresi yok.', 'No bridge address yet.')) + '</p><div class="row">'
        + pb(s, 'saveBridge', 'Kaydet', SI('saved empty error', T('Kaydet', 'Save')) + SI('saving', T('Kaydediliyor…', 'Saving…')), 'b primary', 'saveBridge', ' data-disabled-in="saving"') + '</div></div></section>')

# ── web.performance ─────────────────────────────────────────────────────
@pscreen('performance', 'Performans', [('sessions', 'Oturum seçili (grafik)'), ('empty', 'Kayıt yok'), ('loading', 'Yükleniyor'), ('error', 'Hata: Bluetooth gerekli')], group='Telefon',
         notes='Grafik örnek verilerle çizilir: camgöbeği hareket, pembe ses, sarı ritim/dk. Kaydırıcı saniyeyi seçer; değerler dinamik.')
def _(s):
    S = lambda st, i: show(st, i, s.default); SI = lambda st, i: show_inline(st, i, s.default)
    new_sess = 'Oturum listesinden bir kaydı seçer. Mevcut panelde #performanceSessions içinde dinamik üretilen düğmeler; pakette action_id verilmemişti.'
    sess = ''.join(pb(s, f'session-{i}', f'Oturum {i + 1}', f'<span style="text-align:left;flex:1">{d}<br><small class="muted" style="font-weight:600">{m}</small></span>', 'b wide', None, f' aria-pressed="{"true" if i == 0 else "false"}" data-group="session" style="margin-top:8px;justify-content:flex-start"', new_sess)
                   for i, (d, m) in enumerate([('27 Kasım · 21:14', '3 dk 10 sn · puan 72'), ('25 Kasım · 19:02', '1 dk 48 sn · puan 55')]))
    graph = ('<path d="M40 200H620M40 20V200" stroke="#3d3954" stroke-width="2" fill="none"/>'
             '<polyline fill="none" stroke="#22d3ee" stroke-width="3" points="40,150 90,120 140,134 190,80 240,110 290,60 340,100 390,84 440,130 490,70 540,96 620,82"/>'
             '<polyline fill="none" stroke="#f472d0" stroke-width="3" points="40,180 90,168 140,172 190,140 240,160 290,120 340,150 390,164 440,128 490,146 540,116 620,140"/>'
             '<polyline fill="none" stroke="#ffc24d" stroke-width="3" stroke-dasharray="6 6" points="40,120 140,118 240,96 340,92 440,94 540,90 620,88"/>'
             '<line data-cursor x1="290" y1="20" x2="290" y2="200" stroke="#fff" stroke-width="2" stroke-dasharray="3 5"/>')
    return (msg(s, [('error', T('Kayıtlar yalnız eşleşmiş Bluetooth bağlantısından okunur.', 'Sessions can only be read over a paired Bluetooth link.'), 'err')])
        + f'<section id="performance" class="on"><div class="pagehead"><h2>{T("Performans", "Performance")}</h2><p class="muted">{T("Hareket, ses seviyesi ve ritim. Eğlencelik yerel ölçüm. Ham ses kaydedilmez; kayıtlar yalnız eşleşmiş Bluetooth bağlantısından okunur.", "Motion, sound level and rhythm. A just-for-fun local measurement. No raw audio is saved; sessions are only read over a paired Bluetooth link.")}</p></div><div class="two">'
        '<div class="card"><div class="row" style="margin-top:0">' + pb(s, 'control-0', 'Watch’ta aç', f'{ic("watch")}{T("Watch’ta aç", "Open on Watch")}', 'b', None, ' data-ui="performance"')
        + pb(s, 'loadPerformance', 'Oturumları getir', SI('sessions empty error', f'{ic("refresh")}{T("Oturumları getir", "Load sessions")}') + SI('loading', T('Getiriliyor…', 'Loading…')), 'b primary', 'loadPerformance', ' data-disabled-in="loading"')
        + f'</div><div id="performanceSessions">' + S('sessions', sess) + S('empty', f'<p class="sub">{T("Henüz kayıt yok. Watch’ta Performans → Başlat, ardından Bitir.", "No sessions yet. On the Watch: Performance → Start, then Finish.")}</p>') + '</div></div>'
        + f'<div class="card" id="performanceDetail" data-show="sessions"{"" if s.default == "sessions" else " hidden"}><h2 id="performanceTitle" style="font-size:18px;margin:0 0 4px" data-dyn="session_title">27 Kasım · 21:14</h2><p id="performanceSummary" class="sub" style="margin:0 0 12px" data-dyn="session_summary">3 dk 10 sn · {T("hareket puanı", "motion score")} 72 / 100</p>'
          f'<svg id="performanceGraph" viewBox="0 0 640 240" role="img" aria-label="{TA("Saniyelik hareket, ses ve tempo grafiği", "Per-second motion, sound and tempo graph")[1]}">{graph}</svg>'
        + f'<input id="performanceCursor" type="range" min="0" max="190" value="82" data-action-id="{s.act("performanceCursor", "Grafik imleci")}" aria-label="{TA("Grafik imleci", "Graph cursor")[1]}">'
          f'<p id="performancePoint" class="num" data-dyn="point">1:22 · {T("hareket", "motion")} 0.61 · {T("ses", "sound")} 0.34 · 96 {T("ritim/dk", "bpm")}</p>'
          f'<p class="sub" style="margin-top:4px"><span style="color:#22d3ee">● {T("Hareket", "Motion")}</span> · <span style="color:#f472d0">● {T("Ses", "Sound")}</span> · <span class="c-sun">● {T("Ritim/dk", "Beats/min")}</span></p><div id="performancePeaks" class="sub" data-dyn="peaks">{T("En hareketli an", "Most active moment")}: 1:22</div></div></div></section>')

# ── web.navigation-drawer ───────────────────────────────────────────────
@pscreen('navigation-drawer', 'Gezinme menüsü', [('open', 'Çekmece açık'), ('closed', 'Çekmece kapalı')], group='Telefon',
         notes='Telefon genişliğinde soldan 240 ms’de açılan çekmece; masaüstünde aynı liste kalıcı kenar çubuğudur. Arka plan olarak Ana sayfa içeriği kullanılır. Menü satırları 48 px.')
def _(s):
    return (f'<section id="home" class="on"><div class="hero card"><div class="mark" aria-hidden="true"><i></i><i></i></div><div><h2>{T("Merhaba, ben Maylo.", "Hi, I’m Maylo.")}</h2>'
            f'<p>{T("Gezinme menüsü solda açılır. Bir sayfa seç veya Menüyü kapat’a dokun.", "The navigation menu opens on the left. Pick a page or tap Close menu.")}</p></div></div></section>')
