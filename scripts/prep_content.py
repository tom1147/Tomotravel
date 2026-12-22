"""Text of /guide/travel-prep: gear, booking and entry steps, in Japanese and English.

Advertising links keep the exact address issued by each programme. `pixel` is the
programme's own tracking image and stays next to its link.
"""

INSTA = ('https://rpx.a8.net/svt/ejp?a8mat=2NE1HP+9715R6+2HOM+BWGDT&rakuten=y&a8ejpredirect=https%3A%2F%2Fhb.afl.rakuten.co.jp%2Fhgc%2Fg00u6874.2bo11c89.g00u6874.2bo1285d%2F'
         'a16021852584_2NE1HP_9715R6_2HOM_BWGDT%3Fpc%3Dhttps%253A%252F%252Fitem.rakuten.co.jp%252Finsta360-shop2%252Finsta360-x5%252F%26m%3Dhttp%253A%252F%252Fm.rakuten.co.jp%252F'
         'insta360-shop2%252Fi%252F10000522%252F%26rafcid%3Dwsc_i_is_33f72da33714639c415e592c9633ecd7')
GEAR = [
    {'name': ('カメラ', 'Camera'), 'item': 'Insta360 X5',
     'text': ('いま旅の撮影で使っている360度カメラです。向きを気にせず回せるので、一人旅でも撮り逃しが減りました。自撮り棒と一緒に使います。', 'The 360-degree camera I film with now. It records in every direction, so I miss far less when travelling alone. I use it with a selfie stick.'),
     'more': ('/blog/insta360x4', 'ひとつ前の機種、X4のレビュー', 'My review of the previous model, the X4'),
     'links': [(INSTA, '楽天で見る', 'See it on Rakuten', 'https://www12.a8.net/0.gif?a8mat=2NE1HP+9715R6+2HOM+BWGDT')]},
    {'name': ('通信', 'Mobile data'), 'item': 'ahamo',
     'text': ('月30GB、2,970円の回線を日本でも海外でも使っています。91の国と地域で追加料金はかかりません。海外での利用が15日を超えると、帰国まで速度が落ちます。電波が弱い場所もあったので、予備の手段も用意してください。', 'I use this Japanese plan at home and abroad: 30 GB for 2,970 yen a month, with no extra charge in 91 countries and regions. After 15 days abroad it slows down until you return. Coverage was weak in places, so carry a backup.'),
     'ahamo': True, 'links': [('https://px.a8.net/svt/ejp?a8mat=4BGGBB+G5ONFM+5Z82+5YJRM', '申込フォーム', 'Sign-up page (Japanese)', 'https://www18.a8.net/0.gif?a8mat=4BGGBB+G5ONFM+5Z82+5YJRM')]},
    {'name': ('VPN', 'VPN'), 'item': 'Surfshark / NordVPN',
     'text': ('ホテルやカフェのWi-Fiを使うときに入れています。', 'I switch it on when using hotel or cafe Wi-Fi.'),
     'links': [('https://px.a8.net/svt/ejp?a8mat=4513V9+1CTP0I+4LSW+5YZ77', 'Surfshark', 'Surfshark', 'https://www12.a8.net/0.gif?a8mat=4513V9+1CTP0I+4LSW+5YZ77'),
               ('https://px.a8.net/svt/ejp?a8mat=4513V9+JNGDE+3YFI+60WN6', 'NordVPN', 'NordVPN', 'https://www12.a8.net/0.gif?a8mat=4513V9+JNGDE+3YFI+60WN6')]},
]
PACK = [
    (('パスポートとコピー', 'Passport and a copy'), ('コピーは別のかばんに入れます。', 'Keep the copy in a different bag.')),
    (('クレジットカードを2枚以上', 'Two or more credit cards'), ('海外で使うとロックされることがあります。解除にはSMSや電話が必要でした。', 'Mine has been locked after use abroad, and unlocking it needed an SMS or a call.')),
    (('上着', 'A jacket'), ('南国でも、機内、バス、店の中は冷えます。', 'Planes, buses and shops are cold even in the tropics.')),
    (('ティッシュとウェットティッシュ', 'Tissues and wet wipes'), ('紙のないトイレがあります。', 'Some toilets have no paper.')),
    (('着替えは少なめ', 'Not many clothes'), ('下着と靴下、Tシャツだけ。足りない分は現地のランドリーで洗います。', 'Just underwear, socks and T-shirts. I wash the rest at a local laundry.')),
]
BOOKING = [
    {'name': 'Trip.com', 'url': 'https://jp.trip.com/?Allianceid=6140254&SID=183273476&trip_sub1=&trip_sub3=D2153692', 'pr': True,
     'text': ('いちばんよく使う予約サイトです。ホテルと航空券をまとめると安くなることがあります。', 'The booking site I use most. Hotel and flight together can work out cheaper.')},
    {'name': 'Expedia', 'url': 'https://t.afi-b.com/visit.php?a=G146077-7480944z&p=X949354E', 'pr': True,
     'text': ('ホテルと航空券のセットを比べるときに見ます。', 'I check it when comparing flight and hotel packages.')},
    {'name': 'JTB', 'url': 'https://px.a8.net/svt/ejp?a8mat=2ZTX7R+9ERSMA+15A4+64Z8Z', 'pr': True,
     'text': ('国内の旅で使います。新幹線とホテルのセットが割安でした。', 'I use it for trips within Japan; train and hotel sets were good value.')},
    {'name': 'Google フライト', 'en': 'Google Flights', 'url': 'https://www.google.com/travel/flights', 'pr': False,
     'text': ('最初にここで相場を見ます。カレンダーで安い日がわかり、値下がりの通知も受け取れます。', 'I start here to see the going rate. The calendar shows cheap days, and it can alert you to price drops.')},
]
ENTRY = [
    (('タイ', 'Thailand'), 'TDAC', ('到着の3日前から', 'From 3 days before arrival'), ('外国人は全員必要。無料', 'Required for all foreign visitors; free'), 'https://tdac.immigration.go.th', 'tdac.immigration.go.th'),
    (('フィリピン', 'Philippines'), 'eTravel', ('到着の72時間前から', 'From 72 hours before arrival'), ('入国する人は全員必要。無料', 'Required for everyone arriving; free'), 'https://etravel.gov.ph', 'etravel.gov.ph'),
    (('ベトナム', 'Vietnam'), ('事前の入国申告（試行中）', 'Pre-arrival declaration (trial)'), ('出発前に確認', 'Check before you leave'), ('日本国籍は45日以内ならビザ不要（2028年3月14日まで）', 'Japanese citizens need no visa for stays up to 45 days (until March 14, 2028)'), 'https://prearrival.immigration.gov.vn', 'prearrival.immigration.gov.vn'),
    (('日本へ帰国', 'Returning to Japan'), 'Visit Japan Web', ('帰国の前', 'Before you fly home'), ('帰国と税関の手続きを先に登録し、空港でQRコードを見せる', 'Register re-entry and customs details in advance, then show the QR code at the airport'), 'https://services.digital.go.jp/visit-japan-web/', 'Visit Japan Web'),
]
BEFORE = [
    ('GrabとBoltを日本で登録する。電話番号のSMS認証とカードの登録まで済ませます。現地でSIMを替えたあとでは、認証が届かないことがあります。', 'Register Grab and Bolt before you leave, including the SMS check and your card. After swapping SIMs abroad, the code may not arrive.'),
    ('入国の電子申請をする。必要な国と時期は下の表にまとめました。', 'Complete the electronic entry form. The table below shows which country needs what, and when.'),
    ('カード会社に海外で使うことを伝え、アプリで通知を受け取れるようにする。', 'Tell your card company you will be abroad, and turn on notifications in its app.'),
    ('宿の住所を、オフラインで見られる場所に保存する。', 'Save your hotel address somewhere you can open offline.'),
    ('選挙の日程を見る。フィリピンでは前日と当日に酒が買えません。', 'Check for elections. In the Philippines you cannot buy alcohol on election day or the day before.'),
]
