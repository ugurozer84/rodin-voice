"""Maylo UI redesign – üretici çekirdeği.
Teslim edilen HTML dosyaları statiktir ve bu betik olmadan çalışır; betik yalnız
62 ekranı tek kaynaktan tutarlı üretmek için vardır (python3 tools/build.py)."""
import html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIT = {s['screen_id']: s for s in json.load(open(os.path.join(ROOT, 'tools', 'kit-ids.json'), encoding='utf-8'))}

# ── ikonlar (24×24, çizgi) ──────────────────────────────────────────────
ICONS = {
 'clock': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/>',
 'present': '<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M10.5 7.6l4 2.4-4 2.4z" fill="currentColor"/><path d="M12 16v4M8 20h8"/>',
 'mic': '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21M8.5 21h7"/>',
 'mic-off': '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21M8.5 21h7M4 3.5l16 17"/>',
 'disco': '<circle cx="12" cy="13.5" r="7.5"/><path d="M12 2.5V6M4.5 13.5h15M12 6c-3.2 2-3.2 13 0 15M12 6c3.2 2 3.2 13 0 15"/>',
 'chart': '<path d="M3 16l4-6 3 4 4-9 3 7 4-3M3 21h18"/>',
 'wheel': '<circle cx="12" cy="12" r="9"/><path d="M12 3v18M12 12l4.5-4.5"/><circle cx="12" cy="12" r="1.4" fill="currentColor"/>',
 'truth': '<path d="M4 4h9a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2H9l-3 3v-3H4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2z"/><path d="M18.5 9H20a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-1v3l-3-3h-4"/>',
 'sliders': '<path d="M4 7h10M18 7h2M4 12h3M11 12h9M4 17h8M16 17h4"/><circle cx="16" cy="7" r="2"/><circle cx="9" cy="12" r="2"/><circle cx="14" cy="17" r="2"/>',
 'headphones': '<path d="M4 15v-3a8 8 0 0 1 16 0v3"/><rect x="3" y="14" width="4" height="6" rx="1.5"/><rect x="17" y="14" width="4" height="6" rx="1.5"/>',
 'chat': '<path d="M5 5h14a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2h-7l-4 3.5V17H5a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2z"/><path d="M8 11h.01M12 11h.01M16 11h.01"/>',
 'bars': '<rect x="4" y="11" width="4" height="9" rx="1"/><rect x="10" y="5" width="4" height="15" rx="1"/><rect x="16" y="14" width="4" height="6" rx="1"/>',
 'dice': '<rect x="4" y="4" width="16" height="16" rx="3.5"/><path d="M8.5 8.5h.01M15.5 8.5h.01M12 12h.01M8.5 15.5h.01M15.5 15.5h.01"/>',
 'level': '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="3"/><path d="M12 1.5v4M12 18.5v4M1.5 12h4M18.5 12h4"/>',
 'wifi': '<path d="M2.5 9a14 14 0 0 1 19 0M5.5 12.5a9.5 9.5 0 0 1 13 0M8.5 16a5 5 0 0 1 7 0M12 19.5h.01"/>',
 'volume': '<path d="M4 9.5h3l5-4v13l-5-4H4z"/><path d="M15.5 9a4 4 0 0 1 0 6M18 6.5a8 8 0 0 1 0 11"/>',
 'sun': '<circle cx="12" cy="12" r="4"/><path d="M12 2.5V5M12 19v2.5M2.5 12H5M19 12h2.5M5.3 5.3L7 7M17 17l1.7 1.7M5.3 18.7L7 17M17 7l1.7-1.7"/>',
 'watch': '<circle cx="12" cy="12" r="6.5"/><path d="M9 6l.7-3.5h4.6L15 6M9 18l.7 3.5h4.6L15 18M12 9.5V12l1.5 1"/>',
 'bluetooth': '<path d="M7 7.5l10 9-5 4.5V3l5 4.5-10 9"/>',
 'vibrate': '<rect x="8" y="4" width="8" height="16" rx="2"/><path d="M4.5 9v6M19.5 9v6M1.5 10.5v3M22.5 10.5v3"/>',
 'face': '<circle cx="12" cy="12" r="9"/><path d="M9 10v1.5M15 10v1.5M8.5 15a5 5 0 0 0 7 0"/>',
 'moon': '<path d="M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5z"/>',
 'back': '<path d="M15 5l-7 7 7 7"/>', 'next': '<path d="M9 5l7 7-7 7"/>',
 'up': '<path d="M5 15l7-7 7 7"/>', 'down': '<path d="M5 9l7 7 7-7"/>',
 'plus': '<path d="M12 5v14M5 12h14"/>', 'minus': '<path d="M5 12h14"/>',
 'play': '<path d="M8 5l11 7-11 7z" fill="currentColor"/>',
 'pause': '<path d="M8.5 5v14M15.5 5v14" stroke-width="3"/>',
 'stop': '<rect x="6" y="6" width="12" height="12" rx="2" fill="currentColor"/>',
 'check': '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
 'lock': '<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
 'bell': '<path d="M6 16v-5a6 6 0 0 1 12 0v5l1.5 2h-15z"/><path d="M10 20.5a2 2 0 0 0 4 0"/>',
 'refresh': '<path d="M19.5 12a7.5 7.5 0 1 1-2.2-5.3M19.5 4v4h-4"/>',
 'backspace': '<path d="M9 5h11a1 1 0 0 1 1 1v12a1 1 0 0 1-1 1H9l-6-7z"/><path d="M12 9.5l5 5M17 9.5l-5 5"/>',
 'space': '<path d="M5 10v4h14v-4"/>',
 'home': '<path d="M4 11l8-7 8 7v8a1 1 0 0 1-1 1h-4v-6H9v6H5a1 1 0 0 1-1-1z"/>',
 'grid': '<rect x="4" y="4" width="6.5" height="6.5" rx="1.5"/><rect x="13.5" y="4" width="6.5" height="6.5" rx="1.5"/><rect x="4" y="13.5" width="6.5" height="6.5" rx="1.5"/><rect x="13.5" y="13.5" width="6.5" height="6.5" rx="1.5"/>',
 'text': '<path d="M4 6h16M4 12h16M4 18h10"/>',
 'monitor': '<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M12 16v4M8 20h8"/>',
 'link': '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>',
 'battery': '<rect x="3" y="8" width="16" height="8" rx="2"/><path d="M21.5 11v2"/>',
 'menu': '<path d="M4 7h16M4 12h16M4 17h16"/>', 'close': '<path d="M6 6l12 12M18 6L6 18"/>',
 'sparkle': '<path d="M12 3l2 6 6 3-6 3-2 6-2-6-6-3 6-3z"/>',
 'search': '<circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/>',
 'calendar': '<rect x="4" y="5" width="16" height="15" rx="2"/><path d="M4 10h16M8 3v4M16 3v4"/>',
 'send': '<path d="M4 12l16-8-6 16-3-7z"/>',
}

def ic(name, cls=''):
    return f'<svg class="ic{(" " + cls) if cls else ""}" viewBox="0 0 24 24" aria-hidden="true">{ICONS[name]}</svg>'

# ── i18n ────────────────────────────────────────────────────────────────
I18N = {}
_TR = str.maketrans('çğıöşüÇĞİÖŞÜ’', 'cgiosuCGIOSU\'')

def slug(s):
    s = re.sub(r'<[^>]+>', '', s).translate(_TR).lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:48] or 'x'

def key_for(tr, en):
    k = slug(tr)
    if k in I18N and I18N[k][0] != tr:
        n = 2
        while f'{k}-{n}' in I18N and I18N[f'{k}-{n}'][0] != tr:
            n += 1
        k = f'{k}-{n}'
    if k not in I18N or (en and not I18N[k][1]):
        I18N[k] = (tr, en or (I18N.get(k, (None, None))[1]))
    return k

def T(tr, en=None):
    """Türkçe varsayılan metin; data-i18n anahtarıyla işaretlenir."""
    return f'<span data-i18n="{key_for(tr, en)}">{tr}</span>'

def TA(tr, en=None):
    """Öznitelik metni (aria-label / placeholder) için anahtar döndürür."""
    return key_for(tr, en), html.escape(tr, quote=True)

def dyn(field, sample):
    """Dinamik alan: değer firmware / panel tarafından verilir; buradaki yalnız örnektir."""
    return f'<span data-dyn="{field}">{sample}</span>'

def show(states, inner, default_state):
    hidden = '' if default_state in states.split() else ' hidden'
    return f'<div data-show="{states}"{hidden}>{inner}</div>'

def show_inline(states, inner, default_state):
    hidden = '' if default_state in states.split() else ' hidden'
    return f'<span data-show="{states}"{hidden}>{inner}</span>'

# ── ekran kaydı ────────────────────────────────────────────────────────
SCREENS = []   # sıralı
CUR = None

class Screen:
    def __init__(self, sid, title, states, **kw):
        self.sid = sid; self.title = title; self.states = states
        self.default = kw.get('default', states[0][0])
        self.back = kw.get('back'); self.tool = kw.get('tool', 7)
        self.swipe = kw.get('swipe', 'global'); self.cls = kw.get('cls', '')
        self.status = kw.get('status', 'redesigned'); self.notes = kw.get('notes', '')
        self.anims = kw.get('anims', []); self.group = kw.get('group', '')
        self.actions = []; self.body = ''; self.surface = 'watch' if sid.startswith('watch.') else 'phone'
        self.dynamic = KIT[sid]['dynamic_fields'] if sid in KIT else []

    def act(self, suffix, label, new=None, bounds=None):
        aid = f'{self.sid}.{suffix}'
        if not any(a['action_id'] == aid for a in self.actions):
            a = {'action_id': aid, 'label': label, 'origin': 'new' if new else 'existing'}
            if bounds: a['bounds'] = dict(zip(('x', 'y', 'width', 'height'), bounds))
            if new: a['description'] = new
            self.actions.append(a)
        return aid

def screen(sid, title, states, **kw):
    def deco(fn):
        global CUR
        s = Screen(sid, title, states, **kw)
        CUR = s
        s.body = fn(s)
        SCREENS.append(s)
        return fn
    return deco

def page_file(sid):
    return ('watch' if sid.startswith('watch.') else 'phone') + f'/screens/{sid}.html'
