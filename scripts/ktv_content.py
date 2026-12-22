"""Venue facts shown on the KTV map, the comparison table and the shop pages.

Prices are pesos from each venue's own price list (Charm, LEX, New Kai Moana) or from what
Tomo was told on the night (K.Amigo, KISS ME). Change them only after checking with the venue.
"""

SHOPS = [
    {'key': 'charm', 'name': 'Charm Music Lounge', 'page': '/ktv/charm', 'photo': 'charm-stage',
     'alt': ('ステージとソファ席を見渡せるCharm Music Loungeの店内', 'Charm Music Lounge: the stage and sofa seats'),
     'area': ('マラテ、ホテル3階', 'Malate, 3rd floor of a hotel'), 'status': ('店に確認', 'Ask the venue'),
     'set': ('90分 600', '90 min 600'), 'request': '500', 'drink': '500', 'extend': ('60分 500', '60 min 500'),
     'blurb': ('ピンクと金の内装に、DAMのカラオケ。ホテルの3階にあり、黄色い看板が目印です。', 'Pink and gold inside, with DAM karaoke. It is on the 3rd floor of a hotel; look for the yellow sign.')},
    {'key': 'lex', 'name': 'LEX Music Lounge', 'page': '/ktv/lex', 'photo': 'lex-exterior',
     'alt': ('LEX Music Loungeの外観', 'The front of LEX Music Lounge'),
     'area': ('マラテ、アロンソ通り', 'Malate, Alonzo Street'), 'status': '19:00–03:00',
     'set': ('90分 500', '90 min 500'), 'request': '400', 'drink': '450', 'extend': ('60分 400', '60 min 400'),
     'blurb': ('青いネオンの店内で、ショーと音楽がにぎやか。VIPルームもあります。', 'Blue neon, a lively show and music, and a VIP room.')},
    {'key': 'newkai', 'name': 'New Kai Moana', 'page': '/ktv/newkaimoana', 'photo': 'newkai-floor', 'closed': True,
     'alt': ('New Kai Moanaの青紫の照明と客席', 'Blue-purple lighting and seating at New Kai Moana'),
     'area': ('マラテ、マルバー通り2階', 'Malate, Gen. Malvar Street, 2nd floor'), 'status': ('改装休業中（2026年9月19日時点）', 'Closed for renovation (as of September 19, 2026)'),
     'set': ('60分 600', '60 min 600'), 'request': '500', 'drink': '500', 'extend': '–',
     'blurb': ('ランウェイのある店内で、指名なしの60分セットから始められます。', 'A runway through the room, and a 60-minute set you can start without a request.')},
    {'key': 'kamigo', 'name': 'K.AMIGO', 'page': 'https://k-amigo.com/', 'photo': 'kamigo', 'external': True,
     'alt': ('K.AMIGO公式サイトのメイン画像', 'The main image on K.AMIGO’s official site'),
     'area': ('マラテ、ロビンソン向かい', 'Malate, across from Robinsons'), 'status': ('公式サイトで確認', 'See the official site'),
     'set': ('90分 600', '90 min 600'), 'request': '–', 'drink': ('ダブル 900', 'Double 900'), 'extend': '–',
     'blurb': ('ピンクのネオンと中央のステージがある広い店です。', 'A large place with pink neon and a centre stage.')},
    {'key': 'kissme', 'name': 'KISS ME', 'page': 'https://k-amigo.com/kissme/', 'photo': '', 'video': 'Y2tN7WX6OjU', 'external': True,
     'alt': ('KISS MEを訪ねた動画のサムネイル', 'Thumbnail of the video visiting KISS ME'),
     'area': ('エルミタ', 'Ermita'), 'status': ('公式サイトで確認', 'See the official site'),
     'set': '500', 'request': '450', 'drink': '–', 'extend': '–',
     'blurb': ('日本語が堪能なスタッフと、ゆっくり話せました。', 'I had a relaxed chat with staff who speak excellent Japanese.')},
    {'key': 'ksayuri', 'name': 'K SAYURI', 'page': 'https://k-amigo.com/ksayuri/', 'photo': 'ksayuri', 'external': True,
     'alt': ('K Sayuriの店名が輝くピンクのネオンサインと店内', 'The pink neon sign and interior of K Sayuri'),
     'area': ('マラテ、マビニ通り', 'Malate, Mabini Street'), 'status': ('公式サイトで確認', 'See the official site'),
     'set': '–', 'request': '–', 'drink': '–', 'extend': '–',
     'blurb': ('紫とピンクのネオンが落ち着いた雰囲気の店です。', 'A calmer place lit in purple and pink neon.')},
]
# Titles and search descriptions of the venue pages, the video each one shows and the story of the visit (slug).
# The pages themselves are ktv/*.html.
DETAIL = {
    'charm': {
        'file': 'ktv/charm.html', 'video': 'uf67dP5Cg70', 'slug': 'manila2-08', 'h1': 'Charm Music Lounge',
        'title': ('Charm Music Lounge（Charm KTV Malate）｜マラテのKTV・JTVの料金とアクセス',
                  'Charm Music Lounge (Charm KTV Malate): prices and how to find it'),
        'description': ('マニラ・マラテのKTV（JTV）「Charm Music Lounge」の料金、店内写真、行き方。Manila Crown Palace Hotelの3階にあり、黄色い看板が目印です。90分600ペソから。',
                        'Prices, photos and directions for Charm Music Lounge, a KTV (JTV) in Malate, Manila. It is on the 3rd floor of the Manila Crown Palace Hotel; look for the yellow sign. From 600 pesos for 90 minutes.'),
    },
    'lex': {
        'file': 'ktv/lex.html', 'video': '5mqi8FUpd6g', 'slug': 'manila2-03', 'h1': 'LEX Music Lounge',
        'title': ('LEX Music Lounge｜マラテのKTV・JTVの料金とメニュー',
                  'LEX Music Lounge: KTV prices and menu in Malate'),
        'description': ('マニラ・マラテのKTV（JTV）「LEX Music Lounge」の料金、ドリンクメニュー、店内写真、行き方。90分500ペソ、営業は19時から翌3時。実際の会計も載せています。',
                        'Prices, drinks menu, photos and directions for LEX Music Lounge, a KTV (JTV) in Malate, Manila. 500 pesos for 90 minutes, open 7 p.m. to 3 a.m., with my real bill.'),
    },
    'newkai': {
        'file': 'ktv/newkaimoana.html', 'video': 'T4Azkowjg14', 'slug': 'manila-cebu-02', 'h1': 'New Kai Moana',
        'title': ('New Kai Moana（ニューカイモアナ）｜マラテのKTV・JTVの料金と休業情報',
                  'New Kai Moana: prices and closure notice for this KTV in Malate'),
        'description': ('マニラ・マラテのKTV（JTV）「New Kai Moana」は改装のため休業中です（2026年9月19日時点）。休業前の料金、ランウェイのある店内、行き方を紹介します。',
                        'New Kai Moana, a KTV (JTV) in Malate, Manila, is closed for renovation (as of September 19, 2026). Prices before the closure, the runway room, and directions.'),
        'notice': ('改装のため休業中とのことです（2026年9月19日に確認）。以下は休業前の内容です。',
                   'Reported closed for renovation (checked September 19, 2026). The details below are from before the closure.'),
    },
}
