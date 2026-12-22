"""Text of the practical guides, in Japanese and English.

Every price, time and place comes from Tomo's own articles (linked in each table) or from an
official page named in `sources`. Update `asof` only when a newer visit or check is added.
Blocks: ('p', ja, en) ('list', [(ja, en)...]) ('steps', [(ja, en)...]) ('note', ja, en)
        ('table', [(ja, en) headers], [[cell...]...]) where a cell is a string or (ja, en)
        ('photo', image path, (ja, en) alt)
"""

A = '/blog/'


def link(path, ja, en=None):
    return (f'<a href="{path}">{ja}</a>', f'<a href="{path}">{en or ja}</a>')


def out(url, ja, en=None):
    tail = ' target="_blank" rel="noopener noreferrer"'
    return (f'<a href="{url}"{tail}>{ja} ↗</a>', f'<a href="{url}"{tail}>{en or ja} ↗</a>')


GUIDES = [
    {
        'slug': 'manila-airport-to-malate', 'mood': 'day', 'city': 'manila', 'english': True, 'asof': (('いちばん新しい記録', 'Latest first-hand record'), ('2026年9月', 'September 2026')),
        'image': 'images/travel/manila2-01/scene-03.webp',
        'title': ('マニラ空港からマラテへの行き方｜Grabの料金・乗り場・両替', 'Manila airport to Malate: Grab fare, pick-up points and money exchange'),
        'short': ('マニラ空港からマラテへ', 'Manila airport to Malate'),
        'description': ('マニラ空港からマラテまでGrabで移動した3回の記録。ターミナル1から290ペソ、乗り場の探し方、深夜の待ち時間、空港と街の両替レートの差をまとめています。',
                        'Three arrivals at Manila airport, by Grab to Malate: 290 pesos from Terminal 1, where to find the pick-up point, the late-night wait, and airport versus city exchange rates.'),
        'answers': [
            ('移動はGrabを使っています。ターミナル1からマビニ通りのホテルまで、アプリの表示は<strong>290ペソ</strong>でした（2026年5月）。', 'I use Grab. From Terminal 1 to a hotel on Mabini Street the app showed <strong>290 pesos</strong> (May 2026).'),
            ('待つ場所はアプリに出ます。<strong>ターミナル1はC6〜C9、ターミナル3はA10〜13付近</strong>でした。', 'The app tells you where to wait. Mine were <strong>C6–C9 at Terminal 1 and around A10–13 at Terminal 3</strong>.'),
            ('両替は空港より街のほうが有利でした。1万円あたり<strong>100〜200ペソほどの差</strong>です。', 'Exchange rates were better in the city, by <strong>roughly 100 to 200 pesos per 10,000 yen</strong>.'),
        ],
        'sections': [
            (('3回の到着の記録', 'Three arrivals compared'), [
                ('table', [('いつ', 'When'), ('ターミナル', 'Terminal'), ('Grab', 'Grab'), ('空港の両替（1万円）', 'Airport rate (10,000 yen)'), ('街の両替（1万円）', 'City rate (10,000 yen)')], [
                    [link(A + 'manila-cebu-01#grab-pickup', '2026年1月', 'January 2026'), '3', ('A10〜13付近で待つ', 'Wait around A10–13'), ('記録なし', 'Not recorded'), ('ロビンソン近くの店で4万円が約14,000ペソ', 'About 14,000 pesos for 40,000 yen near Robinsons')],
                    [link(A + 'manila2-01#grab', '2026年5月', 'May 2026'), '1', ('290ペソ、C6〜C9', '290 pesos, C6–C9'), ('3,640〜3,740ペソ', '3,640–3,740 pesos'), ('EDZENで3,855ペソ', '3,855 pesos at EDZEN')],
                    [link(A + 'manila3-01#airport-to-hotel', '2026年9月', 'September 2026'), ('3（深夜着）', '3 (late night)'), ('呼んでから約20分', 'About 20 minutes after booking'), ('3,850ペソ', '3,850 pesos'), ('EDZENで4,045ペソ', '4,045 pesos at EDZEN')],
                ]),
                ('p', '料金は時間帯や混雑で変わります。行き先を入れると、乗る前に金額が表示されます。', 'Fares change with time and demand. The app shows the amount before you confirm.'),
            ]),
            (('日本で済ませておくこと', 'Do this before you fly'), [
                ('steps', [
                    ('Grabを入れて、電話番号とクレジットカードを登録する。現地でSIMを替えると、SMS認証が届かないことがあります。', 'Install Grab and register your phone number and card. If you swap SIMs after landing, the SMS code may not reach you.'),
                    ('eTravelに登録する。<a href="https://etravel.gov.ph" target="_blank" rel="noopener noreferrer">公式サイト</a>で到着の72時間前から、無料でできます。', 'Register on eTravel at the <a href="https://etravel.gov.ph" target="_blank" rel="noopener noreferrer">official site</a>. It opens 72 hours before arrival and is free.'),
                    ('通信を2つ用意する。2026年1月のターミナル3では、待ち合わせ場所でahamoの電波が弱くなりました。', 'Have two ways to get online. In January 2026 my ahamo signal dropped at the Terminal 3 pick-up point.'),
                ]),
            ]),
            (('空港に着いてからの手順', 'Step by step at the airport'), [
                ('steps', [
                    ('手持ちのペソがなければ、空港で少しだけ両替する。チップや小さな支払いに使います。', 'If you have no pesos, change a small amount at the airport for tips and small payments.'),
                    ('建物の中でつながるうちにGrabを開き、ホテル名を入れて配車を頼む。', 'Open Grab while you still have a signal indoors, enter your hotel and book.'),
                    ('アプリに出た番号の柱まで歩く。ターミナル1は、案内のある出口から<strong>下の階</strong>へ降りた先でした。', 'Walk to the bay number shown in the app. At Terminal 1 it was <strong>one level down</strong> from the signposted exit.'),
                    ('車のナンバーと運転手の名前を確かめて乗る。', 'Check the plate number and driver name before getting in.'),
                    ('荷物を宿に置いてから、明るいうちに街で両替する。', 'Drop your bags, then change money in the city while it is still light.'),
                ]),
                ('photo', 'images/travel/manila2-01/scene-01.webp', ('ニノイ・アキノ空港第1ターミナルの移動通路', 'A passageway in Terminal 1 at Ninoy Aquino International Airport')),
            ]),
            (('泊まったホテルと値段', 'Where I stayed, and the price'), [
                ('table', [('ホテル', 'Hotel'), ('場所', 'Area'), ('払った金額', 'What I paid'), ('感想', 'Notes')], [
                    [link(A + 'manila2-01#red-planet', 'レッドプラネット', 'Red Planet'), ('マビニ通り', 'Mabini Street'), ('3泊で約12,900円（2026年5月）', 'About 12,900 yen for 3 nights (May 2026)'), ('冷房が効くシンプルな部屋。冷蔵庫なし', 'Simple room, strong air conditioning, no fridge')],
                    [link(A + 'manila-cebu-01#rothman-checkin', 'ロスマンホテル', 'Rothman Hotel'), ('アドリアティコ通り', 'Adriatico Street'), ('1泊約5,500円（2026年1月）', 'About 5,500 yen a night (January 2026)'), ('ベッドが広い。ロビンソンがすぐ近く', 'Big bed, right by Robinsons')],
                    [link(A + 'manila-05', 'トロピカーナスイーツ', 'Tropicana Suites'), ('マラテ', 'Malate'), ('航空券と合わせて4万円少々（2024年）', 'A little over 40,000 yen with the flight (2024)'), ('一人には広い。プールとバスタブあり', 'Large for one; pool and bathtub')],
                ]),
            ]),
            (('帰りはマラテから空港へ', 'Going back to the airport'), [
                ('p', 'マラテを11時42分にGrabで出て、12時20分ごろターミナル1に着きました。搭乗口の近くまで進むのに、さらに約40分かかっています。', 'I left Malate by Grab at 11:42 and reached Terminal 1 around 12:20. Getting to the gate area took about another 40 minutes.'),
                ('p', link(A + 'manila-07', '帰国日の記録を読む', 'Read about that departure day')[0], link(A + 'manila-07', '帰国日の記録を読む', 'Read about that departure day')[1]),
            ]),
        ],
        'related': ['malate-safety', 'malate-ktv-price', 'travel-prep'],
        'articles': ['manila2-01', 'manila3-01', 'manila-cebu-01'],
    },
    {
        'slug': 'malate-safety', 'mood': 'day', 'city': 'manila', 'english': True, 'asof': (('いちばん新しい記録', 'Latest first-hand record'), ('2026年9月', 'September 2026')),
        'image': 'images/travel/manila2-02/scene-01.webp',
        'title': ('マラテの治安｜通りごとの雰囲気と、夜に歩かない区間', 'Is Malate safe? How each street feels, and where I stop walking at night'),
        'short': ('マラテの治安', 'Safety in Malate'),
        'description': ('マニラのマラテを昼と夜に歩いて感じたことを、通りごとにまとめました。声かけやお釣りの経験と、深夜は300mでもGrabに乗る理由も書いています。',
                        'What Malate in Manila felt like on foot, street by street, by day and by night, including touts, short change, and why I take Grab even for 300 metres after midnight.'),
        'answers': [
            ('昼は、店が続く<strong>ボコボ、アドリアティコ、マビニ</strong>の3つの通りを歩いて回れました。', 'By day I walked <strong>Bocobo, Adriatico and Mabini</strong>, where shops line the street.'),
            ('<strong>マラテ教会とデル・ピラール通りの側</strong>は落ち着かず、昼でも引き返しました。', 'I felt uneasy on the <strong>Malate Church and Del Pilar side</strong> and turned back even in daylight.'),
            ('深夜は<strong>約300mの距離でもGrab</strong>に乗ります。明るい区間と暗い区間が短い間隔で入れ替わるためです。', 'After midnight I take <strong>Grab even for about 300 metres</strong>, because lit and dark stretches alternate.'),
        ],
        'sections': [
            (('通りごとの印象', 'Street by street'), [
                ('table', [('通り', 'Street'), ('昼', 'Day'), ('夜', 'Night')], [
                    [('ボコボ通り', 'Bocobo Street'), ('木のある区間と、店が増えて開ける区間がある', 'Some tree-lined stretches, then more shops and open space'), ('この通りだけの夜の記録はなし', 'No separate night record')],
                    [('アドリアティコ通り', 'Adriatico Street'), ('ロスマンホテルやJTVの看板が目印になる', 'Rothman Hotel and JTV signs work as landmarks'), ('看板の明るい区間と、閉店後の暗い区間が交互にある', 'Bright signs alternate with dark, shuttered stretches')],
                    [('マビニ通り', 'Mabini Street'), ('店の看板が続き、方向をつかみやすい', 'Continuous shop signs make it easy to stay oriented'), ('店先から次々に声がかかる', 'People call out from one doorway after another')],
                    [('マラテ教会、デル・ピラール通り側', 'Malate Church and Del Pilar side'), ('人や建物の見え方が変わり、引き返した', 'The feel changes; I turned back'), ('歩かない', 'I do not walk here')],
                ]),
                ('photo', 'images/travel/manila2-02/scene-02.webp', ('ロスマンホテル前のアドリアティコ通り', 'Adriatico Street in front of the Rothman Hotel')),
            ]),
            (('実際にあったこと', 'What actually happened to me'), [
                ('list', [
                    ('日本語まじりの男性に、出身と宿の場所を聞かれた。宿は教えず、一人で撮影したいと断って離れた（<a href="/blog/manila-01#robinsons">2024年</a>）。', 'A man speaking some Japanese asked where I was from and where I was staying. I did not tell him, said I wanted to film alone, and left (<a href="/blog/manila-01#robinsons">2024</a>).'),
                    ('昼のマビニ通りで、馬車での撮影や、ブランド物らしい時計を勧められた。止まらずに通り過ぎた（<a href="/blog/manila3-02#mabini-walk">2026年9月</a>）。', 'On Mabini Street by day I was offered a photo with a horse carriage and what looked like brand-name watches. I kept walking (<a href="/blog/manila3-02#mabini-walk">September 2026</a>).'),
                    ('700ペソのマッサージで1,000ペソ札を出したら、お釣りが200ペソだった。気づいたのは店を出たあと（<a href="/blog/manila3-02#golden-shine">2026年9月</a>）。', 'I paid for a 700-peso massage with a 1,000-peso note and got 200 back. I only noticed after leaving (<a href="/blog/manila3-02#golden-shine">September 2026</a>).'),
                    ('夜のアドリアティコ通りを歩こうとしたら、暗い区間は避けたほうがいいと店のオーナーに止められた（<a href="/blog/manila3-03#first-tricycle">2026年9月</a>）。', 'When I was about to walk Adriatico Street late at night, a bar owner told me to avoid the dark stretch (<a href="/blog/manila3-03#first-tricycle">September 2026</a>).'),
                ]),
            ]),
            (('自分で決めていること', 'My own rules'), [
                ('list', [
                    ('泊まっている場所は、声をかけてきた人に言わない。', 'I never tell strangers where I am staying.'),
                    ('お釣りはその場で数える。', 'I count my change on the spot.'),
                    ('昼に道を覚える。ホテル、ロビンソン、入った店を目印にする。', 'I learn the streets by day, using my hotel, Robinsons and places I have visited as landmarks.'),
                    ('店の営業が終わる時間からは、近くてもGrabを呼ぶ。', 'Once the bars start closing, I call Grab even for short distances.'),
                ]),
                ('note', 'これは一人の旅行者の体験で、安全を保証するものではありません。渡航前に<a href="https://www.anzen.mofa.go.jp/" target="_blank" rel="noopener noreferrer">外務省の海外安全ホームページ</a>も確認してください。', 'This is one traveller’s experience, not a guarantee of safety. Check your own government’s travel advice before you go.'),
            ]),
        ],
        'related': ['manila-airport-to-malate', 'malate-ktv-price', 'solo-travel-costs'],
        'articles': ['manila2-02', 'manila3-02', 'manila3-03'],
    },
    {
        'slug': 'malate-ktv-price', 'mood': 'night', 'city': 'manila', 'english': True, 'asof': (('いちばん新しい記録', 'Latest first-hand record'), ('2026年9月', 'September 2026')), 'current': 'ktv',
        'image': 'images/travel/manila2-08/scene-01.webp',
        'title': ('マラテのKTV・JTVの料金｜店の料金表と実際の会計', 'KTV and JTV prices in Malate: menus and what I actually paid'),
        'short': ('マラテのKTV・JTVの料金', 'KTV and JTV prices in Malate'),
        'description': ('マニラ・マラテのKTV（JTV）5店の料金を比較。セット、指名料、レディースドリンク、28％の加算と、実際に払った768〜約6,200ペソの会計を記録しています。',
                        'Five KTVs (JTVs) in Malate, Manila compared: set price, request fee, ladies’ drinks and the 28% added on top, plus real bills from 768 to about 6,200 pesos.'),
        'answers': [
            ('基本のセットは<strong>500〜600ペソ</strong>、指名料は<strong>400〜500ペソ</strong>です。', 'The basic set is <strong>500–600 pesos</strong> and the request fee <strong>400–500 pesos</strong>.'),
            ('ここに<strong>税18％とサービス料10％、合計28％</strong>が加わります。', 'On top of that comes <strong>18% tax and 10% service, 28% in total</strong>.'),
            ('私の会計は、指名なしで<strong>768ペソ</strong>、2人と飲んだ90分で<strong>約6,200ペソ</strong>でした。', 'My bills ranged from <strong>768 pesos</strong> with no request to <strong>about 6,200 pesos</strong> for 90 minutes with two hosts.'),
        ],
        'sections': [
            (('店ごとの料金', 'Prices by venue'), [
                ('shops',),
                ('p', 'Charm、LEX、New Kai Moanaは店の料金表、K.AmigoとKISS MEは訪問時に聞いた説明です。料金は変わることがあるので、入店前に確認してください。', 'Charm, LEX and New Kai Moana are from the venues’ price lists; K.Amigo and KISS ME are what I was told on the night. Prices change, so ask before you sit down.'),
            ]),
            (('実際に払った金額', 'What I actually paid'), [
                ('table', [('店', 'Venue'), ('会計', 'Bill'), ('過ごし方', 'What it covered')], [
                    [link(A + 'manila-cebu-02#bill-and-departure', 'New Kai Moana'), ('768ペソ', '768 pesos'), ('1セット。指名なし、女性へのドリンクなし', 'One set, no request, no ladies’ drinks')],
                    [link(A + 'manila2-08#payment', 'Charm Music Lounge'), ('2,304ペソ', '2,304 pesos'), ('約90分。別にチップ100ペソ', 'About 90 minutes, plus a 100-peso tip')],
                    [link(A + 'manila2-05#bill-and-rain', 'K.Amigo'), ('約2,500ペソ', 'About 2,500 pesos'), ('約1時間', 'About an hour')],
                    [link(A + 'manila3-03', 'G-Style'), ('2,500ペソ', '2,500 pesos'), ('約30分', 'About 30 minutes')],
                    [link(A + 'manila2-03#checkout', 'LEX Music Lounge'), ('約6,200ペソ', 'About 6,200 pesos'), ('90分。2人との飲食を含む', '90 minutes, including drinks and food with two hosts')],
                    [link(A + 'manila-04', '真理子', 'Mariko'), ('約9,000ペソ', 'About 9,000 pesos'), ('2人で入店。90分の予定を延長（2024年）', 'Two of us; extended past the planned 90 minutes (2024)')],
                ]),
            ]),
            (('会計の計算のしかた', 'How the bill adds up'), [
                ('p', '表示の料金を足して、1.28を掛けます。New Kai Moanaの768ペソは、セット600ペソに28％を足した金額とちょうど合います。', 'Add up the listed prices and multiply by 1.28. The 768 pesos at New Kai Moana is exactly the 600-peso set plus 28%.'),
                ('table', [('例', 'Example'), ('計算', 'Calculation'), ('合計', 'Total')], [
                    [('セットだけ', 'Set only'), '600 × 1.28', ('768ペソ', '768 pesos')],
                    [('セット＋指名', 'Set + request'), '(600 + 500) × 1.28', ('1,408ペソ', '1,408 pesos')],
                    [('セット＋指名＋ドリンク2杯', 'Set + request + 2 ladies’ drinks'), '(600 + 500 + 500 × 2) × 1.28', ('2,688ペソ', '2,688 pesos')],
                ]),
                ('note', '下の2つは、Charmの料金表を使った計算例です。実際の会計ではありません。', 'The last two rows are worked examples using Charm’s price list, not real bills.'),
            ]),
            (('初めて入るときの流れ', 'Your first visit'), [
                ('steps', [
                    ('席に着く前に、セットの時間と料金、税とサービス料を聞く。', 'Before sitting down, ask how long the set lasts, what it costs, and about tax and service.'),
                    ('初回は指名せず、何人かと順番に話してみる。New Kai Moanaのオーナーに勧められた方法です。', 'On a first visit, skip the request and talk with several people in turn. The owner of New Kai Moana suggested this.'),
                    ('ドリンクはシングルかダブルかを確認する。K.Amigoではダブルが900ペソでした。', 'Check whether a drink is a single or a double. At K.Amigo a double was 900 pesos.'),
                    ('延長する前に、いまの会計を聞く。', 'Ask for the running total before you extend.'),
                    ('撮影は、店と相手の両方に許可をもらう。', 'Get permission from both the venue and the person before filming.'),
                ]),
                ('p', 'JTVは日本式のKTVのことです。この地域では、同じ店が両方の名前で呼ばれています。', 'A JTV is a Japanese-style KTV. Around here the same venue is often called both.'),
            ]),
        ],
        'related': ['cebu-jtv-price', 'malate-safety', 'philippines-election-liquor-ban'],
        'articles': ['manila2-08', 'manila2-03', 'manila-cebu-02'],
    },
    {
        'slug': 'cebu-jtv-price', 'mood': 'night', 'city': 'cebu', 'asof': (('いちばん新しい記録', 'Latest first-hand record'), ('2026年1月', 'January 2026')),
        'image': 'images/travel/manila-cebu-07/scene-02.webp',
        'title': ('セブ島のJTV・ガールズバーの料金｜実際の会計の記録', 'JTV and girls’ bar prices in Cebu: my actual bills'),
        'short': ('セブのJTV・ガールズバーの料金', 'JTV and girls’ bar prices in Cebu'),
        'description': ('セブ島のJTVとガールズバーで払った金額の記録。JTVは1時間400〜600ペソが目安で、実際の会計は1,200〜4,800ペソ。CebubaseとPinkの料金も載せています。',
                        'What I paid at JTVs and girls’ bars in Cebu. JTV sets run about 400–600 pesos an hour; real bills came to 1,200–4,800 pesos. Cebubase and Pink are included too.'),
        'answers': [
            ('JTVは<strong>1時間400〜600ペソ</strong>が目安です。税が18％ほど加わります（2025年1月）。', 'JTVs charge <strong>about 400–600 pesos an hour</strong>, plus roughly 18% tax (January 2025).'),
            ('女性へのドリンクが会計の大半になります。私の会計は<strong>1,200〜4,800ペソ</strong>でした。', 'Ladies’ drinks make up most of the bill. Mine came to <strong>1,200–4,800 pesos</strong>.'),
            ('安く飲むならガールズバーです。Cebubaseは<strong>1時間500ペソの飲み放題</strong>と案内されました。', 'For a cheaper night, try a girls’ bar. Cebubase quoted <strong>500 pesos for an hour of unlimited drinks</strong>.'),
        ],
        'sections': [
            (('JTVの会計', 'JTV bills'), [
                ('table', [('店', 'Venue'), ('会計', 'Bill'), ('過ごし方', 'What it covered'), ('時期', 'When')], [
                    [link('/cebu2nd2', 'B-pink'), ('1,200ペソ', '1,200 pesos'), ('1時間。テキーラとジュース', 'One hour, tequila and juice'), ('2025年1月', 'January 2025')],
                    [link(A + 'cebu1st5', 'Club Wing'), ('2,400ペソ', '2,400 pesos'), ('ボトルとドリンクを含む', 'Including a bottle and drinks'), ('2024年', '2024')],
                    [link(A + 'cebu2nd3', 'Club Blue'), ('4,800ペソ', '4,800 pesos'), ('指名の人と再会した夜', 'A night with a host I had met before'), ('2025年1月', 'January 2025')],
                    [link(A + 'cebu4-03#wing', 'Wing'), ('約11,000ペソ', 'About 11,000 pesos'), ('知人とテキーラを頼んだ席の合計', 'Total for a shared table with tequila'), ('2025年9月', 'September 2025')],
                ]),
            ]),
            (('ガールズバーとバーの会計', 'Girls’ bars and bars'), [
                ('table', [('店', 'Venue'), ('案内された料金', 'Quoted price'), ('実際の会計', 'My bill'), ('時期', 'When')], [
                    [link(A + 'manila-cebu-07#bread-and-cebubase', 'Cebubase'), ('1時間500ペソの飲み放題', '500 pesos, one hour, unlimited drinks'), ('約1,344ペソ', 'About 1,344 pesos'), ('2026年1月', 'January 2026')],
                    [link(A + 'manila-cebu-07#pink-bar', 'Pink'), ('チャージ100ペソ、ドリンク200ペソ前後', '100-peso cover, drinks around 200 pesos'), ('350ペソ', '350 pesos'), ('2026年1月', 'January 2026')],
                    [link(A + 'manila-cebu-09', 'Bonita'), ('チャージなし、ビール1本120ペソ', 'No cover, 120 pesos a beer'), ('記録なし', 'Not recorded'), ('2026年1月', 'January 2026')],
                ]),
                ('p', 'Cebubaseの差額は、女性へのショットやチェイサーを頼んだ分です。基本料金と支払いは別に考えます。', 'The difference at Cebubase was shots and chasers for the staff. Treat the quoted price and the final bill as two different things.'),
            ]),
            (('予算を守るために', 'Keeping to a budget'), [
                ('list', [
                    ('初日だけで1万ペソを超えたことがあります。その日に使う分だけ現金を持ちます。', 'I once spent over 10,000 pesos on the first night alone. Now I carry only that night’s cash.'),
                    ('ボトルをねだられたら、値段を聞いて、いらなければ断ります。', 'If someone asks for a bottle, ask the price, and say no if you do not want it.'),
                    ('選挙の前日と当日は、店が閉まります。', 'Venues close on the day before an election and on election day.'),
                ]),
            ]),
        ],
        'related': ['philippines-election-liquor-ban', 'malate-ktv-price', 'solo-travel-costs'],
        'articles': ['cebu2nd2', 'cebu4-05', 'manila-cebu-07'],
    },
    {
        'slug': 'philippines-election-liquor-ban', 'mood': 'night', 'city': 'cebu', 'asof': (('情報を確認した日', 'Sources checked'), ('2026年12月22日', 'December 22, 2026')),
        'image': 'images/travel/cebu3rd4/photo-04.webp',
        'title': ('フィリピンの選挙と禁酒令｜旅行前に確認したい日程', 'Elections and the liquor ban in the Philippines: dates to check before you travel'),
        'short': ('フィリピンの選挙と禁酒令', 'Elections and the liquor ban'),
        'description': ('フィリピンでは選挙の前日と当日に酒の販売と提供が禁じられます。2025年5月にセブのJTVが閉まっていた体験と、日程の確認先をまとめました。',
                        'Alcohol sales are banned in the Philippines on election day and the day before. What happened when Cebu’s JTVs were closed in May 2025, and where to check the dates.'),
        'answers': [
            ('禁酒令は、原則として<strong>投票日の前日と当日</strong>です。酒の販売、提供、購入、飲酒が対象になります。', 'The ban normally covers <strong>election day and the day before</strong>. Selling, serving, buying and drinking alcohol are all prohibited.'),
            ('2025年は<strong>5月11日と12日</strong>でした。', 'In 2025 it ran on <strong>May 11 and 12</strong>.'),
            ('バーやJTVは休業します。旅行の日程を決める前に、選挙の予定を確認してください。', 'Bars and JTVs close. Check for elections before fixing your travel dates.'),
        ],
        'sections': [
            (('セブで当たった夜', 'The night it caught me in Cebu'), [
                ('p', '2025年5月、いつものClub Blueへ行くと閉まっていました。B-pinkもClub Kも同じです。近くの人に聞くと、選挙だから水曜日まで休みだと言われました。', 'In May 2025 I went to Club Blue as usual and found it closed. So were B-pink and Club K. Someone nearby told me it was the election and they would stay shut until Wednesday.'),
                ('photo', 'images/travel/cebu3rd4/photo-04.webp', ('閉まっているJTV', 'A JTV with its doors closed')),
                ('p', link(A + 'cebu3rd4', 'この夜の記録を読む', 'Read about that night')[0], link(A + 'cebu3rd4', 'この夜の記録を読む', 'Read about that night')[1]),
            ]),
            (('これまでの実施日', 'Past dates'), [
                ('table', [('選挙', 'Election'), ('禁酒令の日', 'Ban dates')], [
                    [('2022年 国政・地方選挙', '2022 national and local elections'), ('5月8日、9日', 'May 8 and 9')],
                    [('2025年 中間選挙', '2025 midterm elections'), ('5月11日、12日', 'May 11 and 12')],
                ]),
                ('p', '期間は選挙ごとに委員会が決めます。ホテルなど、事前に認められた施設は例外になることがあります。', 'The commission sets the dates for each election. Hotels and similar venues may be exempted if approved in advance.'),
            ]),
            (('旅行者ができること', 'What you can do'), [
                ('list', [
                    ('日程を決める前に、選挙管理委員会（COMELEC）のサイトを見る。', 'Check the Commission on Elections (COMELEC) site before fixing your dates.'),
                    ('重なったら、その2日は食事、マッサージ、プールなど、酒のいらない予定にする。', 'If your trip overlaps, plan food, a massage or a pool for those two days instead.'),
                    ('部屋で飲むつもりでも、当日は店で買えません。', 'Even for your room, you cannot buy alcohol in shops on those days.'),
                ]),
            ]),
        ],
        'sources': [
            ('https://comelec.gov.ph/', '選挙管理委員会（COMELEC）', 'Commission on Elections (COMELEC)'),
            ('https://www.inquirer.net/441142/liquor-ban-starts-today-may-11-comelec/', 'Inquirer：2025年の禁酒令', 'Inquirer: the 2025 liquor ban'),
            ('https://www.pna.gov.ph/articles/1173895', 'Philippine News Agency：2022年の禁酒令', 'Philippine News Agency: the 2022 liquor ban'),
            ('https://www.panaynews.net/comelec-to-enforce-liquor-ban', 'Panay News：禁止される行為と例外', 'Panay News: what is banned, and exemptions'),
        ],
        'related': ['cebu-jtv-price', 'malate-ktv-price', 'travel-prep'],
        'articles': ['cebu3rd4', 'cebu3rd3', 'cebu3rd5'],
    },
    {
        'slug': 'pattaya-koh-larn', 'mood': 'day', 'city': 'pattaya', 'asof': (('旅の動画を公開した時期', 'Trip videos published'), ('2024年12月〜2025年2月', 'December 2024 – February 2025')),
        'image': 'images/travel/thailand-04/scene-01.webp',
        'title': ('バンコクからパタヤ、ラン島への行き方｜バスとフェリーの料金', 'Bangkok to Pattaya and Koh Larn: bus and ferry fares'),
        'short': ('パタヤとラン島への行き方', 'Getting to Pattaya and Koh Larn'),
        'description': ('エカマイからパタヤへバスで131バーツ、ラン島へフェリーで30バーツ。窓口や船着き場で迷ったところと、島での移動、ビーチの料金を実際の旅からまとめました。',
                        'The bus from Ekkamai to Pattaya was 131 baht and the ferry to Koh Larn 30 baht. Where I got lost, how to move around the island, and beach prices, all from a real trip.'),
        'answers': [
            ('バンコクのエカマイからパタヤまでバスで<strong>131バーツ、約2時間</strong>でした。', 'The bus from Ekkamai in Bangkok to Pattaya cost <strong>131 baht and took about 2 hours</strong>.'),
            ('ラン島へは、バリハイ桟橋からフェリーで<strong>30バーツ</strong>です。', 'The ferry to Koh Larn from Bali Hai Pier is <strong>30 baht</strong>.'),
            ('帰りのスピードボートは、<strong>16時半には乗れません</strong>でした。早めに船着き場へ戻ってください。', 'By <strong>4:30 p.m. I could no longer board a speedboat</strong> back. Return to the pier early.'),
        ],
        'sections': [
            (('バンコクからパタヤへ', 'Bangkok to Pattaya'), [
                ('steps', [
                    ('エカマイのバスターミナルへ行く。宿からBoltのバイクで150バーツ、表示は41分でした。', 'Get to Ekkamai bus terminal. A Bolt motorbike from my hotel showed 150 baht and 41 minutes.'),
                    ('「パタヤ 131」と書かれた窓口で切符を買う。ネットには28番とありましたが、実際は<strong>30番</strong>でした。番号より行き先の表示を見ます。', 'Buy a ticket at the window marked Pattaya, 131. Online guides said window 28, but it was <strong>number 30</strong>. Go by the destination sign, not the number.'),
                    ('車内は冷えるので、上着を手元に置く。', 'The bus is cold, so keep a jacket with you.'),
                    ('パタヤのターミナルからは、道路の向かいのバイクタクシーでソイ5まで55バーツでした。', 'From the Pattaya terminal, a motorbike taxi across the road to Soi 5 was 55 baht.'),
                ]),
                ('photo', 'images/travel/thailand-02/scene-02.webp', ('エカマイ・バスターミナルの売店とパタヤ行きバス', 'Shops and a Pattaya-bound bus at Ekkamai bus terminal')),
            ]),
            (('パタヤからラン島へ', 'Pattaya to Koh Larn'), [
                ('table', [('区間', 'Leg'), ('乗り物', 'Transport'), ('料金', 'Fare')], [
                    [('ホテル → バリハイ桟橋', 'Hotel → Bali Hai Pier'), ('Boltのバイク', 'Bolt motorbike'), ('39バーツ', '39 baht')],
                    [('バリハイ桟橋 → ナーバーン埠頭', 'Bali Hai Pier → Naban Pier'), ('フェリー（12時発）', 'Ferry (noon departure)'), ('30バーツ', '30 baht')],
                    [('ナーバーン埠頭 → サマエビーチ', 'Naban Pier → Samae Beach'), ('ソンテウ', 'Songthaew'), ('30バーツ', '30 baht')],
                    [('ビーチ → ナーバーン埠頭（帰り）', 'Beach → Naban Pier (return)'), ('ソンテウ', 'Songthaew'), ('20バーツ', '20 baht')],
                ]),
            ]),
            (('ビーチでかかったお金', 'What I spent at the beach'), [
                ('table', [('内容', 'Item'), ('料金', 'Price')], [
                    [('荷物を置く席', 'A seat for your things'), ('100バーツ', '100 baht')],
                    [('ロッカー', 'Locker'), ('100バーツ', '100 baht')],
                    [('パラセーリング', 'Parasailing'), ('1,000バーツ', '1,000 baht')],
                    [('自分のカメラでの撮影', 'Filming with your own camera'), ('100バーツ', '100 baht')],
                ]),
                ('p', 'パラセーリングは船の上で順番を待ちます。揺れが強く、飛ぶ前に酔いました。', 'You wait your turn for parasailing on a boat. It rolled a lot, and I felt sick before I even took off.'),
            ]),
        ],
        'related': ['solo-travel-costs', 'travel-prep', 'ho-chi-minh-nightlife'],
        'articles': ['thailand-02', 'thailand-04', 'thailand-06'],
    },
    {
        'slug': 'ho-chi-minh-nightlife', 'mood': 'night', 'city': 'ho-chi-minh', 'asof': (('いちばん新しい記録', 'Latest first-hand record'), ('2025年9月', 'September 2025')),
        'image': 'images/hochiminh2/bui-vien-night.webp',
        'title': ('ホーチミンの夜の街｜レタントン、ファンビッチャン、ブイビエンの違い', 'Ho Chi Minh City at night: Le Thanh Ton, Pham Viet Chanh and Bui Vien compared'),
        'short': ('ホーチミンの夜の街', 'Ho Chi Minh City at night'),
        'description': ('ホーチミンで夜に歩いた3つのエリアを比較。日本語が通じるレタントン、落ち着いたファンビッチャン、にぎやかなブイビエンの雰囲気と、実際の会計を載せています。',
                        'Three nightlife areas in Ho Chi Minh City compared: Japanese-speaking Le Thanh Ton, quieter Pham Viet Chanh and lively Bui Vien, with the bills I actually paid.'),
        'answers': [
            ('日本語でゆっくり話すなら<strong>レタントン</strong>。1時間80万ドンのプランで、税込み約92万ドンでした。', 'For relaxed conversation in Japanese, choose <strong>Le Thanh Ton</strong>. An 800,000-dong hour came to about 920,000 with tax.'),
            ('少人数で軽く飲むなら<strong>ファンビッチャン</strong>。寿司と梅酒で119,000ドンの夜もありました。', 'For a light drink, choose <strong>Pham Viet Chanh</strong>. One night, sushi and plum wine cost 119,000 dong.'),
            ('にぎやかさを味わうなら<strong>ブイビエン</strong>。会計が速く増えるので、一杯の値段を先に聞きます。', 'For noise and crowds, choose <strong>Bui Vien</strong>. The bill climbs quickly, so ask the price of each drink first.'),
        ],
        'sections': [
            (('レタントン', 'Le Thanh Ton'), [
                ('table', [('店', 'Venue'), ('案内された料金', 'Quoted price'), ('会計', 'My bill'), ('時期', 'When')], [
                    [link(A + 'hochiminh2-02#b2-room', 'B2 Lounge Bar'), ('1時間80万ドン、税15％', '800,000 dong an hour, 15% tax'), ('約92万ドン', 'About 920,000 dong'), ('2025年8〜9月', 'August–September 2025')],
                    [link(A + 'hochiminh5', '匠', 'Takumi'), ('1時間80万ドンのプラン', '800,000-dong one-hour plan'), ('925,000ドン', '925,000 dong'), ('2025年6月', 'June 2025')],
                ]),
                ('p', '日本語で料金を聞けて、個室にDAMのカラオケがあります。2店とも、プランの80万ドンに税を足した金額とほぼ同じ会計でした。', 'You can ask about prices in Japanese, and private rooms have DAM karaoke. At both, the bill was close to the 800,000-dong plan plus tax.'),
            ]),
            (('ファンビッチャン', 'Pham Viet Chanh'), [
                ('table', [('店', 'Venue'), ('案内された料金', 'Quoted price'), ('会計', 'My bill'), ('時期', 'When')], [
                    [link(A + 'hochiminh2', 'わいんばー', 'Wine Bar'), ('サーモン1貫25,000ドン、梅酒69,000ドン', 'Salmon sushi 25,000 dong, plum wine 69,000 dong'), ('119,000ドン', '119,000 dong'), ('2025年6月', 'June 2025')],
                    [link(A + 'hochiminh4', '雅', 'Miyabi'), ('飲み放題1時間70万ドン', '700,000 dong an hour, unlimited drinks'), ('約2時間で269万ドン', '2,690,000 dong for about 2 hours'), ('2025年6月', 'June 2025')],
                ]),
                ('p', '第二の日本人街と呼ばれる通りです。レタントンより店が小さく、カウンターで話しやすい雰囲気でした。', 'It is sometimes called the second Japanese quarter. Places are smaller than in Le Thanh Ton and it was easy to chat at the counter.'),
            ]),
            (('ブイビエン', 'Bui Vien'), [
                ('table', [('店', 'Venue'), ('料金', 'Price'), ('時期', 'When')], [
                    [link(A + 'hochiminh2-05#prices-and-return', 'IVENUS'), ('自分の一杯3万ドン、レディースドリンク13万ドン', 'My drink 30,000 dong, ladies’ drink 130,000 dong'), ('2025年8〜9月', 'August–September 2025')],
                    [link(A + 'hochiminh2-05#looking-around', 'Blue Sky'), ('約10分で28万ドン', '280,000 dong for about 10 minutes'), ('2025年8〜9月', 'August–September 2025')],
                    [link(A + 'hochiminh2#bui-vien', '通り沿いのバー', 'A bar on the street'), ('会計52万ドン', 'Bill of 520,000 dong'), ('2025年6月', 'June 2025')],
                ]),
                ('note', 'ブイビエンの路地裏のマッサージでは、思っていた内容と違う施術になりました。入る前に、内容、時間、総額を確認してください。', 'A back-alley massage near Bui Vien turned out to be different from what I expected. Confirm the treatment, the time and the total before you go in.'),
            ]),
            (('カラオケスナックという選択肢', 'A karaoke snack bar'), [
                ('p', 'Forteは、同じ場所で19年半続くとオーナーが話していた店です。ラウンジ25万ドン、カラオケ2時間35万ドン、接客スタッフ25万ドンという案内でした。', 'Forte’s owner told me it had been in the same spot for 19 and a half years. I was quoted 250,000 dong for the lounge, 350,000 for two hours of karaoke and 250,000 for a host.'),
                ('p', link(A + 'hochiminh2-04', 'Forteの夜を読む', 'Read about the night at Forte')[0], link(A + 'hochiminh2-04', 'Forteの夜を読む', 'Read about the night at Forte')[1]),
            ]),
        ],
        'related': ['solo-travel-costs', 'travel-prep', 'cebu-jtv-price'],
        'articles': ['hochiminh2-02', 'hochiminh4', 'hochiminh2-05'],
    },
    {
        'slug': 'solo-travel-costs', 'mood': 'day', 'city': '', 'asof': (('いちばん新しい記録', 'Latest first-hand record'), ('2026年9月', 'September 2026')),
        'image': 'images/travel/thailand-04/scene-02.webp',
        'title': ('東南アジア一人旅の実費｜航空券・宿・移動・食事の記録', 'What solo trips in Southeast Asia really cost: flights, rooms, transport and food'),
        'short': ('一人旅の実費', 'What trips really cost'),
        'description': ('タイ、ベトナム、フィリピンの一人旅で実際に払った金額の一覧。航空券、ホテル、空港からの移動、食事、マッサージ、洗濯まで、記事と動画の記録から集めました。',
                        'A list of what I actually paid on solo trips to Thailand, Vietnam and the Philippines: flights, hotels, airport transfers, food, massage and laundry, taken from my articles and videos.'),
        'answers': [
            ('往復の航空券は、バンコクが<strong>36,000円</strong>、セブが<strong>29,400円</strong>でした。', 'Return flights cost <strong>36,000 yen to Bangkok</strong> and <strong>29,400 yen to Cebu</strong>.'),
            ('ホテルは<strong>1泊約1,100〜6,800円</strong>の範囲で選んでいます。', 'I pick hotels at <strong>roughly 1,100 to 6,800 yen a night</strong>.'),
            ('空港から街までは、<strong>バスなら数十円、配車なら約750円から</strong>でした。', 'From airport to city I paid <strong>a few dozen yen by bus, and from about 750 yen by car</strong>.'),
        ],
        'sections': [
            (('航空券と宿', 'Flights and rooms'), [
                ('table', [('旅', 'Trip'), ('内容', 'Item'), ('金額', 'Price')], [
                    [link(A + 'thailand-01', 'バンコク・パタヤ', 'Bangkok and Pattaya'), ('航空券の往復（中国国際航空、北京経由）', 'Return flight (Air China via Beijing)'), ('36,000円', '36,000 yen')],
                    [link(A + 'thailand-02#resort', 'パタヤ', 'Pattaya'), ('パラダイスランドリゾート、2泊', 'Paradise Land Resort, 2 nights'), ('13,540円', '13,540 yen')],
                    [link('/cebu2nd1', 'セブ（2025年1月）', 'Cebu (January 2025)'), ('航空券の往復（直行便）', 'Return flight (direct)'), ('29,400円', '29,400 yen')],
                    [link(A + 'manila-01', 'マニラ（2024年）', 'Manila (2024)'), ('航空券とホテル、3泊4日', 'Flight and hotel, 3 nights'), ('4万円少々', 'A little over 40,000 yen')],
                    [link(A + 'manila2-01#red-planet', 'マニラ（2026年5月）', 'Manila (May 2026)'), ('レッドプラネット、3泊', 'Red Planet, 3 nights'), ('約12,900円', 'About 12,900 yen')],
                    [link(A + 'manila-cebu-06', 'セブ（2026年1月）', 'Cebu (January 2026)'), ('モリヤマホテル、2泊', 'Moriyama Hotel, 2 nights'), ('約9,000円', 'About 9,000 yen')],
                    [link(A + 'hochiminh4', 'ホーチミン（2025年6月）', 'Ho Chi Minh City (June 2025)'), ('GrandmaLu’s、1泊', 'GrandmaLu’s, 1 night'), ('約1,100円', 'About 1,100 yen')],
                ]),
            ]),
            (('空港から街まで', 'Airport to city'), [
                ('table', [('空港', 'Airport'), ('方法', 'How'), ('金額', 'Price')], [
                    [link('/guide/manila-airport-to-malate', 'マニラ', 'Manila'), ('Grabでマラテへ', 'Grab to Malate'), ('290ペソ', '290 pesos')],
                    [link(A + 'cebu4-01', 'セブ', 'Cebu'), ('メータータクシーでITパークへ', 'Metered taxi to IT Park'), ('303ペソ', '303 pesos')],
                    [link(A + 'hanoi-hochiminh-01', 'ハノイ', 'Hanoi'), ('Grabでミーディンへ', 'Grab to My Dinh'), ('32万ドン', '320,000 dong')],
                    [link(A + 'hochiminh1', 'ホーチミン', 'Ho Chi Minh City'), ('152番バスで市内へ', 'Bus 152 downtown'), ('5,000ドン', '5,000 dong')],
                ]),
                ('p', 'セブの空港では、同じ行き先に743ペソを提示されました。国内線側のメータータクシーに乗ると303ペソで済みました。', 'At Cebu airport I was first quoted 743 pesos for the same destination. A metered taxi from the domestic side came to 303.'),
            ]),
            (('食事', 'Food'), [
                ('table', [('街', 'City'), ('食べたもの', 'What'), ('金額', 'Price')], [
                    [link(A + 'manila-05', 'マニラ', 'Manila'), ('吉野家の牛丼と水', 'Yoshinoya beef bowl and water'), ('250ペソ', '250 pesos')],
                    [link(A + 'manila-cebu-03', 'マニラ', 'Manila'), ('ドンちゃんの卵チャーハン', 'Egg fried rice at Don-chan'), ('350ペソ', '350 pesos')],
                    [link(A + 'cebu4-04', 'セブ', 'Cebu'), ('クラシックラーメン', 'Classic ramen'), ('198ペソ', '198 pesos')],
                    [link(A + 'manila-cebu-10', 'セブ', 'Cebu'), ('カットステーキ150gとコーラ', '150 g cut steak and a cola'), ('670ペソ', '670 pesos')],
                    [link(A + 'hanoi-hochiminh-01', 'ハノイ', 'Hanoi'), ('Sammyのパスタと飲み物', 'Pasta and a drink at Sammy'), ('65,000ドン', '65,000 dong')],
                    [link(A + 'thailand-08', 'バンコク', 'Bangkok'), ('大阪天洋のラーメンとコーラ', 'Ramen and a cola at Osaka Tenyo'), ('473バーツ', '473 baht')],
                ]),
            ]),
            (('マッサージと洗濯', 'Massage and laundry'), [
                ('table', [('街', 'City'), ('内容', 'Item'), ('金額', 'Price')], [
                    [link(A + 'manila3-02', 'マラテ', 'Malate'), ('マッサージ80分', '80-minute massage'), ('700ペソ', '700 pesos')],
                    [link(A + 'cebu4-05#ume', 'セブ', 'Cebu'), ('足30分と頭30分', '30 min feet, 30 min head'), ('500ペソ', '500 pesos')],
                    [link(A + 'hochiminh5', 'ホーチミン', 'Ho Chi Minh City'), ('マッサージ60分', '60-minute massage'), ('40万ドン', '400,000 dong')],
                    [link(A + 'manila2-07', 'マラテ', 'Malate'), ('ランドリーに預ける', 'Drop-off laundry'), ('220ペソ', '220 pesos')],
                    [link(A + 'manila-cebu-08', 'セブ', 'Cebu'), ('セルフのランドリーと洗剤', 'Self-service laundry and detergent'), ('約195ペソ', 'About 195 pesos')],
                ]),
                ('note', 'どれも訪問したときの金額です。航空券とホテルは、買った時期で大きく変わります。', 'All prices are from the time of the visit. Flights and hotels vary a lot depending on when you book.'),
            ]),
        ],
        'related': ['manila-airport-to-malate', 'pattaya-koh-larn', 'travel-prep'],
        'articles': ['thailand-01', 'manila2-07', 'hochiminh1'],
    },
]

CITY = {
    'manila': {
        'image': 'images/travel/manila-cebu-01/scene-03.webp', 'alt': ('夕方のロビンソンマニラの外観と通り', 'Robinsons Manila and the street at dusk'),
        'title': ('マニラ一人旅ガイド｜マラテの歩き方と夜の街', 'Manila solo travel guide: Malate by day and night'),
        'lead': ('動画に残した4回のマニラ旅は、どれもマラテに泊まりました。空港からの移動、通りごとの雰囲気、食事、KTVまで、歩いて分かったことを集めました。',
                 'On all four Manila trips I have filmed, I stayed in Malate. Getting in from the airport, how each street feels, food and KTVs: what I have learned on foot.'),
        'description': ('マニラ・マラテの一人旅ガイド。空港からの移動、治安、ホテル、食事、KTVの料金と、4回分の旅行記と動画をまとめています。',
                        'A solo travel guide to Malate, Manila: airport transfer, safety, hotels, food, KTV prices, and stories and videos from four trips.'),
        'guides': ['manila-airport-to-malate', 'malate-safety', 'solo-travel-costs'], 'night': ['malate-ktv-price', 'philippines-election-liquor-ban'],
        'night_title': ('夜のマラテ', 'Malate at night'),
        'night_lead': ('KTVは、店によって雰囲気も料金の仕組みも違います。先に比べてから選んでください。', 'KTVs differ in mood and in how they charge. Compare them before you choose.'),
        'match': lambda s: s.startswith(('manila-0', 'manila2', 'manila3')) or s in ('manila-cebu-01', 'manila-cebu-02', 'manila-cebu-03'),
    },
    'cebu': {
        'image': 'images/travel/manila-cebu-05/scene-03.webp', 'alt': ('バイホテルの夜のプールとセブの街の灯り', 'The bai Hotel pool at night with the lights of Cebu'),
        'title': ('セブ島一人旅ガイド｜街歩き、ホテル、夜の過ごし方', 'Cebu solo travel guide: the city, hotels and nights out'),
        'lead': ('5回通ったセブでは、海よりも街で過ごしています。ITパーク、マンダウエ、マンゴーストリートの食事とホテル、夜の店の記録です。',
                 'Across five trips to Cebu I have spent more time in the city than at the beach. Food and hotels around IT Park, Mandaue and Mango Street, plus nights out.'),
        'description': ('セブ島の街を楽しむ一人旅ガイド。ホテルの宿泊記、食事、マッサージ、JTVとガールズバーの料金と、5回分の旅行記と動画をまとめています。',
                        'A solo guide to Cebu City: hotel stays, food, massage, JTV and girls’ bar prices, and stories and videos from five trips.'),
        'guides': ['solo-travel-costs', 'travel-prep'], 'night': ['cebu-jtv-price', 'philippines-election-liquor-ban'],
        'night_title': ('夜のセブ', 'Cebu at night'),
        'night_lead': ('JTVは会話とショー、ガールズバーは気軽な一杯。会計の違いを知ってから入ると安心です。', 'JTVs are about conversation and a show; girls’ bars are for a casual drink. It helps to know how the bills differ.'),
        'match': lambda s: s.startswith('cebu') or s in tuple(f'manila-cebu-{n:02}' for n in range(4, 11)),
    },
    'ho-chi-minh': {
        'image': 'images/travel/hochiminh2-07/scene-01.webp', 'alt': ('グエンフエ通りの広場と夜の建物', 'Nguyen Hue square and the buildings around it at night'),
        'title': ('ホーチミン一人旅ガイド｜空港バス、カフェ、夜の街', 'Ho Chi Minh City solo travel guide: airport bus, cafes and nightlife'),
        'lead': ('5,000ドンのバスで市内に入り、カフェで休み、夜はレタントンへ。2回の旅で歩いた街の記録です。',
                 'A 5,000-dong bus into town, an afternoon in a cafe, then Le Thanh Ton at night. Notes from two trips.'),
        'description': ('ホーチミンの一人旅ガイド。空港からの移動、メトロ、カフェ、洗濯、夜の街の料金と、2回分の旅行記と動画をまとめています。',
                        'A solo guide to Ho Chi Minh City: getting in from the airport, the metro, cafes, laundry, nightlife prices, and stories and videos from two trips.'),
        'guides': ['solo-travel-costs', 'travel-prep'], 'night': ['ho-chi-minh-nightlife'],
        'night_title': ('夜のホーチミン', 'Ho Chi Minh City at night'),
        'night_lead': ('レタントン、ファンビッチャン、ブイビエン。3つのエリアは、雰囲気も値段も違います。', 'Le Thanh Ton, Pham Viet Chanh and Bui Vien each have their own mood and prices.'),
        'match': lambda s: s.startswith('hochiminh'),
    },
    'hanoi': {
        'image': 'images/travel/hanoi-hochiminh-01/scene-01.webp', 'alt': ('ハノイ市内へ向かうGrabの車窓', 'The view from a Grab on the way into Hanoi'),
        'title': ('ハノイ一人旅ガイド｜ミーディンで過ごす', 'Hanoi solo travel guide: staying in My Dinh'),
        'lead': ('観光地の旧市街ではなく、暮らしの街ミーディンに泊まりました。空港からの移動とカフェ、夜の取材の記録です。',
                 'I stayed in My Dinh, where people live, rather than in the Old Quarter. Getting in from the airport, cafes, and evenings out reporting.'),
        'description': ('ハノイ・ミーディンの一人旅ガイド。ノイバイ空港からの移動、宿、カフェと、旅行記と動画をまとめています。',
                        'A solo guide to My Dinh, Hanoi: getting in from Noi Bai airport, where I stayed, cafes, and stories and videos.'),
        'guides': ['solo-travel-costs', 'travel-prep'], 'night': [], 'night_title': None, 'night_lead': None,
        'match': lambda s: s.startswith('hanoi'),
    },
    'pattaya': {
        'image': 'images/travel/thailand-04/scene-01.webp', 'alt': ('ラン島へ向かうフェリーから見たパタヤの海岸と航跡', 'The Pattaya shoreline and wake from the ferry to Koh Larn'),
        'title': ('パタヤ・バンコク一人旅ガイド｜バスとフェリーで海へ', 'Pattaya and Bangkok solo travel guide: by bus and ferry to the sea'),
        'lead': ('バンコクからバスでパタヤへ、さらにフェリーでラン島へ。窓口を間違え、船に酔いながら覚えた行き方です。',
                 'By bus from Bangkok to Pattaya, then by ferry to Koh Larn. A route I learned by picking the wrong window and getting seasick.'),
        'description': ('パタヤとバンコクの一人旅ガイド。バスとフェリーの料金、ラン島、タイガーパーク、夜の街と、旅行記と動画をまとめています。',
                        'A solo guide to Pattaya and Bangkok: bus and ferry fares, Koh Larn, Tiger Park, nights out, and stories and videos.'),
        'guides': ['pattaya-koh-larn', 'solo-travel-costs', 'travel-prep'], 'night': [], 'night_title': None, 'night_lead': None,
        'match': lambda s: s.startswith('thailand'),
    },
}
