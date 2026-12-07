# -*- coding: utf-8 -*-
"""チョコっちゃ‼フェスタ2027 公式サイトの8ページを生成する（作業用、リポジトリには含めない）。
文面は「HP内容修正案 v1_r3」H01〜H24 の掲載文案を正本とする。"""
import json, sys, urllib.parse, os

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
BASE = 'https://chocotcha.jp/'
NAME = 'やまぐちチョコっちゃ‼フェスタ 2027'
ORG = 'やまぐちチョコっちゃフェスタ実行委員会'
MAIL = 'chocotcha.festa@gmail.com'
IG = 'https://www.instagram.com/chocotcha_festa/'
IG_NAME = '@chocotcha_festa'
GA_ID = 'G-MVPER0MPET'  # Google アナリティクス（GA4）の測定ID。空なら出力しない
UPD_ISO, UPD_JA, UPD_DOT = '2026-12-01', '2026年12月1日', '2026.12.01'
VER = '20261207a'
# ---- 切り替えスイッチ（代表の「現行HPの修正案」2026-11-27 の B・C 項目）----
RECEPTION_OPEN = True    # 11/29 12:00 に True。申込みの表示を「受付中」に切り替える（B-1・B-3）
GUIDE_LIVE = True        # 「出店・出演のご案内」（guide.html）の確定版が承認されたら True。False の間は生成しない
FORM_URL = 'https://docs.google.com/forms/d/e/1FAIpQLSeoKCf1WsS80DhqPQrw630odjKOujN673jBJGzd1lPSABnBtQ/viewform'  # 専用申込フォームのURL。受付開始時に設定（空なら申込みページのボタンを出さない）
PRIVACY_APPLY = True     # 申込みでお預かりした情報の取扱い（ご案内 4-4 と同じ文）を個人情報の欄に載せる（B-2）
COOKING_BATTLE = True    # 料理対決（よりみち！Yamaguch! と共同）を「検討中」で載せる。団体名の掲載了承後に True（C-1）
COOKING_LOGO = 'partners/yorimichi-logo.webp'  # よりみち！Yamaguch! のロゴ（例: partners/yorimichi-logo.png）。団体から使用許諾つきで受け取ったファイルだけ置く。空なら文字だけ
COOKING_LINKS = [('公式Instagram', 'https://www.instagram.com/yorimichi_yamaguchi/'), ('ホームページ', 'https://yorimichi-yamaguchi.my.canva.site/')]  # よりみち！Yamaguch! の公式リンク（オーナー提供 2026-11-30）。空なら出さない
COHOST_LIVE = False      # 湯田温泉こんこんパークとの共催を載せる（ほぼ確定 2026-12-07。正式決定後にオーナーの「公開して」で True）
COHOST = {'name': '湯田温泉こんこんパーク', 'url': 'https://konkon-park.com/', 'status': '予定'}  # 正式決定後は status を '' に
CO = COHOST if COHOST_LIVE else None
CO_BADGE = (' <span class="badge plan">%s</span>' % CO['status']) if (CO and CO['status']) else ''
# 会場の言い方（共催が決まれば「計画中」をやめて会場名で呼ぶ）
VENUE_SHORT = '湯田温泉こんこんパーク' if CO else 'こんこんパークを中心に計画中'
LBL_APPLY = '受付中' if RECEPTION_OPEN else '11月29日 受付開始'
LBL_SCHED = '受付中' if RECEPTION_OPEN else '募集予定'
GUIDE_A = '<a class="txtlink" href="guide.html">出店・出演のご案内</a>' if GUIDE_LIVE else '出店・出演のご案内'  # 本文中の資料名（公開後はリンク）
# ご案内と申込フォームの案内文（受付前・受付中で変わる）
if RECEPTION_OPEN:
    GUIDE_SENT = '出店・出演のご案内と専用申込フォームは、<a class="txtlink" href="join.html">申込みのページ</a>に掲載しています。'
elif GUIDE_LIVE:
    GUIDE_SENT = '出店・出演のご案内は<a class="txtlink" href="join.html">申込みのページ</a>に掲載しています。専用申込フォームは、受付開始にあわせて同じページに掲載します。'
else:
    GUIDE_SENT = '出店・出演のご案内と専用申込フォームは、受付開始にあわせて<a class="txtlink" href="join.html">申込みのページ</a>に掲載します。'

def ph(title, text):
    return '<div class="ph" role="note"><span class="badge prep">準備中</span><div><b>%s</b><p>%s</p></div></div>' % (title, text)

def mailto(subject):
    return 'mailto:%s?subject=%s' % (MAIL, urllib.parse.quote(subject))

NAV = [
    ('index.html', 'トップ'),
    ('enjoy.html', '楽しみ方'),
    ('booth.html', 'ブース・出店'),
    ('timetable.html', 'ステージ・出演'),
    ('access.html', 'アクセス'),
    ('faq.html', 'FAQ'),
    ('contact.html', 'お問い合わせ'),
]

ICON = {
 'visit': '<svg viewBox="0 0 32 32" fill="none" stroke="#5a2a17" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M16 29s-9-8.2-9-15a9 9 0 0 1 18 0c0 6.8-9 15-9 15z"/><path d="M16 18.2s-3.6-2.3-3.6-4.8a2.1 2.1 0 0 1 3.6-1.4 2.1 2.1 0 0 1 3.6 1.4c0 2.5-3.6 4.8-3.6 4.8z" fill="#e3171a" stroke="none"/></svg>',
 'shop': '<svg viewBox="0 0 32 32" fill="none" stroke="#5a2a17" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12l2.2-6h17.6L27 12"/><path d="M5 12c0 2 1.6 3.2 3.7 3.2S12.4 14 12.4 12c0 2 1.6 3.2 3.6 3.2s3.6-1.2 3.6-3.2c0 2 1.6 3.2 3.7 3.2S27 14 27 12"/><path d="M7 15.5V26h18V15.5"/><path d="M13 26v-6h6v6"/></svg>',
 'stage': '<svg viewBox="0 0 32 32" fill="none" stroke="#5a2a17" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="12" y="4" width="8" height="14" rx="4"/><path d="M8 15a8 8 0 0 0 16 0"/><path d="M16 23v5M11 28h10"/></svg>',
 'help': '<svg viewBox="0 0 32 32" fill="none" stroke="#5a2a17" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="5" y="12" width="22" height="15" rx="2.5"/><path d="M3.5 12h25v-3.5h-25z"/><path d="M16 8.5V27"/><path d="M16 8.5c-2-4.5-7-5-7-2s4 2 7 2c3 0 7 1 7-2s-5-2.5-7 2z"/></svg>',
}

def head(page, title, desc, og_title=None, jsonld=None, extra_head=''):
    url = BASE if page == 'index.html' else BASE + page
    og_title = og_title or title
    h = ['<!doctype html>', '<html lang="ja">', '<head>', '<meta charset="utf-8">',
         '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">',
         '<meta name="google-site-verification" content="v2-ba0GuVYBDD38ToYUJQ4U9aWuIBL6RIpnKg5NgPIE">',
         '<title>%s</title>' % title,
         '<meta name="description" content="%s">' % desc,
         '<link rel="canonical" href="%s">' % url,
         '<meta name="theme-color" content="#e3171a">',
         # ファビコン: Google検索結果用は48の倍数の正方形。URLは全ページで同じ絶対パスにする
         '<link rel="icon" href="/favicon.ico" sizes="48x48">',
         '<link rel="icon" type="image/png" sizes="96x96" href="/favicon-96.png">',
         '<link rel="icon" type="image/png" sizes="192x192" href="/favicon-192.png">',
         '<link rel="icon" type="image/png" sizes="512x512" href="/icon-512.png">',
         '<link rel="apple-touch-icon" href="/apple-touch-icon.png">',
         '<meta property="og:type" content="website">',
         '<meta property="og:site_name" content="%s">' % NAME,
         '<meta property="og:title" content="%s">' % og_title,
         '<meta property="og:description" content="%s">' % desc,
         '<meta property="og:url" content="%s">' % url,
         '<meta property="og:image" content="%sogp.png">' % BASE,
         '<meta property="og:image:width" content="1200">',
         '<meta property="og:image:height" content="630">',
         '<meta property="og:image:alt" content="%s 2027年2月14日（日）開催予定 入場無料">' % NAME,
         '<meta property="og:locale" content="ja_JP">',
         '<meta name="twitter:card" content="summary_large_image">',
         '<meta name="twitter:title" content="%s">' % og_title,
         '<meta name="twitter:description" content="%s">' % desc,
         '<meta name="twitter:image" content="%sogp.png">' % BASE]
    if GA_ID:
        h.append('<script async src="https://www.googletagmanager.com/gtag/js?id=%s"></script>' % GA_ID)
        h.append('<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}gtag("js",new Date());gtag("config","%s",{anonymize_ip:true});</script>' % GA_ID)
    if jsonld:
        h.append('<script type="application/ld+json">\n%s\n</script>' % json.dumps(jsonld, ensure_ascii=False, indent=2))
    h += ['<link rel="preconnect" href="https://fonts.googleapis.com">',
          '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>',
          '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Dela+Gothic+One&family=Zen+Maru+Gothic:wght@500;700;900&display=swap">',
          '<link rel="stylesheet" href="style.css?v=%s">' % VER]
    if extra_head: h.append(extra_head)
    h.append('</head>')
    return '\n'.join(h)

def header(page):
    links = []
    for href, label in NAV:
        cur = ' class="on" aria-current="page"' if href == page else ''
        links.append('      <a href="%s"%s>%s</a>' % (href, cur, label))
    cta_cur = ' aria-current="page"' if page == 'join.html' else ''
    links.append('      <a href="join.html" class="cta"%s>出店・出演の申込み</a>' % cta_cur)
    return '''<body data-page="%s">
<a class="skip" href="#main">本文へ移動</a>

<header class="site-head" id="head">
  <div class="in">
    <a class="brand" href="index.html" aria-label="%s トップへ"><img src="logo-wide-t-sm.png" alt="%s" width="480" height="160"></a>
    <button class="menu-btn" type="button" aria-controls="gnav" aria-expanded="false"><span></span><span></span><span></span><b class="sr">メニュー</b></button>
    <nav class="gnav" id="gnav" aria-label="サイト内">
%s
    </nav>
  </div>
</header>

<div class="status" role="note" aria-label="開催状況">
  <div class="in">
    <span class="st"><span class="badge">開催予定</span>2027年2月14日（日）</span>
    <span class="tx">開催に向けて準備中です。<span class="pc">正式な開催情報は、決まり次第このサイトでお知らせします。</span></span>
    <span class="upd">最終更新 <time datetime="%s">%s</time></span>
  </div>
</div>
''' % (page.replace('.html', ''), NAME, NAME, '\n'.join(links), UPD_ISO, UPD_JA)

def footer():
    return '''<footer>
  <div class="in">
    <a class="logo" href="index.html"><img src="logo-wide-t-sm.png" alt="%s トップへ" width="480" height="160" loading="lazy"></a>
    <nav aria-label="フッター">
      <a href="index.html">トップ</a><a href="enjoy.html">楽しみ方</a><a href="booth.html">ブース・出店</a><a href="timetable.html">ステージ・出演</a>
      <a href="join.html">出店・出演の申込み</a><a href="access.html">アクセス</a><a href="faq.html">FAQ</a><a href="contact.html">お問い合わせ・協力</a>
    </nav>
    <p class="ftd">%s、2027年2月14日（日）に開催予定のバレンタインのチョコレートイベントです。入場無料・出入り自由。</p>
    <div class="cp"><span>© %s</span><span>掲載内容は予定を含みます ・ 最終更新 %s ・ <a href="contact.html#privacy">個人情報について</a></span></div>
  </div>
</footer>

<div class="dock" id="dock" aria-label="クイックリンク">
  <a class="btn ghost" href="access.html">アクセス</a>
  <a class="btn" href="join.html">出店・出演の申込み</a>
</div>

<script src="main.js?v=%s" defer></script>
<!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{"token": "87a834849f22472088c174af808520de"}'></script><!-- End Cloudflare Web Analytics -->
</body>
</html>
''' % (NAME, ('山口市・湯田温泉こんこんパークで' if CO else '山口市・湯田温泉のこんこんパークを中心に'), ORG, UPD_JA, VER)

def nextstep(items, title='次に見る'):
    cards = '\n'.join('      <a href="%s"><small>%s</small><b>%s</b></a>' % i for i in items)
    return '''<section class="nextstep" aria-labelledby="next-h">
  <div class="in">
    <h2 class="sub-head" id="next-h">%s</h2>
    <div class="go-list">
%s
    </div>
  </div>
</section>''' % (title, cards)

def sec_head(en, title, lead=None, tag='h2', hid=None):
    idattr = ' id="%s"' % hid if hid else ''
    p = '<p>%s</p>' % lead if lead else ''
    return '<div class="sec-head"><span class="en" aria-hidden="true">%s</span><%s%s>%s</%s>%s</div>' % (en, tag, idattr, title, tag, p)

# =====================================================================
# 協力・協賛（承諾済みのみ載せる。ロゴは先方の許諾と画像ファイルがそろってから logo を指定）
# tier: venue=会場協力 / special=特別協賛 / sponsor=協賛 / coop=協力 / backing=後援
# =====================================================================
# 並び順は慣例（主催→共催→協賛→協力→後援）に合わせる。会場は「協力」の軸なので協賛のあと
TIERS = [('cohost', '共催'), ('special', '特別協賛'), ('sponsor', '協賛'), ('venue', '会場協力'), ('coop', '協力'), ('backing', '後援')]
# サイトでのご紹介のしかた（主催が自分で決められる範囲だけ。金額や当日の特典は要項確定後）
TIER_SHOW = {'cohost': 'ロゴと紹介文、リンク（主催と並べて表記）', 'venue': 'ロゴと紹介文、リンク', 'special': '大きなロゴと紹介文、リンク', 'sponsor': 'ロゴとリンク（ロゴが無い場合は名称）', 'coop': '名称とリンク', 'backing': '名称'}
SUPPORTERS_LIVE = False  # こんこんパークの文書による承諾が出るまで公開しない（True にすると全ページの帯とお問い合わせページの一覧が出る）
SUPPORTERS = [
    # ロゴ・写真は先方の文書による許諾が出てから、ファイルを partners/ に置いて指定する（例: partners/konkon-logo.svg, partners/konkon-hiroba.jpg）。
    # 全ページ下部の帯にはロゴ（無ければ名称）だけが出る。写真と紹介文はお問い合わせページの詳しい一覧だけで使う。
    # 公式サイトのサイトポリシーでは、文字・写真・イラストの転載に事前の文書による許諾が必要。許諾前に素材をコミットしない（公開リポジトリのため）。
    {'tier': 'cohost' if COHOST_LIVE else 'venue', 'name': '湯田温泉こんこんパーク', 'url': 'https://konkon-park.com/',
     'desc': '湯田温泉の温浴・交流施設。大屋根の屋内広場「こんこん広場」や芝生広場を中心に、会場としての利用を計画しています。',
     'badge': ('plan', '予定') if COHOST_LIVE else ('plan', '計画中'), 'logo': None, 'photo': None, 'photo_alt': 'こんこん広場', 'credit': '写真提供：湯田温泉こんこんパーク'},
]
def _initial(name):
    return '<span class="sup-ini" aria-hidden="true">%s</span>' % name.replace('湯田温泉 ', '').strip()[:1]
def supporters_html():
    """協力者の紹介。同じ区分に3件以上ロゴがそろうまではロゴの壁にせず、1件ずつ紹介カードで見せる"""
    if not SUPPORTERS: return ''
    out = []
    for key, label in TIERS:
        items = [x for x in SUPPORTERS if x['tier'] == key]
        if not items: continue
        # 協力・後援は名称だけの簡潔な並び（ロゴ・紹介文は上位区分だけ）
        if key in ('coop', 'backing'):
            chips = ''.join(('<li><a class="sup-chip" href="%s" target="_blank" rel="sponsored noopener">%s</a></li>' % (x['url'], x['name'])) if x.get('url') else ('<li><span class="sup-chip flat">%s</span></li>' % x['name']) for x in items)
            out.append('<div class="sup-group"><h3 class="sup-h">%s</h3><ul class="sup-chips">%s</ul></div>' % (label, chips))
            continue
        # 協賛は1社目からロゴ一覧（件数で見せ方を変えない）。特別協賛と会場協力だけ紹介カード
        wall = (key == 'sponsor')
        cards = []
        for x in items:
            badge = ' <span class="badge %s">%s</span>' % x['badge'] if x.get('badge') else ''
            logo = ('<img src="%s" alt="%s のロゴ" loading="lazy">' % (x['logo'], x['name'])) if x.get('logo') else _initial(x['name'])
            if wall:
                tile_logo = logo if x.get('logo') else '<span class="sup-tile-name">%s</span>' % x['name']
                cards.append(('<li><a class="sup-tile" href="%s" target="_blank" rel="sponsored noopener">%s<span class="sr">%s</span></a></li>' % (x['url'], tile_logo, x['name'])) if x.get('url') else ('<li><div class="sup-tile flat">%s<span class="sr">%s</span></div></li>' % (tile_logo, x['name'])))
            else:
                desc = ('<p class="sup-desc">%s</p>' % x['desc']) if x.get('desc') else ''
                if x.get('photo'):
                    credit = ('<span class="sup-credit">%s</span>' % x['credit']) if x.get('credit') else ''
                    left = '<span class="sup-photo"><img src="%s" alt="%s" loading="lazy">%s</span>' % (x['photo'], x.get('photo_alt', x['name']), credit)
                    small = ('<span class="sup-small-logo"><img src="%s" alt="%s のロゴ" loading="lazy"></span>' % (x['logo'], x['name'])) if x.get('logo') else ''
                else:
                    left, small = '<span class="sup-logo">%s</span>' % logo, ''
                body = '%s<span class="sup-body">%s<span class="sup-tier">%s%s</span><span class="sup-name">%s</span>%s<span class="more">公式サイトを見る →</span></span>' % (left, small, label, badge, x['name'], desc)
                cards.append(('<li><a class="sup-feature" href="%s" target="_blank" rel="%s">%s</a></li>' % (x['url'], 'noopener' if key in ('venue', 'cohost') else 'sponsored noopener', body)) if x.get('url') else ('<li><div class="sup-feature flat">%s</div></li>' % body.replace('<span class="more">公式サイトを見る →</span>', '')))
        out.append('<div class="sup-group"><h3 class="sup-h">%s</h3><ul class="%s">%s</ul></div>' % (label, 'sup-wall' if wall else 'sup-list', ''.join(cards)))
    out.append('<p class="sup-note">順不同・敬称略で掲載しています。承諾をいただいた皆さまから順にご紹介します。ロゴ・写真は各社・各施設の許諾のもと掲載し、無断での転載・改変はできません。</p>')
    return '<div class="supporters">%s</div>' % ''.join(out)
def tiers_html():
    """ご協力のかたちと、このサイトでの紹介のしかた"""
    rows = ''.join('<li><b>%s</b><span>%s</span></li>' % (label, TIER_SHOW[key]) for key, label in TIERS if key not in ('venue', 'cohost'))
    return '<div class="sup-tiers"><h3 class="sub-head">ご協力のかたちと、このサイトでのご紹介</h3><ul>%s</ul><p class="sup-note">ご紹介の方法は上を基本に、ご相談のうえで決めます。協賛の条件は、決まり次第ご案内します。</p></div>' % rows


# ---------- 料金（H05） ----------
FEES = {
 'booth':  ('通常ブースの出店料', '無料', '', '1団体1区画'),
 'car':    ('キッチンカーの出店料', '5,000', '円', '1台ごと（1団体1台まで）'),
 'stage':  ('ステージ出演料', '無料', '', '第2ステージを設置する場合も無料'),
 'exhibit': ('非販売展示', '無料', '', ''),
 'plan':    ('主催企画の運営', '無料', '', ''),
 'consign': ('委託販売のみ', '無料', '', '店舗・会場への出店なし。受託する団体への手数料あり（割合は受託する団体と相談）'),
 'entrust': ('受託販売のみ', '無料', '', '団体・ほかの店舗の商品を預かってブースで売る。1団体1区画'),
}
FEE_NOTES = {
 'car':     'キッチンカーの出店料は、参加可の通知の後、2027年1月15日（金）までに実行委員会が指定する口座へお振り込みください（振込手数料は団体の負担）。',
 'cost':    '材料・仕入れなどの費用は出店者・出演者の負担が基本です。',
 'support': '非販売展示や主催企画運営に必要な実費の支援は、事前に内容を確認して個別に相談します。',
 'equip':   'ブースには机1台・椅子2脚を貸し出せます。備品の貸出はすべて無料です（数に限りがあります。追加の備品は公式InstagramのDMでご相談ください）。会場の電源を使う機器は、申込フォームで申告してください。区画・使える電源・追加の備品は、2027年1月20日（水）までに実行委員会からお知らせします。',
 'power':   '会場の電源を使う機器は、機器名・消費電力（W）・同時使用台数を申込フォームで申告してください。',
}
FEE_NOTE_SETS = {'booth': ['car', 'cost', 'support', 'equip'], 'stage': ['cost', 'support', 'power'], 'join': ['car', 'cost', 'support', 'equip']}
def fees(keys, notes='join'):
    cards = []
    for k in keys:
        nm, yen, unit, d = FEES[k]
        y = '<span class="yen">%s<small>%s</small></span>' % (yen, unit) if unit else '<span class="yen">%s</span>' % yen
        dd = '<span class="d">%s</span>' % d if d else ''
        cards.append('<li class="fee"><span class="nm">%s</span>%s%s</li>' % (nm, y, dd))
    out = ['<p class="fee-head"><span class="badge plan">確定</span><span>くわしい条件は、%sをご確認ください。</span></p>' % GUIDE_A,
           '<ul class="fees">' + ''.join(cards) + '</ul>']
    if notes:
        out.append('<ul class="bullets fee-notes">' + ''.join('<li>%s</li>' % FEE_NOTES[k] for k in FEE_NOTE_SETS[notes]) + '</ul>')
    return '\n'.join(out)

# ---- 受付開始・ご案内の公開で切り替わる部品 ----
NEWS_OPEN = ('      <li><time datetime="2026-11-29">2026.11.29</time><span class="badge new">受付中</span><p>出店・出演の申込受付を開始しました（12月27日（日）23:59まで）。申込みの前に、<a class="txtlink" href="join.html">申込みのページ</a>の「出店・出演のご案内」をお読みください。</p></li>\n'
             if RECEPTION_OPEN else '')
def _join_apply():
    """申込みページ「正式な申込み」の中身。受付開始後はご案内と申込フォームへのボタン、それまでは準備中の枠"""
    btns = []
    if GUIDE_LIVE:
        btns.append('<a class="btn sm ghost" href="guide.html">出店・出演のご案内を読む</a>')
    if RECEPTION_OPEN and FORM_URL:
        btns.append('<a class="btn sm" href="%s" target="_blank" rel="noopener">申込フォームへ</a>' % FORM_URL)
    if RECEPTION_OPEN and btns:
        return '<div class="acts">%s</div>' % ''.join(btns)
    if GUIDE_LIVE:
        return '<div class="acts">%s</div>%s' % (''.join(btns), ph('専用申込フォーム', '受付開始（11月29日12:00）にあわせて、ここに掲載します。'))
    return ph('出店・出演のご案内・専用申込フォーム', '受付開始（11月29日12:00）にあわせて、ここに掲載します。')
JOIN_APPLY = _join_apply()
PRIVACY_APPLY_HTML = ('<p class="lead-p">出店・出演の申込みでお預かりした情報は、実行委員だけが閲覧し、参加の連絡・運営と、保健所などへの届出に使います。終了後は、次回開催のご案内のために連絡先だけを保管し、その他の情報は2027年3月末までに削除します。お問い合わせでいただいた情報の保管期間は、決まり次第このページでお知らせします。</p>'
                      if PRIVACY_APPLY else '<p class="lead-p">保管期間などの詳しい取扱いは、決まり次第このページでお知らせします。</p>')
SCHED_D = (GUIDE_A + 'をお読みのうえ、専用申込フォームからお申し込みください。1団体1回です。' if RECEPTION_OPEN
           else ('出店・出演のご案内をお読みのうえ、専用申込フォームからお申し込みください。専用申込フォームは、受付開始にあわせてこのページに掲載します。' if GUIDE_LIVE else '出店・出演のご案内と専用申込フォームは、受付開始にあわせてこのページに掲載します。'))
PRIVACY_NOTE = ('申込みでお預かりした情報は、実行委員だけが閲覧し、参加の連絡・運営と、保健所などへの届出に使います。終了後は連絡先だけを保管し、その他の情報は2027年3月末までに削除します。'
                if PRIVACY_APPLY else '申込み・お問い合わせの情報は、内容確認、連絡、当日の運営に使用します。')
PRIVACY_LEAD = ('申込み・お問い合わせの情報は、内容確認、連絡、当日の運営に使用します。' )
WAYS_NOTE = 'カラオケ大会や料理対決などのステージ企画も検討中です。' if COOKING_BATTLE else 'カラオケ大会などの参加型ステージも検討中です。'
COOKING_LI = ''
if COOKING_BATTLE:
    _logo = ('<img class="co-logo" src="%s" alt="" width="96" height="96" loading="lazy">' % COOKING_LOGO) if COOKING_LOGO else ''
    _links = ''.join('<a class="btn sm ghost" href="%s" target="_blank" rel="noopener">%s<span class="sr">（別タブで開きます）</span></a>' % (u, l) for l, u in COOKING_LINKS)
    _box = ('<div class="co-box">%s<div class="co-tx"><span class="co-name">学生団体 よりみち！Yamaguch!</span>%s</div></div>'
            % (_logo, ('<div class="acts">%s</div>' % _links) if _links else '')) if (_logo or _links) else ''
    COOKING_LI = ('\n          <li><span class="badge tbd">検討中</span><div><b>料理対決</b><span class="d">学生団体「よりみち！Yamaguch!」と共同で、ステージでの料理対決を検討しています。内容・時間は決まり次第お知らせします。</span>%s</div></li>' % _box)

STAGE_PLAN = ('<ul class="list">\n'
              '          <li><span class="badge prep">準備中</span><div><b>学生や地域の団体による演奏・ダンス</b><span class="d">出演団体を募集中です</span></div></li>\n'
              '          <li><span class="badge tbd">検討中</span><div><b>カラオケ大会などの参加型ステージ</b><span class="d">内容は決まり次第お知らせします</span></div></li>%s\n'
              '        </ul>' % COOKING_LI)
# ---- 共催（こんこんパーク）の部品 ----
if CO:
    _co_name = CO['name']
    COHOST_FACT = '<small>共催：%s%s</small>' % (_co_name, ('（%s）' % CO['status']) if CO['status'] else '')
    COHOST_K = '・共催'
    COHOST_DL = '\n        <dt>共催</dt><dd>%s%s</dd>' % (_co_name, CO_BADGE)
    COHOST_CT = '\n      <div class="ct"><span class="k">共催</span><span class="v">%s%s</span></div>' % (_co_name, CO_BADGE)
    VENUE_DT, VENUE_DD = '会場', _co_name + CO_BADGE
    VENUE_BADGE = ('<span class="badge plan">%s</span>' % CO['status']) if CO['status'] else ''
    VENUE_SENT = '湯田温泉こんこんパークとの共催で開催を予定しています。'
    NEWS_COHOST = ('      <li><time datetime="%s">%s</time><span class="badge new">共催</span><p>湯田温泉こんこんパークとの共催で開催する予定になりました。会場は湯田温泉こんこんパーク（山口市湯田温泉5-2-15）です。会場内の案内図・アクセスは、確認ができた情報から順次お知らせします。</p></li>\n' % (UPD_ISO, UPD_DOT))
else:
    COHOST_FACT = COHOST_K = COHOST_DL = COHOST_CT = NEWS_COHOST = ''
    VENUE_DT, VENUE_DD, VENUE_BADGE = '予定会場', '湯田温泉こんこんパークを中心に計画中', '<span class="badge plan">計画中</span>'
    VENUE_SENT = 'こんこんパークを中心に開催を計画しています。'

PAGES = {}

# =====================================================================
# トップ
# =====================================================================
jsonld = {
 '@context': 'https://schema.org',
 '@graph': [{'@type': 'WebSite', 'name': NAME, 'alternateName': ['チョコっちゃフェスタ', 'チョコっちゃ‼フェスタ'], 'url': BASE, 'inLanguage': 'ja'},
 {'@type': 'Festival',
 'name': NAME,
 'alternateName': ['チョコっちゃフェスタ', 'チョコっちゃ‼フェスタ', 'やまぐちチョコっちゃフェスタ'],
 'description': '山口市・湯田温泉で開かれるバレンタインのチョコ・スイーツイベント。2027年2月14日（日）開催予定。こんこんパーク（山口市湯田温泉）を中心に計画中。入場無料・出入り自由。知らなかった味やお店、チョコの楽しみ方に出会う一日を、学生・お店・地域のみなさんとつくります。',
 'startDate': '2027-02-14T10:00:00+09:00', 'endDate': '2027-02-14T20:00:00+09:00',
 'eventAttendanceMode': 'https://schema.org/OfflineEventAttendanceMode',
 'eventStatus': 'https://schema.org/EventScheduled',
 'isAccessibleForFree': True,
 'offers': {'@type': 'Offer', 'name': '入場無料', 'price': '0', 'priceCurrency': 'JPY',
            'availability': 'https://schema.org/InStock', 'url': BASE, 'validFrom': UPD_ISO},
 'keywords': 'バレンタイン, チョコレート, チョコ, スイーツ, イベント, 山口市, 湯田温泉, 2027',
 'image': [BASE + 'ogp.png'], 'url': BASE,
 'location': {'@type': 'Place', 'name': '湯田温泉こんこんパーク',
              'address': {'@type': 'PostalAddress', 'streetAddress': '湯田温泉5-2-15', 'addressLocality': '山口市', 'addressRegion': '山口県', 'addressCountry': 'JP'}},
 'organizer': ([{'@type': 'Organization', 'name': ORG, 'email': MAIL, 'url': BASE, 'sameAs': [IG]}, {'@type': 'Organization', 'name': CO['name'], 'url': CO['url']}] if CO else {'@type': 'Organization', 'name': ORG, 'email': MAIL, 'url': BASE, 'sameAs': [IG]}),
 **({'sponsor': [{'@type': 'Organization', 'name': x['name'], 'url': x['url']} for x in SUPPORTERS if x['tier'] in ('special','sponsor')]} if any(x['tier'] in ('special','sponsor') for x in SUPPORTERS) else {}),
}]}
idx_desc = '山口市・湯田温泉のこんこんパークで2027年2月14日（日）に開催予定のバレンタインのチョコ・スイーツイベント「%s」公式サイト。10:00〜20:00、入場無料・出入り自由。来場・出店・出演・協力の案内。' % NAME
RIBBON = ['2027.2.14 SUN 開催予定', ('会場 湯田温泉こんこんパーク' + ('（%s）' % CO['status'] if CO['status'] else '')) if CO else 'こんこんパークを中心に計画中', '入場無料・出入り自由', 'バレンタインって、こんなに楽しい。', '十人十色のバレンタイン', ('出店・出演の申込み 受付中（12/27 23:59まで）' if RECEPTION_OPEN else '出店・出演の申込み 11/29 12:00 受付開始')]
ribbon = ''.join('<span>%s</span>' % s for s in RIBBON)

PAGES['index.html'] = (head('index.html', '%s｜山口市・湯田温泉のバレンタイン チョコイベント' % NAME, idx_desc,
                            og_title='%s｜2.14 SUN 開催予定・入場無料' % NAME, jsonld=jsonld), 'index', '''
<main id="main">
<section class="hero" aria-labelledby="hero-h">
  <svg class="ribbon-line" viewBox="0 0 1440 120" preserveAspectRatio="none" aria-hidden="true" focusable="false"><path d="M-20 92 C 240 22, 430 122, 710 72 S 1170 12, 1460 62" stroke="#f4a7b9" stroke-width="5" fill="none" stroke-linecap="round"/><path d="M-20 104 C 240 34, 430 134, 710 84 S 1170 24, 1460 74" stroke="#e3171a" stroke-width="1.8" fill="none" stroke-dasharray="2 10" stroke-linecap="round"/></svg>
  <div class="in">
    <div class="logowrap">
      <img class="logo" src="logo-icon-t-sm.png" srcset="logo-icon-t-sm.png 480w, logo-icon-t.png 1254w" sizes="(max-width: 720px) 230px, 460px" alt="%(name)s ロゴ。板チョコを抱える白狐" width="480" height="480" fetchpriority="high">
    </div>
    <div class="copy">
      <p class="eyebrow">%(name)s</p>
      <h1 id="hero-h">バレンタインって、<br><em>こんなに楽しい。</em></h1>
      <p class="sub">ひとりでも、友達や家族とでも。<br>知らなかった味やお店、楽しみ方に出会う一日。</p>
      <p class="tag">十人十色のバレンタイン</p>

      <div class="ticket-wrap">
        <div class="ticket" role="group" aria-label="開催予定の日時と会場">
          <div class="stub"><span class="lbl">開催予定</span><span class="free">入場無料</span></div>
          <div class="tbody">
            <div class="date"><span class="big">2.14</span><span class="dow">SUN<small>2027年・日曜日</small></span></div>
            <p class="meta">2027年2月14日（日）<b>10:00〜20:00</b><br>%(venue_short)s<span style="white-space:nowrap">（山口市湯田温泉）</span><br>入場無料・出入り自由</p>
          </div>
        </div>
      </div>

      <div class="btns">
        <a class="btn" href="enjoy.html">来場案内を見る <span class="arr" aria-hidden="true">→</span></a>
        <p class="count" id="count" hidden>開催予定日まで<span class="num">あと<b id="days">--</b>日</span></p>
      </div>
      <p class="note">山口市・湯田温泉で開くバレンタインのチョコイベントです。現在、開催に向けて会場・内容を調整しています。正式な開催情報は、決まり次第このページでお知らせします。商品・有料体験には別途料金がかかります。</p>
    </div>
  </div>
</section>

<div class="ribbon-clip" aria-hidden="true"><div class="ribbon"><div class="track">%(ribbon)s%(ribbon)s</div></div></div>

<section class="purpose" aria-labelledby="purpose-h">
  <div class="in">
    %(purpose_head)s
    <div class="goals">
      <a class="goal main" href="enjoy.html"><span class="ico">%(i_visit)s</span><span class="k">楽しみ方・アクセス</span><b>来場を考えている方</b><p>当日の楽しみ方、会場とアクセス、雨の日の案内。来場は申込み不要です。</p><span class="go">来場案内へ →</span></a>
      <a class="goal" href="booth.html"><span class="ico">%(i_shop)s</span><span class="k">出店のかたち・料金・設備</span><b>出店したい方</b><p>募集する出店のかたちと出店料（通常ブース無料）、学生団体やお店の出店のしかた。</p><span class="go">出店の案内へ →</span></a>
      <a class="goal" href="timetable.html#perform"><span class="ico">%(i_stage)s</span><span class="k">出演条件・募集の流れ</span><b>出演したい方</b><p>出演時間の基本、出演料（無料）、ステージ企画を運営したい団体の相談。</p><span class="go">出演の案内へ →</span></a>
      <a class="goal" href="contact.html#support"><span class="ico">%(i_help)s</span><span class="k">協賛・物品・展示・運営</span><b>協力・協賛を考えている方</b><p>協賛、物品・設備の協力、展示の提供、企画運営など、関わり方のご相談。</p><span class="go">協力の相談へ →</span></a>
    </div>
  </div>
</section>

<section class="facts" aria-labelledby="facts-h">
  <div class="in">
    <h2 class="sr" id="facts-h">イベント概要</h2>
    <ul>
      <li><span class="k">日時 <span class="badge plan">予定</span></span><span class="v">2027年2月14日（日）<small>10:00〜20:00</small></span></li>
      <li><span class="k">会場 %(venue_badge)s</span><span class="v">%(venue_short)s<small>山口市湯田温泉5-2-15</small></span></li>
      <li><span class="k">入場</span><span class="v">無料・出入り自由<small>商品・有料体験には別途料金がかかります</small></span></li>
      <li><span class="k">主催%(cohost_k)s</span><span class="v"><span class="nw">やまぐちチョコっちゃフェスタ</span><span class="nw">実行委員会</span>%(cohost_fact)s</span></li>
    </ul>
    <p class="fnote">会場範囲・会場内の案内図・アクセスは、確認ができた情報から順次お知らせします。</p>
  </div>
</section>

<section class="sec about" aria-labelledby="about-h">
  <div class="in">
    %(about_head)s
    <div class="concept-wrap"><div class="concept">
      <svg class="bow" viewBox="0 0 84 60" aria-hidden="true" focusable="false"><g stroke="#5a2a17" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"><path d="M40 30L28 56l7-3 4 6 4-27z" fill="#bd1619"/><path d="M44 30l12 26-7-3-4 6-4-27z" fill="#bd1619"/><path d="M42 28C30 8 6 6 10 24c3 12 20 10 32 4z" fill="#e3171a"/><path d="M42 28C54 8 78 6 74 24c-3 12-20 10-32 4z" fill="#e3171a"/><rect x="36" y="22" width="12" height="13" rx="4" fill="#bd1619"/></g><path d="M16 21c4-6 12-7 19-1M68 21c-4-6-12-7-19-1" stroke="#f4a7b9" stroke-width="2.2" fill="none" stroke-linecap="round"/></svg>
      <p class="catch">バレンタインって、<em>こんなに楽しい。</em></p>
      <p>知らなかった味やお店、思いがけないチョコの楽しみ方に出会う一日を、学生・お店・地域のみなさんとつくります。</p>
      <p>自分へのごほうび、誰かへの感謝、友達や家族と過ごす時間。ひとりでも、通りがかりでも、自分らしい「十人十色のバレンタイン」を見つけてみませんか。</p>
    </div></div>
    <div class="trio">
      <div class="card"><div class="ic" aria-hidden="true">十</div><h3>十人十色のバレンタイン</h3><p>自分へのごほうびも、誰かへの感謝も、友達や家族と過ごす時間も。それぞれの楽しみ方で過ごせる一日をめざしています。</p></div>
      <div class="card"><div class="ic" aria-hidden="true">×</div><h3>学生・お店・地域でつくる</h3><p>学生団体や地域のお店が考える「バレンタインやチョコの楽しみ方」を、商品・飾りつけ・体験などで持ち寄る場をつくります。</p></div>
      <div class="card"><div class="ic" aria-hidden="true">山</div><h3>山口とチョコの背景</h3><p>山口商工会議所は、2018年の家計調査で山口市のチョコレートなどへの支出が全国上位となったことを、地域のチョコレート企画の背景として紹介しています。私たちは、そのつながりを知り、山口のお店やチョコの新しい楽しみ方に出会う機会をつくりたいと考えています。</p></div>
    </div>
  </div>
</section>

<div class="stripe" aria-hidden="true"></div>

<section class="sec" aria-labelledby="ways-h">
  <div class="in">
    %(ways_head)s
    <div class="ways">
      <a class="way big" href="enjoy.html#way-1"><span class="big-no" aria-hidden="true">01</span><span class="wrap-ribbon" aria-hidden="true"></span><span class="num">01</span><h3>チョコやスイーツ、チョコに合う食事・飲み物との出会い <span class="badge prep">準備中</span></h3><p>知らなかった味やお店に出会える場をめざしています。出店者は決まり次第、楽しみ方のページで紹介します。商品には別途料金がかかります。</p><span class="more">くわしく見る →</span></a>
      <a class="way" href="enjoy.html#way-2"><span class="num">02</span><h3>感謝を伝える贈り物や小物づくり <span class="badge prep">準備中</span></h3><p>自分へのごほうびや、誰かへの感謝に。</p><span class="more">くわしく見る →</span></a>
      <a class="way" href="enjoy.html#way-3"><span class="num">03</span><h3>学生や地域の団体による演奏・ダンス <span class="badge prep">準備中</span></h3><p>出演団体と時間は、決まり次第楽しみ方のページのステージの予定でお知らせします。</p><span class="more">くわしく見る →</span></a>
      <a class="way" href="enjoy.html#way-4"><span class="num">04</span><h3>世界のバレンタインやチョコ文化を知る展示 <span class="badge prep">準備中</span></h3><span class="more">くわしく見る →</span></a>
    </div>
    <p class="ways-note"><span class="badge tbd">検討中</span>%(ways_note)s出店者・内容・時間は、決まり次第お知らせします。</p>
    %(ph_1)s
    <div class="btns"><a class="btn ghost" href="enjoy.html">当日の楽しみ方をくわしく見る <span class="arr" aria-hidden="true">→</span></a></div>
  </div>
</section>

<section class="sec" id="news" aria-labelledby="news-h">
  <div class="in">
    %(news_head)s
    <ul class="news">
%(news_cohost)s%(news_open)s      <li><time datetime="2026-11-29">2026.11.29</time><span class="badge plan">更新</span><p>出店・出演の確定までの流れと日程を更新しました。合意のご返信の期限は、第1回が12月23日（水）、第2回が2027年1月9日（土）です。出店・出演の条件は<a class="txtlink" href="guide.html">「出店・出演のご案内」</a>にまとめました。11月24日のお知らせの「参加規約」は、この資料に含まれます。</p></li>
      <li><time datetime="2026-11-24">2026.11.24</time><span class="badge soon">募集予定</span><p>出店・出演の申込受付は、2026年11月29日（日）12:00〜12月27日（日）23:59 です。参加規約と専用申込フォームは、受付開始にあわせて<a class="txtlink" href="join.html">申込みのページ</a>に掲載します。</p></li>
      <li><time datetime="2026-11-24">2026.11.24</time><span class="badge plan">更新</span><p>出店料・出演料が決まりました。ステージ出演料は無料（第2ステージを設置する場合も無料）、通常ブースの出店料は無料、キッチンカーは1台5,000円（1団体1台まで）です。出店・出演の条件と申込みの流れも更新しました。</p></li>
    </ul>
  </div>
</section>

<section class="sec tight cream" aria-label="会場と主催">
  <div class="in two">
    <div class="card">
      <h2 class="sub-head">会場・アクセス</h2>
      <dl>
        <dt>%(venue_dt)s</dt><dd>%(venue_dd)s</dd>
        <dt>住所</dt><dd>山口県山口市湯田温泉5-2-15</dd>
        <dt>最寄り駅</dt><dd>JR山口線 湯田温泉駅</dd>
      </dl>
      <div class="acts"><a class="btn ghost sm" href="access.html">アクセスを見る →</a></div>
    </div>
    <div class="card">
      <h2 class="sub-head">主催・お問い合わせ</h2>
      <dl>
        <dt>主催</dt><dd>%(org)s</dd>%(cohost_dl)s
        <dt>メール</dt><dd><a class="txtlink" href="mailto:%(mail)s">%(mail)s</a></dd>
        <dt>Instagram</dt><dd><a class="txtlink" href="%(ig)s" target="_blank" rel="noopener">%(ig_name)s</a></dd>
      </dl>
      <div class="acts"><a class="btn ghost sm" href="contact.html">お問い合わせ・協力 →</a></div>
    </div>
  </div>
</section>
</main>
''' % dict(ph_1=ph('出店者・出演団体の紹介','決まり次第、ここに掲載します。'), news_open=NEWS_OPEN, news_cohost=NEWS_COHOST, cohost_fact=COHOST_FACT, cohost_k=COHOST_K, cohost_dl=COHOST_DL, venue_short=VENUE_SHORT, venue_badge=VENUE_BADGE, venue_dt=VENUE_DT, venue_dd=VENUE_DD, ways_note=WAYS_NOTE, name=NAME, org=ORG, mail=MAIL, ig=IG, ig_name=IG_NAME, ribbon=ribbon, upd_iso=UPD_ISO, upd_dot=UPD_DOT,
           i_visit=ICON['visit'], i_shop=ICON['shop'], i_stage=ICON['stage'], i_help=ICON['help'],
           purpose_head=sec_head('FIND', 'あなたの目的から探す', hid='purpose-h'),
           about_head=sec_head('ABOUT', 'チョコっちゃ‼フェスタって？', hid='about-h'),
           ways_head=sec_head('ENJOY', 'こんな楽しみ方を準備しています', '想像しやすい例を4つ紹介します。内容は決まり次第、楽しみ方のページでお知らせします。', hid='ways-h'),
           news_head=sec_head('NEWS', 'お知らせ・更新情報', hid='news-h')))

# =====================================================================
# 楽しみ方（来場者向け）
# =====================================================================
PAGES['enjoy.html'] = (head('enjoy.html', '当日の楽しみ方（チョコ・スイーツ・ステージ）｜%s' % NAME,
    '山口市・湯田温泉のバレンタインイベントに来場を考えている方へ。入場無料・出入り自由。チョコやスイーツとの出会い、贈り物づくり、演奏・ダンス、チョコ文化の展示を準備中。ステージの予定、出店者の紹介、BINGOとチョコまき、来場前の案内。'), 'enjoy', '''
<main id="main">
<section class="sec" aria-labelledby="page-h">
  <div class="in">
    %(h)s
    <div class="ways">
      <div class="way big" id="way-1"><span class="big-no" aria-hidden="true">01</span><span class="wrap-ribbon" aria-hidden="true"></span><span class="num">01</span><h3>チョコやスイーツ、チョコに合う食事・飲み物との出会い <span class="badge prep">準備中</span></h3><p>知らなかった味やお店に出会える場をめざしています。出店者は決まり次第、このページで紹介します。商品には別途料金がかかります。</p></div>
      <div class="way" id="way-2"><span class="num">02</span><h3>感謝を伝える贈り物や小物づくり <span class="badge prep">準備中</span></h3><p>自分へのごほうびや、誰かへの感謝に。</p></div>
      <div class="way" id="way-3"><span class="num">03</span><h3>学生や地域の団体による演奏・ダンス <span class="badge prep">準備中</span></h3><p>出演団体と時間は、決まり次第このページのステージの予定でお知らせします。</p></div>
      <div class="way" id="way-4"><span class="num">04</span><h3>世界のバレンタインやチョコ文化を知る展示 <span class="badge prep">準備中</span></h3></div>
    </div>
    <p class="ways-note"><span class="badge tbd">検討中</span>%(ways_note)s出店者・内容・時間は、決まり次第お知らせします。</p>
  </div>
</section>

<div class="stripe" aria-hidden="true"></div>

<section class="sec cream" id="stage" aria-labelledby="stage-h">
  <div class="in">
    %(h_stage)s
    <div class="two">
      <div class="card">
        <h3>タイムテーブル <span class="badge prep">準備中</span></h3>
        <p>開催時間は 10:00〜20:00 の予定です。ステージの番組と時間は、出演団体と内容が決まり次第ここでお知らせします。</p>
        %(ph_tt)s
      </div>
      <div class="card">
        <h3>ステージで予定していること</h3>
        %(stage_plan)s
        %(ph_perf)s
        <p class="xref">出演を考えている団体の方は <a class="txtlink" href="timetable.html#perform">ステージ・出演</a> のページへ。</p>
      </div>
    </div>
  </div>
</section>

<section class="sec" id="shops" aria-labelledby="shops-h">
  <div class="in">
    %(h_shops)s
    %(ph_shops)s
    <p class="xref">出店を考えている方は <a class="txtlink" href="booth.html">ブース・出店</a> のページへ。</p>
  </div>
</section>

<section class="sec cream" aria-labelledby="bingo-h">
  <div class="in">
    %(h2)s
    <div class="two">
      <div class="card"><h3>BINGO <span class="badge prep">準備中</span></h3><p>BINGOは、お買い物と連動した企画として準備中です。参加方法・カードの受取条件・景品は、決まり次第ご案内します。</p></div>
      <div class="card"><h3>チョコまき <span class="badge prep">準備中</span></h3><p>チョコまきも準備中です。実施方法は安全を確認して決定します。</p></div>
    </div>
  </div>
</section>

<section class="sec" aria-labelledby="before-h">
  <div class="in">
    %(h3)s
    <div class="three">
      <div class="card"><h3>入場</h3><p>入場無料・出入り自由です。来場に申込みは必要ありません。</p><p>商品・有料体験には別途料金がかかります。</p></div>
      <div class="card"><h3>会場と休憩</h3><p>%(venue_sent)s会場範囲・会場内の案内図・アクセスは、確認ができた情報から順次お知らせします。</p><p>出入りは自由です。ご来場の際は、公開する会場案内と当日の誘導に沿ってお入りください。休憩場所も確定後にご案内します。</p><div class="acts"><a class="btn ghost sm" href="access.html">会場・アクセス →</a></div></div>
      <div class="card"><h3>雨の日</h3><p>通常の雨天時も開催する方針です。天候により、場所や内容を変更・縮小・中止する場合があります。変更情報はこのHPと公式Instagramでお知らせします。</p><div class="acts"><a class="btn ghost sm" href="faq.html">よくある質問 →</a></div></div>
    </div>
  </div>
</section>
</main>
%(next)s
''' % dict(h=sec_head('ENJOY', '当日の楽しみ方', 'こんな楽しみ方を準備しています。内容・出店者・時間は、決まり次第このページでお知らせします。', tag='h1', hid='page-h'),
           h_stage=sec_head('STAGE', 'ステージの予定', hid='stage-h'),
           ph_tt=ph('タイムテーブル','出演団体と時間が決まり次第、ここに掲載します。'),
           ph_perf=ph('出演団体の紹介','決まり次第、ここに掲載します。'), ways_note=WAYS_NOTE, stage_plan=STAGE_PLAN, venue_sent=VENUE_SENT,
           h_shops=sec_head('SHOPS', '出店者の紹介', hid='shops-h'),
           ph_shops=ph('出店者の紹介','決まり次第、ここに掲載します。'),
           h2=sec_head('EVENT', 'BINGOとチョコまき', hid='bingo-h'),
           h3=sec_head('BEFORE YOU GO', '来場の前に', hid='before-h'),
           next=nextstep([('access.html', '地図と最寄り駅', '会場・アクセス'), ('faq.html', '入場料・雨の日など', 'よくある質問'), ('join.html', '出店・出演したい方', '出店・出演の申込み・料金')])))

# =====================================================================
# ステージ・出演
# =====================================================================
PAGES['timetable.html'] = (head('timetable.html', 'ステージ・出演（出演募集）｜%s' % NAME,
    '山口市のバレンタインイベントのステージに出演したい方への案内。ステージ出演料は無料（第2ステージを設置する場合も無料）。出演は1団体1枠、15分＋転換5分が基本。申込受付は2026年11月29日〜12月27日。'), 'timetable', '''
<main id="main">
<section class="sec" id="perform" aria-labelledby="page-h">
  <div class="in">
    %(h)s
    <div class="two">
      <div class="card">
        <h3>出演の基本</h3>
        <p>出演は1団体1枠で、1枠は15分＋転換5分を基本に調整します。複数のバンド・チームがあるサークルも、サークル全体で1枠です（2組目以降は、締切後に空きがあればご相談します）。演奏・ダンスなどの活動発表に加え、来場者向けの企画を運営する団体の相談も歓迎します。</p>
        <p>舞台は段差のない平面で、広さは現時点で8m×4m程度の予定です（より広く使いたい場合はご相談ください）。出演人数は、現時点で最大10人程度です。リハーサルは前日2月13日（土）と当日の開場前に行います。</p>
      </div>
      <div class="card">
        <h3>第2ステージ <span class="badge tbd">検討中</span></h3>
        <p>第2ステージは、申込状況を見て設置を判断します。設置する場合も出演料は無料です。利用施設・設備は決まり次第ご案内します。</p>
      </div>
    </div>
    <div class="card" style="margin-top:22px">
      <h3>ステージで予定していること</h3>
      <p class="lead-p" style="margin-bottom:6px">出演団体の発表のほかに、こんな企画を予定・検討しています。</p>
      %(stage_plan)s
    </div>
    <p class="note-box" style="margin-top:22px">当日のタイムテーブルと出演団体の紹介は、<a class="txtlink" href="enjoy.html#stage">当日の楽しみ方</a>のページでご案内します。</p>
  </div>
</section>

<div class="stripe" aria-hidden="true"></div>

<section class="sec cream" aria-labelledby="fee-h">
  <div class="in">
    %(h2)s
    %(fees)s
    <div class="apply">
      <div class="tx"><h3>出演の申込み <span class="badge soon">%(lbl)s</span></h3><p>申込受付は2026年11月29日（日）12:00〜12月27日（日）23:59です。%(guide_sent)s出演の相談は、メールまたは公式InstagramのDMで受け付けています。</p></div>
      <a class="btn" href="join.html">申込みの流れを見る <span class="arr" aria-hidden="true">→</span></a>
    </div>
  </div>
</section>
</main>
%(next)s
''' % dict(lbl=LBL_APPLY, guide_sent=GUIDE_SENT, stage_plan=STAGE_PLAN, h=sec_head('STAGE', 'ステージ・出演', '出演したい方への案内です。くわしい条件は、%sでご確認ください。' % GUIDE_A, tag='h1', hid='page-h'),
           h2=sec_head('FEE', '出演料', hid='fee-h'),
           fees=fees(['stage', 'plan'], notes='stage'),
           next=nextstep([('join.html', '相談・申込み・料金', '出店・出演の申込み・料金'), (mailto('ステージ出演の相談'), 'メールで相談', MAIL), ('booth.html', 'ブースを出したい方', 'ブース・出店')])))

# =====================================================================
# 出店
# =====================================================================
PAGES['booth.html'] = (head('booth.html', 'ブース・出店（出店募集）｜%s' % NAME,
    '山口市のバレンタイン チョコイベントに出店したい方への案内。学生団体やお店の出店を募集します。山口県外のお店も歓迎。店舗単独の出店も可能。通常ブースの出店料は無料、キッチンカーは1台5,000円（1団体1台まで）。出店は原則1団体1区画。'), 'booth', '''
<main id="main">
<section class="sec" aria-labelledby="page-h">
  <div class="in">
    %(h)s
    <div class="card" style="max-width:860px;margin:0 auto">
      <h2 class="sub-head">出店のかたち <span class="badge new">%(lbl_s)s</span></h2>
      <p class="lead-p">学生団体やお店の出店を募集します。山口県外のお店も歓迎します。店舗単独の出店も可能です。学生が主体となる売場では、商品の仕入れや委託販売先の相談も受け付けます。</p>
      <p class="lead-p">出店せずに、商品の委託販売だけを希望する店舗も申し込めます。参加料は無料です（受託する団体への手数料があります。割合は受託する団体と相談して決めます）。責任者が会場に来る必要はありませんが、開催時間中（2月14日（日）10:00〜20:00）はすぐ連絡が取れるようにしてください。</p>
      <p class="lead-p">相手の団体は、実行委員会がマッチングします（成立はお約束できません）。自団体の商品は出さず、ほかの店舗・団体の商品を預かって売る（受託販売だけの）出店もできます。出店料は無料です。</p>
      <p class="lead-p">各団体が考える「バレンタインやチョコの楽しみ方」を、商品・飾りつけ・体験などで教えてください。</p>
    </div>
  </div>
</section>

<section class="sec cream" aria-labelledby="types-h">
  <div class="in">
    %(h2)s
    <ul class="pieces">
      <li class="piece"><span class="n" aria-hidden="true">01</span><span class="t">調理を伴う飲食販売</span><p>会場で調理して提供する飲食の販売です。</p></li>
      <li class="piece"><span class="n" aria-hidden="true">02</span><span class="t">会場で調理しない飲食販売</span><p>既存の個包装菓子を仕入れる、店舗の商品を預かって販売するなど。預かる商品と受け取り方法は、マッチング後に実行委員会からご案内します（申込みの時点で品目を決めておく必要はありません）。</p></li>
      <li class="piece"><span class="n" aria-hidden="true">03</span><span class="t">物販</span><p>食品以外の商品の販売です。</p></li>
      <li class="piece"><span class="n" aria-hidden="true">04</span><span class="t">体験</span><p>同じブースで食品（包装済みのお菓子を含む）を売る・配る場合は、食品を扱う区画として申し込んでください。</p></li>
      <li class="piece"><span class="n" aria-hidden="true">05</span><span class="t">非販売展示</span><p>販売を行わない展示です。</p></li>
    </ul>
    <ul class="bullets" style="margin-top:22px">
      <li>「会場で調理しない飲食販売」は、既存の個包装菓子を仕入れる、店舗の商品を預かって販売するなどです。体験と同じブースで食品（包装済みのお菓子を含む）を売る・配る場合は、食品を扱う区画として申し込んでください。</li>
      <li>必要な設備・保管方法・販売主体などを事前に確認します。</li>
      <li>出店は原則1団体1区画です。ステージ1枠との両方に申し込めます。2区画目以降は、締切後に空きがあればご相談します。</li>
      <li>キッチンカーは1台5,000円で、1団体1台までです。通常出演・ステージ企画運営は<a class="txtlink" href="timetable.html#perform">出演のページ</a>でご案内します。</li>
      <li>来場者自身が食品を調理する体験は行いません。</li>
    </ul>
  </div>
</section>

<section class="sec" aria-labelledby="fee-h">
  <div class="in">
    %(h3)s
    %(fees)s
    <div class="apply">
      <div class="tx"><h3>出店の申込み <span class="badge soon">%(lbl)s</span></h3><p>申込受付は2026年11月29日（日）12:00〜12月27日（日）23:59です。%(guide_sent)s出店の相談は、メールまたは公式InstagramのDMで受け付けています。</p></div>
      <a class="btn" href="join.html">申込みの流れを見る <span class="arr" aria-hidden="true">→</span></a>
    </div>
  </div>
</section>
</main>
%(next)s
''' % dict(lbl=LBL_APPLY, lbl_s=LBL_SCHED, guide_sent=GUIDE_SENT, h=sec_head('BOOTH', 'ブース・出店', '出店したい方への案内です。募集する出店のかたちと出店料をご案内します。くわしい条件は、%sでご確認ください。' % GUIDE_A, tag='h1', hid='page-h'),
           h2=sec_head('TYPES', '募集する出店のかたち', hid='types-h'),
           h3=sec_head('FEE', '出店料', hid='fee-h'),
           fees=fees(['booth', 'car', 'exhibit', 'consign', 'entrust'], notes='booth'),
           next=nextstep([('join.html', '相談・申込み・料金', '出店・出演の申込み・料金'), (mailto('出店の相談'), 'メールで相談', MAIL), ('timetable.html#perform', 'ステージに出たい方', 'ステージ・出演')])))

# =====================================================================
# 出店・出演の申込み・料金
# =====================================================================
PAGES['join.html'] = (head('join.html', '出店・出演の申込み・料金｜%s' % NAME,
    '山口市・湯田温泉で2027年2月14日に開催予定のチョコイベントに、出店・出演を考えている方への案内。申込受付は2026年11月29日12:00〜12月27日23:59。相談窓口、申込みから確定までの流れ、出店料・出演料。'), 'join', '''
<main id="main">
<section class="sec" aria-labelledby="page-h">
  <div class="in">
    %(h)s
    <div class="desks">
      <div class="desk">
        <h3>出店・出演の相談</h3>
        <p>メールまたは公式InstagramのDMへ。</p>
        <div class="acts"><a class="btn sm" href="%(m_consult)s">メールで相談する</a><a class="btn sm ghost" href="%(ig)s" target="_blank" rel="noopener">InstagramでDMを送る</a></div>
      </div>
      <div class="desk">
        <h3>正式な申込み <span class="badge soon">%(lbl)s</span></h3>
        <p>申込受付は<b>2026年11月29日（日）12:00〜12月27日（日）23:59</b>です。%(guide_a)sをお読みのうえ、専用申込フォームからお申し込みください。</p>
        %(ph_5)s
      </div>
    </div>
    <p class="note-box" style="margin-top:22px">%(privacy_note)s協賛者への名簿の自動提供は行いません。詳しい取扱いは<a class="txtlink" href="contact.html#privacy">「個人情報について」</a>をご確認ください。</p>
  </div>
</section>

<div class="stripe" aria-hidden="true"></div>

<section class="sec cream" aria-labelledby="flow-h">
  <div class="in">
    %(h2)s
    <div class="flow-wrap">
      <ol class="flow">
        <li>出店・出演のご案内を確認</li><li>専用フォーム送信</li><li>内容・設備の相談</li><li>結果の通知（メール）</li><li>合意の返信と必要な入金</li><li>出店・出演の確定</li>
      </ol>
    </div>
    <p class="note-box" style="margin-top:22px"><b>フォームの送信だけでは出店・出演は確定しません。</b>主催からメールで結果をお知らせし、合意のご返信（第1回は12月23日（水）まで、第2回は2027年1月9日（土）まで）をいただいた時点で確定します。</p>
  </div>
</section>

<section class="sec" aria-labelledby="sched-h">
  <div class="in">
    %(h3)s
    <div class="card" style="max-width:860px;margin:0 auto">
      <ul class="list">
        <li><span class="badge soon">%(lbl_s)s</span><div><b>申込受付　2026年11月29日（日）12:00〜12月27日（日）23:59</b><span class="d">%(sched_d)s</span></div></li>
        <li><span class="badge plan">予定</span><div><b>結果の通知</b><span class="d">12月13日（日）までの申込みは12月16日（水）までに、12月14日（月）以降の申込みは12月29日（火）までに、責任者へメールでお知らせします。申込みの順番を基本に、学生団体やジャンルのバランスも考えて決めます。</span></div></li>
        <li><span class="badge plan">予定</span><div><b>合意の返信と紹介文・写真の提出</b><span class="d">第1回は12月23日（水）まで、第2回は2027年1月9日（土）までにご返信ください。ご返信いただいた時点で出店・出演が確定します。繰上げなどで個別にお知らせする場合は、その通知で期限をお示しします。</span></div></li>
        <li><span class="badge plan">予定</span><div><b>2027年1月15日（金）の締切</b><span class="d">キッチンカーの出店料の振込、食品の最終版とアレルゲンの一覧、ステージの音源・進行表・機材表の提出。</span></div></li>
      </ul>
    </div>
  </div>
</section>

<section class="sec cream" aria-labelledby="fees-h">
  <div class="in">
    %(h4)s
    %(fees)s
  </div>
</section>
</main>
%(next)s
''' % dict(ph_5=JOIN_APPLY, guide_a=GUIDE_A, lbl=LBL_APPLY, lbl_s=LBL_SCHED, sched_d=SCHED_D, privacy_note=PRIVACY_NOTE, h=sec_head('JOIN', '出店・出演の申込み・料金', '出店・出演・展示・企画運営を考えている方への案内です。来場に申込みは必要ありません。', tag='h1', hid='page-h'),
           h2=sec_head('FLOW', '申込みから出店・出演の確定まで', hid='flow-h'),
           h3=sec_head('SCHEDULE', '募集の日程', hid='sched-h'),
           h4=sec_head('FEE', '出店料・出演料', hid='fees-h'),
           m_consult=mailto('出店・出演の相談'), ig=IG,
           fees=fees(['booth', 'car', 'exhibit', 'stage', 'plan', 'consign', 'entrust']),
           i_shop=ICON['shop'], i_stage=ICON['stage'], i_help=ICON['help'],
           next=nextstep([('booth.html', '出店のかたちと出店料', 'ブース・出店'), ('timetable.html#perform', '出演時間と出演料', 'ステージ・出演'), ('contact.html', '主催と窓口', 'お問い合わせ・協力')])))

# =====================================================================
# 会場・アクセス
# =====================================================================
PAGES['access.html'] = (head('access.html', '会場・アクセス（湯田温泉こんこんパーク・山口市）｜%s' % NAME,
    '会場・アクセス。湯田温泉こんこんパーク（山口市湯田温泉5-2-15）を中心に開催を計画中です。会場範囲・会場内の案内図・アクセスは、確認ができた情報から順次お知らせします。'), 'access', '''
<main id="main">
<section class="sec access" aria-labelledby="page-h">
  <div class="in">
    %(h)s
    <div class="box">
      <div class="mapframe">
        <iframe title="湯田温泉こんこんパーク周辺の地図" loading="lazy" referrerpolicy="no-referrer-when-downgrade"
          src="https://www.google.com/maps?q=%%E6%%B9%%AF%%E7%%94%%B0%%E6%%B8%%A9%%E6%%B3%%89%%E3%%81%%93%%E3%%82%%93%%E3%%81%%93%%E3%%82%%93%%E3%%83%%91%%E3%%83%%BC%%E3%%82%%AF&amp;z=16&amp;output=embed"></iframe>
      </div>
      <div class="info">
        <div class="card">
          <h2 class="nm">湯田温泉こんこんパーク <span class="badge plan">%(venue_lbl)s</span></h2>
          <dl>
            <dt>住所</dt><dd>山口県山口市湯田温泉5-2-15</dd>
            <dt>最寄り駅</dt><dd>JR山口線 湯田温泉駅</dd>
            <dt>お車で</dt><dd>駐車場のご案内は決まり次第お知らせします。なるべく公共交通機関をご利用ください。</dd>
          </dl>
          <div class="acts"><a class="btn sm ghost" href="https://www.google.com/maps/search/?api=1&amp;query=%%E6%%B9%%AF%%E7%%94%%B0%%E6%%B8%%A9%%E6%%B3%%89%%E3%%81%%93%%E3%%82%%93%%E3%%81%%93%%E3%%82%%93%%E3%%83%%91%%E3%%83%%BC%%E3%%82%%AF" target="_blank" rel="noopener">地図アプリで開く（Googleマップ） <span class="arr" aria-hidden="true">↗</span></a><a class="btn sm ghost" href="https://konkon-park.com/" target="_blank" rel="noopener">施設の公式サイト →</a></div>
        </div>
        <div class="card">
          <h2 class="nm">会場の使い方</h2>
          <dl>
            <dt>入口</dt><dd>出入りは自由です。ご来場の際は、公開する会場案内と当日の誘導に沿ってお入りください。</dd>
            <dt>休憩</dt><dd>休憩場所も確定後にご案内します。</dd>
            <dt>雨の日</dt><dd>通常の雨天時も開催する方針です。天候により、場所や内容を変更・縮小・中止する場合があります。</dd>
          </dl>
        </div>
      </div>
    </div>
    %(ph_map)s
  </div>
</section>
</main>
%(next)s
''' % dict(ph_map=ph('会場内の案内図・駐車場','確認ができた情報から、ここに掲載します。'), venue_lbl=('会場（%s）' % CO['status'] if CO['status'] else '会場') if CO else '予定会場', h=sec_head('ACCESS', '会場・アクセス', ('湯田温泉こんこんパークとの共催で開催を予定しています。' if CO else 'こんこんパークを中心に開催を計画しています。') + '会場範囲・会場内の案内図・アクセスは、確認ができた情報から順次お知らせします。', tag='h1', hid='page-h'),
           next=nextstep([('enjoy.html', '来場者向けの案内', '当日の楽しみ方'), ('faq.html', '入場料・雨の日など', 'よくある質問'), ('contact.html', '主催と窓口', 'お問い合わせ・協力')])))

# =====================================================================
# よくある質問
# =====================================================================
FAQ = [
 ('どんなイベントですか？', [('山口市・湯田温泉こんこんパークで、' if CO else '山口市・湯田温泉のこんこんパークを中心に、') + '2027年2月14日（日）の開催を予定しているバレンタインのチョコレートイベントです。' + ('主催は%s、共催は%s%sです。' % (ORG, CO['name'], '（%s）' % CO['status'] if CO['status'] else '') if CO else '') + 'チョコやスイーツの出店、贈り物づくり、学生や地域の団体のステージ、チョコ文化の展示などを準備しています。入場無料・出入り自由です。']),
 ('入場料はかかりますか？', ['入場は無料で、出入り自由です。商品・有料体験には別途料金がかかります。', 'BINGOは、お買い物と連動した企画として準備中です。参加方法・カードの受取条件・景品は、決まり次第ご案内します。']),
 ('子どもも楽しめますか？', ['ひとりでも、友達や家族とでも楽しめる一日をめざして準備しています。チョコまきなどの企画の参加方法は、安全を確認したうえで決まり次第お知らせします。']),
 ('雨が降ったら中止ですか？', ['通常の雨天時も開催する方針です。天候により、場所や内容を変更・縮小・中止する場合があります。変更情報はこのHPと公式Instagramでお知らせします。']),
 ('駐車場はありますか？', ['駐車場のご案内は決まり次第お知らせします。なるべく公共交通機関をご利用ください。']),
 ('支払いは何が使えますか？', ['各ブースによって異なります。決まり次第、出店者紹介とあわせて掲載します。']),
 ('お酒はありますか？', ['決まり次第お知らせします。20歳未満の方への提供はいたしません。']),
 ('学生じゃなくても出店できますか？', ['はい。学生団体やお店の出店を募集します。店舗単独の出店も可能で、山口県外のお店も歓迎します。出店は原則1団体1区画、キッチンカーは1団体1台まで（1台5,000円）です。']),
 ('出店・出演の申込みはいつからですか？', ['出店・出演の申込受付は2026年11月29日（日）12:00〜12月27日（日）23:59です。' + GUIDE_SENT, '出店・出演の相談は、<a class="txtlink" href="%s">メール</a>または<a class="txtlink" href="%s" target="_blank" rel="noopener">公式InstagramのDM</a>で相談を受け付けています。' % (mailto('出店・出演の相談'), IG)]),
 ('フォームを送れば出店・出演は確定しますか？', ['フォームの送信だけでは出店・出演は確定しません。主催から連絡し、条件を確認します。くわしくは<a class="txtlink" href="join.html#flow-h">申込みから出店・出演の確定までの流れ</a>をご覧ください。第1回の通知は12月23日（水）まで、第2回の通知は2027年1月9日（土）までに合意をご返信いただいた時点で確定します。']),
 ('協力・協賛をしたいのですが。', ['協賛、物品・設備の協力、展示の提供、企画運営など、関わり方をご相談ください。<a class="txtlink" href="contact.html#support">協力・協賛のご相談</a>からご連絡いただけます。']),
]
faq_html = '\n'.join('    <details><summary>%s</summary><div class="a">%s</div></details>' % (q, ''.join('<p>%s</p>' % a for a in ans)) for q, ans in FAQ)
PAGES['faq.html'] = (head('faq.html', 'よくある質問｜%s' % NAME,
    '山口市のバレンタイン チョコイベント「やまぐちチョコっちゃ‼フェスタ」のよくある質問。入場料、子ども連れ、雨の日、駐車場、出店・出演の申込み時期、フォーム送信と確定の違い、協力・協賛の相談など。'), 'faq', '''
<main id="main">
<section class="sec faq" aria-labelledby="page-h">
  <div class="in">
    %(h)s
%(faq)s
  </div>
</section>
</main>
%(next)s
''' % dict(h=sec_head('FAQ', 'よくある質問', tag='h1', hid='page-h'), faq=faq_html,
           next=nextstep([('enjoy.html', '来場者向けの案内', '当日の楽しみ方'), ('join.html', '相談・申込み・料金', '出店・出演の申込み・料金'), ('contact.html', '主催と窓口', 'お問い合わせ・協力')])))

# =====================================================================
# お問い合わせ・協力
# =====================================================================
PAGES['contact.html'] = (head('contact.html', 'お問い合わせ・協力｜%s' % NAME,
    'お問い合わせ・協力の相談窓口。主催：%s。メールまたは公式InstagramのDMへ。協賛、物品・設備の協力、展示の提供、企画運営のご相談。' % ORG), 'contact', '''
<main id="main">
<section class="sec contact-top" aria-labelledby="page-h">
  <div class="in">
    %(h)s
    <div class="cts">
      <div class="ct"><span class="k">主催</span><span class="v">%(org)s</span></div>%(cohost_ct)s
      <div class="ct"><span class="k">代表</span><span class="v">日髙聖一朗</span></div>
      <div class="ct wide"><span class="k">お問い合わせ（メール）</span><span class="v"><a href="mailto:%(mail)s">%(mail)s</a></span><span class="d">出店・出演に関するご相談も、こちらへお寄せください。申込みは<a class="txtlink" href="join.html">申込みのページ</a>から。</span></div>
      <div class="ct wide"><span class="k">公式Instagram</span><span class="v"><a href="%(ig)s" target="_blank" rel="noopener">%(ig_name)s</a></span><span class="d">公式InstagramのDMでもご相談いただけます。</span></div>
    </div>
  </div>
</section>


<section class="sec cream" id="support" aria-labelledby="support-h">
  <div class="in">
    %(h2)s
    <ul class="support-ways">
      <li><svg class="sw-ic" viewBox="0 0 32 32" fill="none" stroke="#5a2a17" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M16 27s-10-6.2-10-13a5.6 5.6 0 0 1 10-3.4A5.6 5.6 0 0 1 26 14c0 6.8-10 13-10 13z" fill="#fde9ee"/></svg>協賛</li>
      <li><svg class="sw-ic" viewBox="0 0 32 32" fill="none" stroke="#5a2a17" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M5 10l11-5 11 5v12l-11 5-11-5z" fill="#fff4e6"/><path d="M5 10l11 5 11-5M16 15v12"/></svg>物品・設備の協力</li>
      <li><svg class="sw-ic" viewBox="0 0 32 32" fill="none" stroke="#5a2a17" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="5" y="6" width="22" height="18" rx="2" fill="#fff4e6"/><path d="M8 21l6-7 4 4 3-3 4 6"/><circle cx="21" cy="11" r="1.8"/><path d="M12 28h8"/></svg>展示の提供</li>
      <li><svg class="sw-ic" viewBox="0 0 32 32" fill="none" stroke="#5a2a17" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M7 28V5"/><path d="M7 6h16l-3.5 5L23 16H7" fill="#fde9ee"/></svg>企画運営</li>
    </ul>
    <div class="btns" style="justify-content:center"><a class="btn" href="%(m_support)s">協力・協賛について相談する</a></div>
    %(ph_sup)s
  </div>
</section>

<section class="sec" id="privacy" aria-labelledby="privacy-h">
  <div class="in">
    %(h3)s
    <div class="card" style="max-width:860px;margin:0 auto">
      <p class="lead-p">%(privacy_lead)s協賛者への名簿の自動提供は行いません。</p>
      <p class="lead-p">このサイトでは、閲覧状況を把握し内容を改善するために、次のアクセス解析を利用しています。いずれも個人を特定する情報は収集しません。</p>
      <ul class="bullets" style="margin-top:12px">
        <li><b>Google アナリティクス</b>（Google LLC）：閲覧したページ、押したリンク、閲覧日時、おおよその地域、端末やブラウザの種類などが Google に送信されます。Cookie を使って同じ端末からの再訪問を区別します。IPアドレスは匿名化して扱います。Google の<a class="txtlink" href="https://policies.google.com/technologies/partner-sites?hl=ja" target="_blank" rel="noopener">データ利用の説明（外部サイト）</a></li>
        <li><b>Cloudflare Web Analytics</b>（Cloudflare, Inc.）：閲覧したページ、参照元、国、端末の種類が Cloudflare に送信されます。Cookie は使いません。</li>
      </ul>
      <p class="lead-p" style="margin-top:12px">収集した情報は、閲覧数や流入元の把握、サイトの改善にのみ使用します。</p>
      %(privacy_apply)s
    </div>
  </div>
</section>
</main>
%(next)s
''' % dict(h=sec_head('CONTACT', 'お問い合わせ・協力', '来場・出店・出演・取材・協力のご相談はこちらへ。', tag='h1', hid='page-h'),
           h2=sec_head('SUPPORT', '企画を一緒につくってくださる方へ', '協賛、物品・設備の協力、展示の提供、企画運営など、関わり方をご相談ください。協力内容やご紹介の方法は、個別に確認します。', hid='support-h'),
           privacy_apply=PRIVACY_APPLY_HTML, privacy_lead=PRIVACY_LEAD, h3=sec_head('PRIVACY', '個人情報について', hid='privacy-h'),
           org=ORG, cohost_ct=COHOST_CT, mail=MAIL, ig=IG, ig_name=IG_NAME, m_support=mailto('協力・協賛の相談'), ph_sup=(('<h3 class="sub-head" style="margin-top:28px">ご協賛・ご協力いただいている皆さま</h3>' + supporters_html()) if (SUPPORTERS and SUPPORTERS_LIVE) else ph('ご協力いただく皆さまの紹介','承諾をいただいた方から、ここと各ページの下部でご紹介します。')) + tiers_html(),
           next=nextstep([('join.html', '相談・申込み・料金', '出店・出演の申込み・料金'), ('enjoy.html', '来場者向けの案内', '当日の楽しみ方'), ('faq.html', '入場料・雨の日など', 'よくある質問')])))

# 印刷物向けの短いURL（例: chocotcha.jp/shiho）。目印付きのトップへ転送するだけのページ。検索には載せない
REDIRECTS = {
    'shiho': BASE + '?utm_source=shiho&utm_medium=print&utm_campaign=festa2027',
}
for name, target in REDIRECTS.items():
    os.makedirs(os.path.join(OUT, name), exist_ok=True)
    with open(os.path.join(OUT, name, 'index.html'), 'w', encoding='utf-8') as f:
        f.write('''<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><meta name="robots" content="noindex,nofollow">
<meta http-equiv="refresh" content="0;url=%(t)s"><link rel="canonical" href="%(b)s">
<title>%(n)s</title><script>location.replace("%(t)s")</script></head>
<body><p><a href="%(t)s">%(n)s 公式サイトへ移動します</a></p></body></html>
''' % dict(t=target, b=BASE, n=NAME))
    print('wrote', name + '/index.html')

def supporters_tiles():
    """全ページ下部の帯用: 区分の見出しを付けず、同じ大きさのロゴ（無ければ名称）を一列に並べる。並びは区分順→登録順"""
    tiles = []
    for key, _ in TIERS:
        for x in [x for x in SUPPORTERS if x['tier'] == key]:
            inner = ('<img src="%s" alt="%s" loading="lazy">' % (x['logo'], x['name'])) if x.get('logo') else ('<span class="sup-tile-name">%s</span>' % x['name'])
            # 会場（venue）は協賛ではないので rel="sponsored" を付けない
            rel = 'noopener' if x['tier'] in ('venue', 'cohost') else 'sponsored noopener'
            if x.get('url'):
                tiles.append('<li><a class="sup-tile" href="%s" target="_blank" rel="%s">%s<span class="sr">%s</span></a></li>' % (x['url'], rel, inner, x['name']))
            else:
                tiles.append('<li><div class="sup-tile flat">%s</div></li>' % inner)
    return '<ul class="sup-wall band">%s</ul><p class="sup-note">順不同・敬称略。ロゴ・名称は各社・各施設の許諾のもと掲載しています。</p>' % ''.join(tiles)

def supporters_band():
    """全ページのフッター直前に置く、ご協賛・ご協力の一覧（全区分）"""
    if not SUPPORTERS or not SUPPORTERS_LIVE: return ''
    return ('<section class="sec tight sup-band" id="supporters" aria-labelledby="sup-h"><div class="in">'
            '<h2 class="sr" id="sup-h">ご協賛・ご協力いただいている皆さま</h2>%s'
            '</div></section>') % supporters_tiles()

# =====================================================================
# 出店・出演のご案内（guide.html）
#   本文と見た目は tools/guide/guide_body.html・guide.css（実行委員会の見本をそのまま。文言は変えない）。
#   GUIDE_LIVE が False の間は生成しない（環境変数 CHOCO_PREVIEW=1 のときだけ確認用に生成）。
# =====================================================================
GUIDE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'guide')
def guide_page():
    body = open(os.path.join(GUIDE_DIR, 'guide_body.html'), encoding='utf-8').read().rstrip('\n')
    css = open(os.path.join(GUIDE_DIR, 'guide.css'), encoding='utf-8').read().strip()
    if not os.path.exists(os.path.join(OUT, 'guide.pdf')):  # PDF が置かれるまではボタンを出さない
        body = body.replace('<a class="ck-btn ck-btn-sub" href="guide.pdf">PDFで読む・印刷する</a>', '')
    extra = ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;500;700&display=swap">\n'
             '<style>\n%s\n.ck h1,.ck h2,.ck h3,.ck h4{font-family:inherit}\n.ck{padding-top:8px}\n@media (max-width:359px){.ck .ck-nw{white-space:normal}}\n'
             '/* サイト共通CSSの打ち消し（見本は素のブラウザ既定を前提にしている） */\n'
             '.ck :where(dl.ck-keys,dl.ck-ov,dl.ck-contact,.ck-bep-card dl){display:block;gap:0;font-size:inherit}\n'
             '.ck :where(dl.ck-keys,dl.ck-ov,dl.ck-contact,.ck-bep-card dl) :where(dt){color:inherit;font-weight:inherit}\n'
             '.ck :where(dt,dd){color:inherit}\n'
             '.ck :where(ol:not([class])){list-style:decimal;padding-left:1.6em;margin:.4em 0 0}\n'
             '.ck :where(ul:not([class])){list-style:disc;padding-left:1.4em;margin:.4em 0 0}\n'
             '.ck :where(footer){background:transparent;color:inherit;padding-bottom:0}\n'
             '.ck h3{font-size:19px}\n'
             '</style>' % css)
    h = head('guide.html', '出店・出演のご案内｜%s' % NAME,
             '山口市・湯田温泉で2027年2月14日に開催予定のチョコイベントに、出店・出演を検討している団体・店舗向けの資料。イベントの概要、参加の形と料金、申込みから当日までの流れ、決まり。',
             extra_head=extra)
    page = ('<main id="main">\n<section class="sec" style="padding-top:28px" aria-label="出店・出演のご案内">\n<div class="in">\n%s\n</div>\n</section>\n</main>\n%s\n'
            % (body, nextstep([('join.html', '相談・申込み・料金', '出店・出演の申込み・料金'), ('booth.html', '出店のかたちと出店料', 'ブース・出店'), ('timetable.html#perform', '出演時間と出演料', 'ステージ・出演')])))
    return (h, 'guide', page)
if GUIDE_LIVE or os.environ.get('CHOCO_PREVIEW'):
    PAGES['guide.html'] = guide_page()
elif os.path.exists(os.path.join(OUT, 'guide.html')):
    os.remove(os.path.join(OUT, 'guide.html')); print('removed guide.html (GUIDE_LIVE is False)')

for page, (h, key, body) in PAGES.items():
    html = h + '\n' + header(page) + body.rstrip('\n') + '\n\n' + supporters_band() + footer()
    with open(os.path.join(OUT, page), 'w', encoding='utf-8') as f:
        f.write(html)
    print('wrote', page, len(html))
