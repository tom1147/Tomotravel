import type { ImageMetadata } from 'astro';
import type { Lang } from '../i18n';
import { site } from '../config/site';

/**
 * 制作実績のデータ。
 * 文章は言語ごと（en / ja / zh）に持ち、画像やURLなど言語に依存しない情報は共通で持ちます。
 * 画像は src/assets 以下のファイル名で指定します。存在しない画像を指定するとビルドが失敗します。
 * 画像の説明（alt）も3言語で書きます。ギャラリーでは画像の下に説明として表示されます。
 */

const files = import.meta.glob<{ default: ImageMetadata }>('../assets/**/*.{webp,png,jpg}', { eager: true });

export function img(path: string): ImageMetadata {
  const hit = files[`../assets/${path}`];
  if (!hit) throw new Error(`画像が見つかりません: src/assets/${path}`);
  return hit.default;
}

/** 3言語の文字列 */
type L = Record<Lang, string>;
const l = (en: string, ja: string, zh: string): L => ({ en, ja, zh });

type RawShot = { src: ImageMetadata; alt: L };
export type Shot = { src: ImageMetadata; alt: string };

type WorkText = {
  name: string;
  /** 一覧カードに出す短い説明 */
  short: string;
  genre: string;
  summary: string;
  audience?: string;
  role: string;
  design?: { title: string; body: string }[];
  features: string[];
  /** ゲーム用の見出し */
  headline?: string;
};

type RawWork = {
  slug: string;
  kind: 'web' | 'video' | 'game' | 'vrchat';
  url?: string;
  apk?: string;
  itch?: string;
  /** URL表示用（https:// を除いたもの） */
  urlLabel?: string;
  /** 店舗サイト：共通ドメインの注記を出すかどうか */
  sharedDomain?: boolean;
  /** モックアップのブラウザのタブに表示する名前（実際のサイトのタイトル） */
  tabTitle?: string;
  /** 展示パネルの背景色（作品の世界観に合わせた夜の色） */
  tint: string;
  /** パネルにうっすら差す光の色（作品のキーカラー） */
  glow: string;
  cover: RawShot;
  desktop?: RawShot;
  desktopFull?: RawShot;
  mobile?: RawShot;
  mobileFull?: RawShot;
  gallery?: { pc: RawShot[]; sp: RawShot[] };
  /** 縦画面のゲーム画面（スマートフォンの枠で見せる。9:16） */
  phones?: RawShot[];
  /** 外部サイトでの紹介・掲載 */
  press?: { url: string; text: L; link: L };
  text: Record<Lang, WorkText>;
};

const works: RawWork[] = [
  {
    slug: 'tomo-travel',
    kind: 'web',
    url: 'https://tomotravel-pm.com/',
    urlLabel: 'tomotravel-pm.com',
    tabTitle: 'とも旅ちゃんねるVLOG',
    tint: '#0C1730',
    glow: '#E2C27A',
    cover: {
      src: img('works/tomo-travel/desktop.webp'),
      alt: l('Tomo Travel homepage: a night sea and starry sky with the headline “Solo travel in Southeast Asia, on video”', 'Tomo Travelのトップページ。夜の海と星空の写真に「東南アジアの一人旅を動画で。」の見出し', 'Tomo Travel首页：夜晚的海面与星空，配有“用视频记录东南亚独自旅行”的标题'),
    },
    desktop: { src: img('works/tomo-travel/desktop.webp'), alt: l('Tomo Travel homepage on desktop', 'Tomo TravelのトップページのPC表示', 'Tomo Travel首页（电脑端）') },
    desktopFull: { src: img('works/tomo-travel/desktop-full.webp'), alt: l('The full Tomo Travel homepage on desktop', 'Tomo Travelのトップページ全体（PC表示）', 'Tomo Travel完整首页（电脑端）') },
    mobile: { src: img('works/tomo-travel/mobile.webp'), alt: l('Tomo Travel homepage on mobile', 'Tomo Travelのトップページのスマートフォン表示', 'Tomo Travel首页（手机端）') },
    mobileFull: { src: img('works/tomo-travel/mobile-full.webp'), alt: l('The full Tomo Travel homepage on mobile', 'Tomo Travelのトップページ全体（スマートフォン表示）', 'Tomo Travel完整首页（手机端）') },
    gallery: {
      pc: [
        { src: img('works/tomo-travel/blog-d0.webp'), alt: l('Travel blog index: photos and article titles on a light background', '旅ブログの一覧ページ。明るい背景に写真と記事タイトルが並ぶ', '旅行博客列表页：明亮背景上排列着照片和文章标题') },
        { src: img('works/tomo-travel/article-d0.webp'), alt: l('An article from the Ho Chi Minh City travel journal series', 'ホーチミン旅行記シリーズの記事ページ', '胡志明市旅行记系列的文章页面') },
      ],
      sp: [
        { src: img('works/tomo-travel/mobile.webp'), alt: l('Homepage on mobile', 'トップページのスマートフォン表示', '首页（手机端）') },
        { src: img('works/tomo-travel/blog-m0.webp'), alt: l('Travel blog index on mobile', '旅ブログ一覧のスマートフォン表示', '旅行博客列表（手机端）') },
        { src: img('works/tomo-travel/article-m0.webp'), alt: l('Travel journal article on mobile', '旅行記の記事ページのスマートフォン表示', '旅行记文章页面（手机端）') },
      ],
    },
    text: {
      en: {
        name: 'Tomo Travel',
        short: 'A travel media site linked to my YouTube channel — every article and game made by me.',
        genre: 'Travel media and YouTube companion site',
        summary:
          'The official website for my travel YouTube channel. I designed and built the site, write the travel guides and made its four browser games. The articles cover prices, directions and travel tips that don’t fit in a video, so viewers can use both while planning their trip.',
        audience: 'Japanese travelers planning trips to Southeast Asia (the Philippines, Vietnam, Thailand and more), and viewers of the channel',
        role: 'Planning, design, development, writing, game development and operation',
        design: [
          { title: 'The channel’s world on the homepage', body: 'A large photo of the night sea and stars brings the channel’s “travel at night” mood straight to the homepage.' },
          { title: 'Bright, readable articles', body: 'Blog and travel-journal pages switch to a light palette, with a magazine-like layout made for reading photos and text.' },
          { title: 'Typography built for phones', body: 'Most visitors arrive from videos on their phones, so type size, line spacing and photo sizes are tuned for mobile first.' },
        ],
        features: [
          'Two-way links between articles and videos (related videos in articles, articles from the video list)',
          'Articles organized by region and series — Cebu, Manila, Ho Chi Minh City and more',
          'Video directory and KTV guide pages',
          'Four original games: a merge puzzle (Tomo Game), tower defense (Tomo Nightwalker), a rhythm game (Tomo Travel Music 2) and a shooting runner (Nyanko Rush!)',
          'Contact form',
          'SEO basics such as structured data and sitemaps',
          'Responsive design',
        ],
      },
      ja: {
        name: 'Tomo Travel',
        short: 'YouTubeチャンネルと連動した旅行メディア。記事やゲームも含めて、すべて自分で制作しています。',
        genre: '旅行メディア・YouTube連携サイト',
        summary:
          '旅行YouTube「とも旅ちゃんねる」の公式サイトです。サイトのデザインと実装、旅行記の執筆、ブラウザで遊べる4本のゲームの制作を手がけています。記事では料金や行き方など、旅の準備をするときに動画とあわせて読みたい情報をまとめました。',
        audience: 'フィリピン・ベトナム・タイなど、東南アジアへの旅行を考えている日本人旅行者と、チャンネルの視聴者',
        role: '企画・デザイン・実装・記事執筆・ゲーム制作・運営',
        design: [
          { title: '動画の世界観をそのままトップに', body: '夜の海と星空の写真を大きく使い、チャンネルの「旅の夜」の雰囲気をトップページで伝えています。' },
          { title: '読みものは明るく、読みやすく', body: 'ブログや旅行記のページは明るい配色に切り替え、写真と文章をじっくり読める誌面のようなデザインにしています。' },
          { title: 'スマートフォンで読む前提の文字組み', body: '動画から訪れる人の多くはスマートフォン。文字サイズ、行間、写真の大きさをスマートフォンを基準に整えています。' },
        ],
        features: [
          '記事と動画の相互リンク（記事内の関連動画、動画一覧から紹介記事へ）',
          'セブ島・マニラ・ホーチミンなど、地域とシリーズ別の記事構成',
          '動画一覧ページとKTV情報ページ',
          'オリジナルゲーム4本（マージパズル「Tomo Game」、タワーディフェンス「Tomo Nightwalker」、リズムゲーム「とも旅ミュージック2」、弾幕シューティング「にゃんこラッシュ！」）',
          'お問い合わせフォーム',
          '構造化データやサイトマップなど、SEOの基本設定',
          'レスポンシブデザイン',
        ],
      },
      zh: {
        name: 'Tomo Travel',
        short: '与我的YouTube频道联动的旅行媒体网站，文章和游戏也都由我亲手制作。',
        genre: '旅行媒体・YouTube联动网站',
        summary:
          '这是我运营的旅行YouTube频道的官方网站。网站设计与开发、游记撰写和四款浏览器游戏的制作都由我负责。文章整理了视频里讲不完的价格、交通和旅行信息，方便观众在规划行程时对照查阅。',
        audience: '计划前往菲律宾、越南、泰国等东南亚地区旅行的日本游客，以及频道观众',
        role: '策划・设计・开发・撰稿・游戏制作・运营',
        design: [
          { title: '把频道的世界观搬到首页', body: '首页大面积使用夜晚海面与星空的照片，传达频道“夜之旅”的氛围。' },
          { title: '文章页面明亮易读', body: '博客和旅行记页面切换为明亮配色，采用杂志般的版式，方便细读照片和文字。' },
          { title: '以手机阅读为前提的排版', body: '从视频进入的访客大多使用手机，因此以手机为基准调整了字号、行距和图片大小。' },
        ],
        features: [
          '文章与视频互相链接（文章内的相关视频、从视频列表跳转到介绍文章）',
          '按宿务、马尼拉、胡志明市等地区和系列整理的文章结构',
          '视频列表页和KTV信息页',
          '四款原创游戏：合成益智游戏“Tomo Game”、塔防游戏“Tomo Nightwalker”、节奏游戏“Tomo Travel Music 2”和弹幕射击跑酷“Nyanko Rush!”',
          '联系表单',
          '结构化数据、网站地图等基础SEO设置',
          '响应式设计',
        ],
      },
    },
  },
  {
    slug: 'k-amigo',
    kind: 'web',
    url: 'https://k-amigo.com/',
    urlLabel: 'k-amigo.com',
    tabTitle: 'K.AMIGO KTV BAR',
    tint: '#22091E',
    glow: '#FF4FCF',
    cover: {
      src: img('works/k-amigo/desktop.webp'),
      alt: l('K.AMIGO KTV BAR homepage: a neon-style logo and the headline “Make your night more glamorous”', 'K.AMIGO KTV BARのトップページ。ネオン調のロゴと「夜をもっと華やかに」の見出し', 'K.AMIGO KTV BAR首页：霓虹风格的标志和“让夜晚更加华丽”的标题'),
    },
    desktop: { src: img('works/k-amigo/desktop.webp'), alt: l('K.AMIGO KTV BAR homepage on desktop', 'K.AMIGO KTV BARのトップページのPC表示', 'K.AMIGO KTV BAR首页（电脑端）') },
    desktopFull: { src: img('works/k-amigo/desktop-full.webp'), alt: l('The full K.AMIGO KTV BAR page on desktop', 'K.AMIGO KTV BARのページ全体（PC表示）', 'K.AMIGO KTV BAR完整页面（电脑端）') },
    mobile: { src: img('works/k-amigo/mobile.webp'), alt: l('K.AMIGO KTV BAR on mobile', 'K.AMIGO KTV BARのスマートフォン表示', 'K.AMIGO KTV BAR（手机端）') },
    mobileFull: { src: img('works/k-amigo/mobile-full.webp'), alt: l('The full K.AMIGO KTV BAR page on mobile', 'K.AMIGO KTV BARのページ全体（スマートフォン表示）', 'K.AMIGO KTV BAR完整页面（手机端）') },
    gallery: {
      pc: [
        { src: img('works/k-amigo/d0.webp'), alt: l('Pricing section with rates for each time slot shown as cards', '料金システムのセクション。時間帯ごとの料金をカードで表示', '价格体系板块：用卡片展示各时段的价格') },
        { src: img('works/k-amigo/d1.webp'), alt: l('Drink and food menu section', 'ドリンク・フードメニューのセクション', '饮品・餐食菜单板块') },
      ],
      sp: [
        { src: img('works/k-amigo/m0.webp'), alt: l('Pricing on mobile', '料金システムのスマートフォン表示', '价格体系（手机端）') },
        { src: img('works/k-amigo/m1.webp'), alt: l('Menu on mobile', 'メニューのスマートフォン表示', '菜单（手机端）') },
        { src: img('works/k-amigo/m2.webp'), alt: l('Directions and contact via the official LINE account, on mobile', 'アクセスと公式LINEへの問い合わせ案内のスマートフォン表示', '交通指引与官方LINE咨询入口（手机端）') },
      ],
    },
    text: {
      en: {
        name: 'K.AMIGO',
        short: 'A site for a Japanese-style KTV bar in Manila, made for Japanese visitors.',
        genre: 'Website for an overseas venue',
        summary:
          'The official site of K.AMIGO KTV BAR, a Japanese-style KTV bar in Malate, Manila. It’s structured so Japanese visitors can check everything they want to know before visiting — prices, menus, location and how to book — on a single page.',
        audience: 'Japanese travelers visiting Manila and Japanese residents',
        role: 'Design, development and launch',
        design: [
          { title: 'Neon nights as the brand', body: 'Inspired by Manila’s neon nightlife, a dark design lets the pink glow capture the venue’s atmosphere.' },
          { title: 'Japanese headlines take center stage', body: 'Large Japanese headlines lead the page, with English used as an atmospheric accent.' },
          { title: 'Photos and video show the venue', body: 'A photo gallery and an introduction video let first-time guests see inside before they visit.' },
        ],
        features: [
          'Pricing by time slot',
          'Food and drink menus',
          'Embedded introduction video',
          'Photo gallery',
          'Directions with Google Maps',
          'Booking and inquiries via the official LINE account',
          'FAQ',
          'Mobile friendly',
        ],
      },
      ja: {
        name: 'K.AMIGO',
        short: 'マニラの日本式KTV。日本人のお客様向けの店舗サイト。',
        genre: '海外店舗向けWebサイト',
        summary:
          'フィリピン・マニラのマラテ地区にある日本式KTV「K.AMIGO KTV BAR」の公式サイトです。現地を訪れる日本人のお客様が、来店前に知りたい料金、メニュー、場所、予約方法を1ページで確認できるように構成しました。',
        audience: 'マニラを訪れる日本人旅行者・現地在住の日本人',
        role: 'デザイン・実装・公開',
        design: [
          { title: 'ネオンの夜をブランドに', body: 'マニラの夜のネオンをモチーフに、ピンクの光が映えるダーク基調のデザインで店舗の雰囲気を表現しています。' },
          { title: '日本語の見出しを主役に', body: '「夜をもっと華やかに」など日本語の見出しを大きく扱い、英語は雰囲気を添えるアクセントとして使っています。' },
          { title: '写真と動画で店内を伝える', body: '店内写真のギャラリーと紹介動画で、初めての人でも来店前にお店の様子がわかるようにしています。' },
        ],
        features: [
          '料金システム（時間帯別の料金表）',
          'フード・ドリンクメニュー',
          '店内紹介動画の埋め込み',
          '写真ギャラリー',
          'Googleマップを使ったアクセス案内',
          '公式LINEへの予約・問い合わせ導線',
          'よくある質問',
          'スマートフォン対応',
        ],
      },
      zh: {
        name: 'K.AMIGO',
        short: '马尼拉的日式KTV，面向日本客人的店铺网站。',
        genre: '海外店铺网站',
        summary:
          '菲律宾马尼拉马拉特区日式KTV“K.AMIGO KTV BAR”的官方网站。为了让来访的日本客人在到店前就能在一个页面里查看价格、菜单、位置和预约方式，对内容结构做了专门设计。',
        audience: '前往马尼拉的日本游客及当地的日本居民',
        role: '设计・开发・上线',
        design: [
          { title: '把霓虹之夜变成品牌', body: '以马尼拉夜晚的霓虹为主题，在深色基调上让粉色光芒更加醒目，表现店铺的氛围。' },
          { title: '以日语标题为主角', body: '大幅呈现日语标题，英语则作为增添氛围的点缀。' },
          { title: '用照片和视频展示店内', body: '通过店内照片集和介绍视频，让第一次来的客人也能提前了解店里的样子。' },
        ],
        features: [
          '价格体系（按时段的价目表）',
          '餐食・饮品菜单',
          '嵌入店内介绍视频',
          '照片集',
          '使用Google地图的交通指引',
          '通过官方LINE预约・咨询',
          '常见问题',
          '适配手机',
        ],
      },
    },
  },
  {
    slug: 'kiss-me',
    kind: 'web',
    url: 'https://k-amigo.com/kissme/',
    urlLabel: 'k-amigo.com/kissme/',
    sharedDomain: true,
    tabTitle: 'KISS ME KTV',
    tint: '#2A0718',
    glow: '#FF3D8B',
    cover: {
      src: img('works/kiss-me/desktop.webp'),
      alt: l('KISS ME KTV homepage: a brush-script logo, neon signs and a collage of Polaroid photos', 'KISS ME KTVのトップページ。ブラシ文字のロゴとネオンサイン、ポラロイド写真のコラージュ', 'KISS ME KTV首页：笔刷字体标志、霓虹招牌和拍立得照片拼贴'),
    },
    desktop: { src: img('works/kiss-me/desktop.webp'), alt: l('KISS ME KTV homepage on desktop', 'KISS ME KTVのトップページのPC表示', 'KISS ME KTV首页（电脑端）') },
    desktopFull: { src: img('works/kiss-me/desktop-full.webp'), alt: l('The full KISS ME KTV page on desktop', 'KISS ME KTVのページ全体（PC表示）', 'KISS ME KTV完整页面（电脑端）') },
    mobile: { src: img('works/kiss-me/mobile.webp'), alt: l('KISS ME KTV on mobile', 'KISS ME KTVのスマートフォン表示', 'KISS ME KTV（手机端）') },
    mobileFull: { src: img('works/kiss-me/mobile-full.webp'), alt: l('The full KISS ME KTV page on mobile', 'KISS ME KTVのページ全体（スマートフォン表示）', 'KISS ME KTV完整页面（手机端）') },
    gallery: {
      pc: [{ src: img('works/kiss-me/d0.webp'), alt: l('Floor guide, menu, directions and booking laid out as cards', '店内案内・メニュー・アクセス・予約をカードで並べたセクション', '用卡片排列的店内介绍・菜单・交通・预约板块') }],
      sp: [
        { src: img('works/kiss-me/m0.webp'), alt: l('Menu and drinks on mobile', 'メニュー・ドリンクのスマートフォン表示', '菜单・饮品（手机端）') },
        { src: img('works/kiss-me/m1.webp'), alt: l('Directions on mobile', 'アクセスのスマートフォン表示', '交通指引（手机端）') },
        { src: img('works/kiss-me/m2.webp'), alt: l('Booking via LINE on mobile', 'LINE予約の案内のスマートフォン表示', 'LINE预约指引（手机端）') },
      ],
    },
    text: {
      en: {
        name: 'KISS ME',
        short: 'A brand site that captures the venue’s personality with brush lettering and neon.',
        genre: 'Brand website for a venue',
        summary:
          'The brand site for KISS ME, a Japanese-style KTV bar in Ermita, near Malate in Manila. Brush-script lettering, Polaroid-style photos and neon signs come together to bring the personality of the name to life on the web.',
        audience: 'Japanese guests visiting Manila',
        role: 'Design, development and launch',
        design: [
          { title: 'The name becomes the visual', body: 'A large brush-script “KISS ME” at the top tells visitors the name and character of the place at a glance.' },
          { title: 'A collage-style layout', body: 'Slightly tilted, overlapping Polaroid-style photos and cards make the page playful rather than overly neat.' },
          { title: 'A palette built around pink', body: 'The logo’s pink accents the whole site, so the brand color stands out even among night photos.' },
        ],
        features: [
          'Hostess profiles',
          'Introduction video',
          'Floor guide',
          'Menu and pricing',
          'Directions',
          'LINE booking with a QR code',
          'Tap-to-call phone links',
          'FAQ',
          'Mobile friendly',
        ],
      },
      ja: {
        name: 'KISS ME',
        short: 'ブラシ文字とネオンで、店名の世界観を表現したブランドサイト。',
        genre: '店舗向けブランドWebサイト',
        summary:
          'マニラ・エルミタ（マラテ周辺）にある日本式KTV「KISS ME」のブランドサイトです。ブラシ文字のロゴタイプ、ポラロイド写真、ネオンサインを組み合わせ、店名の持つ世界観をそのままWebで表現しました。',
        audience: 'マニラを訪れる日本人のお客様',
        role: 'デザイン・実装・公開',
        design: [
          { title: '店名をそのままビジュアルに', body: '大きなブラシ文字の「KISS ME」をトップに据え、ひと目でお店の名前とキャラクターが伝わるようにしています。' },
          { title: 'コラージュのようなレイアウト', body: 'ポラロイド風の写真やカードを少し傾けて重ね、整いすぎない、遊び心のある画面にしています。' },
          { title: 'ピンクを軸にした配色', body: 'ロゴのピンクを全体のアクセントに使い、夜の写真の中でもブランドカラーが目立つようにしています。' },
        ],
        features: [
          'ホステス紹介',
          '店内紹介動画',
          '店内案内（フロア）',
          'メニュー・料金システム',
          'アクセス',
          'QRコードつきのLINE予約案内',
          'タップで電話をかけられるリンク',
          'よくある質問',
          'スマートフォン対応',
        ],
      },
      zh: {
        name: 'KISS ME',
        short: '用笔刷字体和霓虹灯，表现店名世界观的品牌网站。',
        genre: '店铺品牌网站',
        summary:
          '位于马尼拉埃尔米塔（马拉特附近）的日式KTV“KISS ME”的品牌网站。结合笔刷字体的标志、拍立得风格的照片和霓虹灯招牌，把店名所带有的世界观原汁原味地呈现在网页上。',
        audience: '前往马尼拉的日本客人',
        role: '设计・开发・上线',
        design: [
          { title: '店名本身就是视觉', body: '顶部放置大大的笔刷字体“KISS ME”，让人一眼就记住店名和店铺的个性。' },
          { title: '拼贴式的版面', body: '拍立得风格的照片和卡片略微倾斜、相互重叠，营造不过分规整、充满玩心的画面。' },
          { title: '以粉色为核心的配色', body: '以标志的粉色作为全站点缀，让品牌色在夜景照片中也同样醒目。' },
        ],
        features: [
          '接待人员介绍',
          '店内介绍视频',
          '楼层介绍',
          '菜单・价格体系',
          '交通指引',
          '附二维码的LINE预约指引',
          '点击即可拨打电话的链接',
          '常见问题',
          '适配手机',
        ],
      },
    },
  },
  {
    slug: 'k-sayuri',
    kind: 'web',
    url: 'https://k-amigo.com/ksayuri/',
    urlLabel: 'k-amigo.com/ksayuri/',
    sharedDomain: true,
    tabTitle: 'K. SAYURI KTV',
    tint: '#170F33',
    glow: '#A68BFF',
    cover: {
      src: img('works/k-sayuri/desktop.webp'),
      alt: l('K. SAYURI KTV homepage: purple neon and script lettering', 'K. SAYURI KTVのトップページ。紫のネオンと筆記体のコピー', 'K. SAYURI KTV首页：紫色霓虹与手写体文案'),
    },
    desktop: { src: img('works/k-sayuri/desktop.webp'), alt: l('K. SAYURI KTV homepage on desktop', 'K. SAYURI KTVのトップページのPC表示', 'K. SAYURI KTV首页（电脑端）') },
    desktopFull: { src: img('works/k-sayuri/desktop-full.webp'), alt: l('The full K. SAYURI KTV homepage on desktop', 'K. SAYURI KTVのトップページ全体（PC表示）', 'K. SAYURI KTV完整首页（电脑端）') },
    mobile: { src: img('works/k-sayuri/mobile.webp'), alt: l('K. SAYURI KTV on mobile', 'K. SAYURI KTVのスマートフォン表示', 'K. SAYURI KTV（手机端）') },
    mobileFull: { src: img('works/k-sayuri/mobile-full.webp'), alt: l('The full K. SAYURI KTV homepage on mobile', 'K. SAYURI KTVのトップページ全体（スマートフォン表示）', 'K. SAYURI KTV完整首页（手机端）') },
    gallery: {
      pc: [{ src: img('works/k-sayuri/res-d0.webp'), alt: l('Booking page: choose a date, time and party size to create a message to send via LINE', '予約ページ。来店日時と人数を選んでLINEで送るメッセージを作成するフォーム', '预约页面：选择到店日期、时间和人数，生成通过LINE发送的信息') }],
      sp: [
        { src: img('works/k-sayuri/menu-m0.webp'), alt: l('Pricing and drinks page on mobile', '料金システム・ドリンクページのスマートフォン表示', '价格体系・饮品页面（手机端）') },
        { src: img('works/k-sayuri/res-m0.webp'), alt: l('Booking page on mobile', '予約ページのスマートフォン表示', '预约页面（手机端）') },
        { src: img('works/k-sayuri/res-m1.webp'), alt: l('Booking message form on mobile', '予約メッセージ作成フォームのスマートフォン表示', '预约信息生成表单（手机端）') },
      ],
    },
    text: {
      en: {
        name: 'K. SAYURI',
        short: 'A calm, purple-toned site organized across multiple pages.',
        genre: 'Brand website for a venue',
        summary:
          'The site for K. SAYURI, a Japanese-style KTV bar in Malate, Manila. With a calm, purple-based look, it guides visitors through the venue, hostesses, menu and directions on separate pages. A booking page lets guests choose a date, time and party size to create a reservation message to send via LINE.',
        audience: 'Japanese guests visiting Manila',
        role: 'Design, development and launch',
        design: [
          { title: 'An elegant night in purple light', body: 'Purple paired with neon blue creates a relaxed, grown-up night atmosphere rather than a loud one.' },
          { title: 'Script and serif type together', body: 'Script and serif typefaces for the name and headings give the site elegant typography that holds its own against the photos.' },
          { title: 'Japanese and English side by side', body: 'English phrases accompany the Japanese copy, so both Japanese and local guests get a feel for the place.' },
        ],
        features: [
          'Separate pages for the venue, hostesses, menu, videos, directions, news and booking',
          'A booking form that turns the chosen date, time and party size into a LINE message (opening hours checked in Manila time)',
          'QR code for adding the LINE account',
          'Directions with Google Maps',
          'Mobile friendly',
        ],
      },
      ja: {
        name: 'K. SAYURI',
        short: '紫を基調にした、落ち着いた雰囲気の複数ページ構成のサイト。',
        genre: '店舗向けブランドWebサイト',
        summary:
          'マニラ・マラテにある日本式KTV「K. SAYURI」のサイトです。紫を基調にした落ち着いた雰囲気で、店内、ホステス、メニュー、アクセスをページごとに分けて案内しています。来店日時と人数を選ぶと、LINEで送る予約メッセージを作成できる予約ページも用意しました。',
        audience: 'マニラを訪れる日本人のお客様',
        role: 'デザイン・実装・公開',
        design: [
          { title: '紫の光で上品な夜を', body: '紫とネオンブルーを組み合わせ、にぎやかすぎない、落ち着いた大人の夜の雰囲気にしています。' },
          { title: '筆記体とセリフ体の組み合わせ', body: '店名や見出しに筆記体とセリフ体を使い、写真に負けない、華やかで上品なタイポグラフィにしています。' },
          { title: '日本語と英語の併記', body: '日本語のコピーに英語のフレーズを添え、日本人のお客様にも現地のお客様にも雰囲気が伝わるようにしています。' },
        ],
        features: [
          '店内・ホステス・メニュー・動画・アクセス・お知らせ・予約の複数ページ構成',
          '来店日時と人数を選ぶと、LINEで送る予約メッセージを作成するフォーム（マニラ時間で営業時間を判定）',
          'LINE友だち追加のQRコード',
          'Googleマップを使ったアクセス案内',
          'スマートフォン対応',
        ],
      },
      zh: {
        name: 'K. SAYURI',
        short: '以紫色为基调、氛围沉稳的多页面网站。',
        genre: '店铺品牌网站',
        summary:
          '马尼拉马拉特日式KTV“K. SAYURI”的网站。以紫色为基调营造沉稳的氛围，按页面分别介绍店内环境、接待人员、菜单和交通。还设有预约页面：选择到店日期、时间和人数后，即可生成通过LINE发送的预约信息。',
        audience: '前往马尼拉的日本客人',
        role: '设计・开发・上线',
        design: [
          { title: '用紫色光芒打造优雅夜晚', body: '紫色搭配霓虹蓝，营造不过分喧闹、沉稳成熟的夜晚氛围。' },
          { title: '手写体与衬线体的组合', body: '店名和标题使用手写体与衬线体，打造不输照片、华丽而优雅的字体设计。' },
          { title: '日语与英语并记', body: '日语文案搭配英语短句，让日本客人和当地客人都能感受到店铺的氛围。' },
        ],
        features: [
          '店内・接待人员・菜单・视频・交通・公告・预约的多页面结构',
          '选择到店日期、时间和人数后，生成通过LINE发送的预约信息的表单（按马尼拉时间判断营业时间）',
          '添加LINE好友的二维码',
          '使用Google地图的交通指引',
          '适配手机',
        ],
      },
    },
  },
  {
    slug: 'nyanko-rush',
    kind: 'game',
    ...site.games['nyanko-rush'],
    tint: '#2B1033',
    glow: '#FF6B9D',
    cover: {
      src: img('works/nyanko-rush/cover.webp'),
      alt: l(
        'Nyanko Rush! key art: a Russian Blue leader cat and a crowd of cats charging toward glowing paw-print gates',
        '「にゃんこラッシュ！」のキービジュアル。赤い首輪のロシアンブルーを先頭に、ネコの群れが肉球マークの光るゲートへ駆けていく',
        '《Nyanko Rush!》主视觉：戴红项圈的俄罗斯蓝猫带领猫群，冲向发光的肉球门',
      ),
    },
    phones: [
      {
        src: img('works/nyanko-rush/title.webp'),
        alt: l(
          'Title screen with stage select, the daily challenge, treasure chests and menus for upgrades, gacha, missions and the collection',
          'タイトル画面。ステージ選択、今日のお題、宝箱、強化・ガチャ・ミッション・図鑑のメニューが並ぶ',
          '标题画面：关卡选择、每日挑战、宝箱，以及强化、扭蛋、任务和图鉴菜单',
        ),
      },
      {
        src: img('works/nyanko-rush/play.webp'),
        alt: l(
          'Gameplay: after the +33 and +11 gates, a swarm of 420 cats fires “Meow!” bullets at the crowd',
          'プレイ画面。「+33」「+11」のゲートで420匹に増えたネコたちが「ニャー！」弾幕を放つ',
          '游戏画面：穿过“+33”“+11”门后增至420只的猫群发射“喵！”弹幕',
        ),
      },
      {
        src: img('works/nyanko-rush/boss.webp'),
        alt: l(
          'Boss cut-in: “WARNING!!” flashes as the stage boss, the Super Cat Maniac, appears',
          'ボス登場のカットイン。「WARNING!!」の文字とともにステージボス「超・猫マニア」が現れる',
          'Boss登场过场：伴随“WARNING!!”字样，关卡Boss“超・猫狂人”现身',
        ),
      },
    ],
    text: {
      en: {
        name: 'Nyanko Rush!',
        short: 'Pass through number gates to grow an army of cats, then hold back a horde of cat lovers with “Meow!” bullets.',
        genre: 'Shooting runner (browser / Android)',
        headline: 'Multiply your cats at the gates. Push the crowd back with “Meow!”',
        summary:
          'A portrait-mode shooting runner. Steer your cats through “+10” and “×2” gates to grow the swarm, then hold back an oncoming crowd of cat lovers with a barrage of “Meow!” bullets. It includes 24 stages, an endless mode, a daily challenge, a lucky-cat gacha that runs on in-game coins only and eight different endings. Menus switch between Japanese and English.',
        role: 'Game design and development, balance tuning, browser and Android versions',
        features: [
          '24 stages across two worlds, each with its own boss',
          'Endless mode and a daily challenge where every player gets the same stage and rules',
          'Eight endings that change with your results, plus an ending gallery',
          'Lucky-cat gacha and upgrades that use in-game coins only (no real money)',
          'One-tap switching between Japanese and English',
          'Play in the browser (it can be added to the home screen) or as an Android app',
        ],
      },
      ja: {
        name: 'にゃんこラッシュ！',
        short: 'ゲートをくぐって仲間ネコを増やし、「ニャー！」弾幕で猫好き人間の大群を撃退する縦画面アクションです。',
        genre: '弾幕シューティング・ランナー（ブラウザ / Android）',
        headline: 'ゲートで仲間を増やして、「ニャー！」で押し返す。',
        summary:
          '「+10」「×2」の猫耳ネオンゲートをくぐって仲間ネコを増やし、迫りくる猫好き人間の大群を「ニャー！」弾幕で撃退する縦画面のシューティング・ランナーです。全24ステージとエンドレスモード、今日のお題、ゲーム内コインで回す招き猫ガチャ、全8種のエンディングを収録。日本語と英語の切り替えにも対応しています。',
        role: 'ゲームの企画・開発、バランス調整、ブラウザ版・Android版の制作',
        features: [
          '2つのワールドに全24ステージ。ステージごとに固有のボスが登場',
          'エンドレスモードと、全員が同じ条件で挑む「今日のお題」',
          'プレイ結果で分岐する全8種のエンディングと、エンディング図鑑',
          'ゲーム内コインだけで回せる招き猫ガチャと強化（課金なし）',
          '日本語・英語をワンタップで切り替え',
          'ブラウザ（ホーム画面に追加して全画面でも遊べる）とAndroidアプリに対応',
        ],
      },
      zh: {
        name: 'Nyanko Rush!',
        short: '穿过数字门让猫咪伙伴越变越多，再用“喵！”弹幕击退蜂拥而来的爱猫人群。',
        genre: '弹幕射击跑酷（浏览器 / 安卓）',
        headline: '穿过数字门壮大猫群，\u200b用“喵！”把人群推回去。',
        summary:
          '一款竖屏射击跑酷游戏。带领猫咪穿过“+10”“×2”的猫耳霓虹门，让伙伴越来越多，再用“喵！”弹幕击退蜂拥而来的爱猫人群。收录24个关卡、无尽模式、每日挑战、只用游戏内金币抽取的招财猫扭蛋和8种结局，并支持日语与英语切换。',
        role: '游戏策划与开发、数值平衡调整、浏览器版与安卓版制作',
        features: [
          '两个世界共24个关卡，每关都有专属Boss',
          '无尽模式，以及所有玩家条件相同的“每日挑战”',
          '根据游戏结果分支的8种结局与结局图鉴',
          '只用游戏内金币即可抽取的招财猫扭蛋与强化（无需付费）',
          '一键切换日语和英语',
          '支持浏览器（可添加到主屏幕全屏游玩）和安卓应用',
        ],
      },
    },
  },
  {
    slug: 'tomo-travel-music',
    kind: 'game',
    ...site.games['tomo-travel-music'],
    tint: '#29150F',
    glow: '#ECA15C',
    cover: {
      src: img('works/tomo-travel-music/cover.webp'),
      alt: l('The jukebox artwork in Tomo Travel Music 2, with a neon music note and a city across the water at night', 'とも旅ミュージック2のジュークボックスに描かれた、ネオンの音符と水辺の夜景', 'Tomo Travel Music 2 的点唱机插画，霓虹音符与水对岸的城市夜景相映'),
    },
    gallery: {
      pc: [
        { src: img('works/tomo-travel-music/record-select.webp'), alt: l('Browsing record sleeves in the jukebox before choosing a song', 'ジャケットをめくって曲を選ぶジュークボックスの画面', '在点唱机里翻看唱片封套，挑选要演奏的曲目') },
        { src: img('works/tomo-travel-music/performance.webp'), alt: l('Six colored keys at the judgment line during a performance of Charm Music Night', '「Charm Music Night」の演奏画面。判定ラインに6色のキーが並ぶ', '演奏《Charm Music Night》时的画面，判定线上排列着六个彩色按键') },
      ],
      sp: [],
    },
    press: {
      url: 'https://game-ac.com/free/music/beat-tripper/',
      text: l(
        'A customized version, BEAT TRIPPER, was featured in the rhythm game section of Action Game no Iori, a Japanese browser game site running since 2007.',
        'カスタマイズ版「BEAT TRIPPER」が、2007年から続くブラウザゲーム紹介サイト「アクションゲームの庵」の音ゲーカテゴリで紹介されました。',
        '定制版《BEAT TRIPPER》被自2007年运营至今的日本浏览器游戏介绍网站“アクションゲームの庵”收录于音乐游戏分类。',
      ),
      link: l('Read the feature', '掲載ページを見る', '查看介绍页面'),
    },
    text: {
      en: {
        name: 'Tomo Travel Music 2',
        short: 'Pick a record from the jukebox on six keys, or take on bosses in the revamped Fighter Mode.',
        genre: 'Rhythm game & rhythm battle (browser / Android)',
        summary: 'A six-key rhythm game built around a jukebox, now evolved with Fighter Mode. Includes 33 songs and 198 charts (with hidden LUNATIC on every song), plus rhythm-driven boss battles featuring BREAK gauges, escalating 50–200+ combo team specials, and a ST20–ST84 progression track that unlocks all 33 main-game CHAOS charts.',
        role: 'Game design and development, chart production',
        features: ['33 songs and 198 charts with 15-second jukebox previews', 'Revamped Fighter Mode with boss BREAK, escalating 50–200+ combo specials, and main-game CHAOS unlocks', 'Customized version BEAT TRIPPER featured on a browser game site', 'Portrait and landscape play, Japanese/English menus, and Android in-place record migration'],
      },
      ja: {
        name: 'とも旅ミュージック2',
        short: 'ジュークボックスで旅の曲を6キー演奏。リズム×バトルのファイターモードも搭載。',
        genre: 'リズムゲーム＆リズムバトル（ブラウザ / Android）',
        summary: 'レコードのジャケットをめくり、試聴してから6つのキーで演奏できるリズムゲームに、大幅刷新した「ファイターモード」を搭載。全33曲・198譜面（全曲LUNATIC収録）に加え、ボスBREAKや50〜200コンボ超えの連携必殺、ST20〜84やり込みでの本編CHAOS全曲解放まで楽しめます。',
        role: 'ゲームの企画・開発、譜面制作',
        features: ['全33曲・198譜面と選曲画面での約15秒試聴', 'ボスBREAK・50〜200+コンボ必殺・本編CHAOS解放連動を備えたファイターモード', 'カスタマイズ版「BEAT TRIPPER」がブラウザゲーム紹介サイトに掲載', '縦横プレイ、日英切替、旧版からのAndroid記録引き継ぎ・バックアップに対応'],
      },
      zh: {
        name: 'Tomo Travel Music 2',
        short: '在点唱机挑选旅途乐曲用六键演奏，并搭载全新进化的战斗模式。',
        genre: '节奏游戏与节奏战斗（浏览器 / 安卓）',
        summary: '翻看唱片封套试听并用六个按键演奏的节奏游戏，现已搭载全面革新的“Fighter Mode（战斗模式）”。收录33首歌曲、共198张谱面（全曲含隐藏LUNATIC），并支持Boss BREAK、50至200+连击团队必杀技以及通过ST20–84推进解锁本篇全部33首CHAOS谱面。',
        role: '游戏策划与开发、谱面制作',
        features: ['收录33首歌曲・198张谱面与约15秒副歌试听', '搭载Boss BREAK、50–200+连击团队必杀技与本篇CHAOS联动解锁的战斗模式', '定制版《BEAT TRIPPER》被浏览器游戏介绍网站收录', '支持横竖屏游玩、日英切换及安卓版无缝继承旧版记录'],
      },
    },
  },
  {
    slug: 'tomo-game',
    kind: 'game',
    ...site.games['tomo-game'],
    tint: '#0F1E33',
    glow: '#72C3D7',
    cover: {
      src: img('works/tomo-game/cover.webp'),
      alt: l('Tomo Game title art with a crescent moon over a tropical beach', '三日月が浮かぶ南国のビーチを描いた「Tomo Game」のタイトルイラスト', 'Tomo Game 标题插画，热带海滩上空挂着一弯新月'),
    },
    text: {
      en: {
        name: 'Tomo Game V2.0',
        short: 'Drop characters from my travels onto the board. Matching pairs merge and evolve.',
        genre: 'Merge puzzle (browser)',
        summary: 'A tropical puzzle game starring characters from my travels. Aim a drop so that two matching characters touch and evolve into the next one. A chain of five merges starts Fever and doubles your score.',
        role: 'Game design and development',
        features: ['Use the landing guide with touch, mouse or keyboard controls', 'Consult the character guide to plan the next merge', 'Choose the background music and try to beat your personal best'],
      },
      ja: {
        name: 'Tomo Game V2.0',
        short: '旅で出会った仲間を落とし、同じ仲間をくっつけて進化させるパズルです。',
        genre: 'マージパズル（ブラウザ）',
        summary: '南国を舞台に、旅で出会った仲間を盤面に落としていくパズルです。同じ仲間どうしが触れると合体し、次の仲間に進化します。合体を5回連鎖させるとフィーバーに入り、得点が2倍になります。',
        role: 'ゲームの企画・開発',
        features: ['着地ガイドを見ながら、指・マウス・キーボードで玉を落とす', '仲間図鑑で進化の順番を確認', '好きなBGMを選び、自己ベストに挑戦'],
      },
      zh: {
        name: 'Tomo Game V2.0',
        short: '把旅途中遇见的伙伴落入棋盘，让相同的伙伴合体进化。',
        genre: '合成益智游戏（浏览器）',
        summary: '一款以热带海岛为背景的益智游戏。瞄准位置放下旅途中遇见的伙伴，相同的伙伴碰到一起就会合体，变成下一个角色。连续合成五次即可进入狂热模式，得分翻倍。',
        role: '游戏策划与开发',
        features: ['通过落点提示瞄准，支持触屏、鼠标和键盘操作', '查看伙伴图鉴，规划下一次合成', '选择背景音乐，挑战个人最高分'],
      },
    },
  },
  {
    slug: 'tomo-nightwalker',
    kind: 'game',
    ...site.games['tomo-nightwalker'],
    tint: '#0B1726',
    glow: '#5CC8FF',
    cover: {
      src: img('works/tomo-nightwalker/title.webp'),
      alt: l('Tomo Nightwalker title screen: the main character in the streets of Manila at night', 'Tomo Nightwalkerのタイトル画面。夜のマニラの街並みに主人公のキャラクター', 'Tomo Nightwalker标题画面：夜晚马尼拉街头的主角'),
    },
    gallery: {
      pc: [
        { src: img('works/tomo-nightwalker/battle-rift.webp'), alt: l('Battle screen: the party fights a boss, with the current lineup on the right', '戦闘画面。仲間たちとボスが戦い、右側に編成中のキャラクターが並ぶ', '战斗画面：伙伴们与首领对战，右侧排列着当前编队的角色') },
        { src: img('works/tomo-nightwalker/battle-guardian.webp'), alt: l('A street battle with crowds of allies and enemies', '街なかでの戦闘画面。大勢の仲間と敵が入り乱れる', '街头战斗画面：大量伙伴与敌人混战') },
        { src: img('works/tomo-nightwalker/crew.webp'), alt: l('Stage select and team-building screen', 'ステージ選択と編成の画面', '关卡选择与编队画面') },
        { src: img('works/tomo-nightwalker/story.webp'), alt: l('A story conversation scene', 'ストーリーの会話シーン', '剧情对话场景') },
        { src: img('works/tomo-nightwalker/battle-raid.webp'), alt: l('A ten-member raid battle', '10人編成のレイド戦の画面', '10人编队的团队战画面') },
        { src: img('works/tomo-nightwalker/hub.webp'), alt: l('The screen for unlocking a new area', '新しいエリアへ進むための画面', '前往新区域的画面') },
      ],
      sp: [],
    },
    text: {
      en: {
        name: 'Tomo Nightwalker',
        short: 'A tower defense game based on my YouTube channel.',
        genre: 'Tower defense game (browser / Android)',
        headline: 'My YouTube channel became a game. First playable version built in just 4 days.',
        summary:
          'An original tower defense game based on my YouTube channel. Using AI, I built the first playable version in four days, and since launch I’ve kept adding characters, stages and story while improving and expanding the game. Playable in Japanese and English.',
        role: 'Concept, development and release (AI-assisted)',
        features: [
          'Tower defense battles',
          'Original characters',
          'Training and team building',
          'Weapons and skills',
          'Stages and story',
          'Endless mode',
        ],
      },
      ja: {
        name: 'Tomo Nightwalker',
        short: '自分のYouTubeチャンネルを題材にしたタワーディフェンスゲーム。',
        genre: 'タワーディフェンスゲーム（ブラウザ / Android）',
        headline: '自分のYouTubeチャンネルがゲームに。初期版をわずか4日で制作。',
        summary:
          'YouTube「とも旅ちゃんねる」を題材にした、オリジナルのタワーディフェンスゲームです。AIを活用して初期版を4日間で制作し、公開後もキャラクター、ステージ、ストーリーの追加を重ねて、現在も改善と拡張を続けています。日本語と英語で遊べます。',
        role: '企画・開発・公開（AIを活用）',
        features: [
          'タワーディフェンス形式のバトル',
          'オリジナルキャラクター',
          '仲間の育成と編成',
          '武器・スキル',
          'ステージ攻略とストーリー',
          'エンドレスモード',
        ],
      },
      zh: {
        name: 'Tomo Nightwalker',
        short: '以我的YouTube频道为题材的塔防游戏。',
        genre: '塔防游戏（浏览器 / 安卓）',
        headline: '我的YouTube频道\u200b变成了游戏。\u200b首个可玩版本\u200b仅用4天完成。',
        summary:
          '以我的YouTube频道为题材的原创塔防游戏。借助AI在4天内完成首个可玩版本，上线后不断加入角色、关卡和剧情，至今仍在持续改进和扩展。支持日语和英语。',
        role: '策划・开发・发布（运用AI）',
        features: [
          '塔防式战斗',
          '原创角色',
          '伙伴培养与编队',
          '武器・技能',
          '关卡挑战与剧情',
          '无尽模式',
        ],
      },
    },
  },
  {
    slug: 'tomo-planet-snowfield',
    kind: 'vrchat',
    tint: '#231036',
    glow: '#E79AFF',
    cover: {
      src: img('works/tomo-planet-snowfield/cover.webp'),
      alt: l(
        'Snowfield Lounge in VRChat: a purple night sky, pink snowfield, full moon, crescent monuments and falling heart-shaped snow',
        'VRChatワールド「とも旅プラネット 雪原ラウンジ」。紫の夜空とピンクの雪原に、満月と三日月のモニュメント、ハートの雪が舞う景色',
        'VRChat世界“Tomo Travel Planet 雪原酒廊”：紫色夜空与粉色雪原上，满月、新月雕塑与飘落的心形雪花相映',
      ),
    },
    gallery: {
      pc: [
        {
          src: img('works/tomo-planet-snowfield/lounge.webp'),
          alt: l(
            'Moon-viewing lounge deck with lanterns, seating for six and interactive snowballs',
            '灯籠の明かりがゆらめく月見席と、手に取って投げ合える雪玉の台',
            '灯笼微光摇曳的赏月席，以及可以拾起互掷的雪球台',
          ),
        },
        {
          src: img('works/tomo-planet-snowfield/rest.webp'),
          alt: l(
            'Futon resting area where visitors can lie back and look up at the starry sky',
            '仰向けに寝転んで星空や流れ星を見上げられる布団の休憩スペース',
            '可以仰躺下来仰望星空和流星的被褥休息区',
          ),
        },
        {
          src: img('works/tomo-planet-snowfield/vr-rhythm.webp'),
          alt: l(
            'Built-in 7-song rhythm game playable with VR hand swings or PC keys, with personal best tracking',
            'ワールド内で遊べる7曲収録の音ゲー。VRは手を振って、PCはキー操作でノーツを斬る',
            '世界内置的7曲节奏游戏，VR可挥手切音符，PC可用键盘游玩并记录个人最佳成绩',
          ),
        },
        {
          src: img('works/tomo-planet-snowfield/mirror.webp'),
          alt: l(
            'Round moon mirror with local switches for off, high-quality and lightweight modes',
            'OFF・高画質・軽量を自分の画面だけで切り替えられる「月の鏡」と操作パネル',
            '可仅在本地画面切换关闭、高画质和轻量模式的“月之镜”与控制面板',
          ),
        },
      ],
      sp: [],
    },
    text: {
      en: {
        name: 'Snowfield Lounge',
        short: 'An original VRChat world under a purple night sky, with a moon-viewing lounge, rest area and built-in rhythm game.',
        genre: 'VRChat world (PC and Quest)',
        headline: 'A relaxing moonlit snowfield in VRChat — built for both PC and Quest.',
        summary:
          'An original VRChat world inspired by Tomo Travel. Visitors can relax in the moon-viewing lounge, lie on futons to watch shooting stars, toss snowballs, leave footprints in the snow and play a built-in seven-song rhythm game in VR or on PC.',
        audience: 'VRChat players looking for a calm hangout space with friends, on PC or standalone Quest',
        role: 'Concept, 3D modeling, world lighting, interactive gimmicks and Unity build (PC and Quest)',
        design: [
          {
            title: 'A gentle moonlit atmosphere',
            body: 'Soft moonlight, warm lanterns, occasional shooting stars and heart-shaped snowflakes create a calm night space that feels inviting without being harsh on the eyes.',
          },
          {
            title: 'Personal comfort controls',
            body: 'Each visitor can independently adjust snowfall intensity, ambient snow sound volume and mirror quality (off, high quality or lightweight) without affecting anyone else.',
          },
          {
            title: 'Relaxation plus playful gimmicks',
            body: 'Alongside quiet seating and futons, visitors can throw synced snowballs or step into a built-in 7-song rhythm game with saved personal bests and an instance leaderboard.',
          },
        ],
        features: [
          'Compatible with both PC VR / Desktop and standalone Meta Quest',
          'Footprints and crisp snow footsteps when walking across the field',
          'Moon-viewing seating for 6 and 3 futon beds for stargazing',
          'Built-in 7-song rhythm game (4 difficulties, PC keys and VR hand-swing saber play)',
          'Saved personal settings and best scores with an in-instance leaderboard',
          'Synced throwable snowballs that return automatically',
          'Round moon mirror with Off, High-quality and Lightweight toggles',
          'Local control panels for snowfall amount and ambient sound volume',
        ],
      },
      ja: {
        name: 'とも旅プラネット 雪原ラウンジ',
        short: '紫の夜空とピンクの雪原で月を眺め、音楽や音ゲーも楽しめるVRChat用オリジナルワールド。',
        genre: 'VRChatワールド（PC / Quest）',
        headline: '月を眺めてくつろぎ、音ゲーでも遊べるVRChatオリジナルワールド。',
        summary:
          '「とも旅ちゃんねる」の世界観をもとに制作した、PC・Quest両対応のVRChatワールドです。月見席や布団でのんびり過ごせるほか、歩くと雪に足跡と足音が残る演出、投げ合える雪玉、月の鏡、さらにVRでもPCでも遊べる7曲収録のノーツ斬り音ゲーまで組み込んでいます。',
        audience: 'VRChatで友達とゆっくり話したり、音楽やミニゲームを楽しんだりしたいPC・Questユーザー',
        role: '企画・3Dモデリング・ライティング・ギミック実装・Unityビルド（PC / Quest）',
        design: [
          {
            title: '目にやさしく幻想的な夜の世界観',
            body: '紫の夜空とピンクの雪原に、やわらかな月明かりと灯籠の光を組み合わせました。ときどき流れる流れ星やハートの雪で、長く居たくなる空気感をつくっています。',
          },
          {
            title: '一人ひとりに合わせられる快適設定',
            body: '降る雪の量、雪の環境音、月の鏡（OFF・高画質・軽量）はすべて自分の画面だけに反映されるため、端末の性能や好みに合わせて快適に過ごせます。',
          },
          {
            title: 'くつろぎと遊びの両立',
            body: '月見席や星空を見上げられる布団に加え、同期して投げ合える雪玉や、7曲・4難易度で遊べて自己ベストが保存される音ゲーも用意しています。',
          },
        ],
        features: [
          'PC版（VR・デスクトップ）および Quest 単体版に対応',
          '歩くと雪面に足跡が残り、雪を踏む足音が鳴る演出',
          '月見席（6席）と、仰向けに寝転んで星空を見上げられる布団（3組）',
          '7曲・4難易度収録のワールド内蔵リズムゲーム（PCキー操作・VR両対応）',
          '設定や自己ベストの保存機能と、同じインスタンス内のランキング表示',
          'ほかの人にも同期して見える、拾って投げられる雪玉',
          'OFF・高画質・軽量を切り替えられる「月の鏡」',
          '雪の量（0〜200%）と環境音の音量を調整できるパネル',
        ],
      },
      zh: {
        name: 'Tomo Travel Planet 雪原酒廊',
        short: '在紫色夜空与粉色雪原下赏月、听音乐、玩节奏游戏的VRChat原创世界。',
        genre: 'VRChat世界（PC / Quest）',
        headline: '既能静静赏月休息，也能游玩节奏游戏的VRChat原创世界。',
        summary:
          '基于“Tomo Travel”世界观打造的VRChat原创世界，同时支持PC与Quest。访客可以在赏月席小坐、躺在被褥上仰望星空、互掷雪球、在雪地上留下脚印，还可以用VR挥手或PC按键游玩内置的7首乐曲节奏游戏。',
        audience: '想在VRChat里和朋友轻松聊天、体验音乐与小游戏的PC及Quest用户',
        role: '策划・3D建模・灯光・互动机关开发・Unity打包（PC / Quest）',
        design: [
          {
            title: '柔和梦幻的月夜氛围',
            body: '紫色夜空搭配粉色雪原、柔和月光与温暖灯笼，点缀偶尔划过的流星和心形雪花，营造久待也舒适的空间。',
          },
          {
            title: '照顾每位访客的本地设置',
            body: '降雪量、环境音效音量以及月之镜的画质（关闭・高画质・轻量）都仅在本地生效，可根据设备性能和个人喜好自由调节。',
          },
          {
            title: '放松与互动兼备',
            body: '除了安静的赏月席与星空被褥，还加入了全员同步的雪球互动，以及可保存个人最佳成绩并显示房间排行榜的7曲节奏游戏。',
          },
        ],
        features: [
          '同时支持PC（VR与桌面）以及Meta Quest独立版',
          '在雪地上行走会留下脚印并响起踩雪音效',
          '6人赏月席与3组可仰望星空的被褥休息区',
          '内置7首曲目・4档难度的节奏游戏（支持PC按键与VR挥手切音符）',
          '保存个人设置与最高分，并显示同一房间的排行榜',
          '可拾起并互掷、自动复位的同步雪球',
          '支持关闭・高画质・轻量切换的“月之镜”',
          '可自由调节降雪量与环境音音量的本地面板',
        ],
      },
    },
  },
  {
    slug: 'futeneko-avatar',
    kind: 'vrchat',
    tint: '#1A1728',
    glow: '#F2A359',
    cover: {
      src: img('works/futeneko-avatar/cover.webp'),
      alt: l(
        'Futeneko original 3D cat avatar for VRChat wearing a tilted Halloween mini silk hat over one ear',
        'ハロウィン風ミニシルクハットを片耳にちょこんと乗せた、VRChat用3D猫アバター「ふてねこ」',
        '单耳斜戴万圣节风格迷你礼帽的VRChat原创3D猫咪虚拟形象“Futeneko”',
      ),
    },
    gallery: {
      pc: [
        {
          src: img('works/futeneko-avatar/hat-closeup.webp'),
          alt: l(
            'Close-up of the detachable Halloween mini silk hat with ribbon, gold buckle, pumpkin charm and bat wings',
            '着脱可能なハロウィン風ミニシルクハットのクローズアップ。リボン、ゴールドバックル、ミニかぼちゃ、コウモリ羽を造形',
            '可摘戴的万圣节迷你礼帽特写：配有丝带、复古金扣、迷你南瓜与蝙蝠翅膀装饰',
          ),
        },
        {
          src: img('works/futeneko-avatar/base-avatar.webp'),
          alt: l(
            'Base Futeneko avatar with the silk hat toggled off, showing plush felt texture and zipper belly detail',
            'EXメニューで帽子を外した素のふてねこ。ぬいぐるみ風の布目質感とお腹のジッパー＆肉球ワッペン',
            '在菜单中摘下礼帽后的基础形态，呈现毛绒织物质感与腹部的拉链及肉球徽章细节',
          ),
        },
        {
          src: img('works/futeneko-avatar/back-view.webp'),
          alt: l(
            'Back three-quarter view showing the PhysBone-animated tail and ribbon tails on the silk hat',
            '後ろ姿。PhysBoneで自然に揺れる尻尾と、シルクハット後方のリボン飾り',
            '背面视角：展示带有PhysBone自然摆动效果的尾巴与礼帽后方的丝带尾饰',
          ),
        },
      ],
      sp: [],
    },
    text: {
      en: {
        name: 'Futeneko',
        short: 'An original plush-style cat 3D avatar for VRChat with facial expressions, a swishing tail and a toggleable Halloween silk hat.',
        genre: 'VRChat 3D avatar (PC and Quest)',
        headline: 'A plush-style original cat avatar with a toggleable silk hat — optimized for PC and Quest.',
        summary:
          'An original 3D cat avatar built from scratch with Blender and Unity for VRChat. Designed with soft plush fabric textures, tuned VR eye position and arm proportions, eight switchable facial expressions, a PhysBone tail and a detachable Halloween mini silk hat that perches neatly over one ear.',
        audience: 'Creators, streamers and VRChat users looking for an original character avatar or custom accessories',
        role: '3D modeling, texturing, rigging, VR IK tuning, accessory creation and VRChat SDK setup (PC and Quest)',
        design: [
          {
            title: 'Soft plush look and distinct charm',
            body: 'Fine diagonal fabric textures, expressive sleepy eyes, a front zipper and paw-pad patch give the character a handcrafted plush-toy feel in VR.',
          },
          {
            title: 'Toggleable one-ear silk hat',
            body: 'The Halloween mini silk hat fits cleanly over one ear without clipping and can be put on or taken off anytime from VRChat’s radial menu, synced for everyone.',
          },
          {
            title: 'Tuned for real VR movement and Quest',
            body: 'Viewpoint and shoulder-to-arm proportions are calibrated for natural VR posture, and the Quest build stays within the Medium triangle budget (under 15,000 triangles) even with the hat equipped.',
          },
        ],
        features: [
          'Compatible with both PC and standalone Meta Quest (Quest Medium rank maintained)',
          'Full 15-viseme lip sync, automatic blinking and natural eye tracking',
          '8 switchable facial expressions via the Expression Menu',
          'Toggleable Halloween mini silk hat accessory (saved and synced across players)',
          'PhysBone-driven tail that swishes naturally with movement and can be grabbed',
          'VR viewpoint and humanoid rig tuned for comfortable standing and arm posture',
          'Android-compatible toon shaders and shared texture atlases for lightweight rendering',
        ],
      },
      ja: {
        name: 'ふてねこ',
        short: 'ぬいぐるみ風の質感に、8種の表情切替と着脱できるハロウィン風シルクハットを備えたVRChat用3D猫アバター。',
        genre: 'VRChat 3Dアバター（PC / Quest）',
        headline: '表情切替と着脱シルクハットを備えた、PC・Quest両対応のオリジナル猫アバター。',
        summary:
          'BlenderとUnityで制作した、VRChat用のオリジナル3D猫アバターです。ぬいぐるみ風の布目質感とお腹のジッパー・肉球ワッペンを特徴とし、リップシンクや目線追従、PhysBoneで揺れる尻尾、8種類の表情切替に加え、片耳にちょこんと乗るハロウィン風ミニシルクハットをVRChat内のメニューからいつでも着脱できます。',
        audience: 'オリジナルキャラクターのアバター化や、VRChat向けアクセサリ制作を検討しているクリエイター・個人の方',
        role: '3Dモデリング・テクスチャ制作・リギング・VR視点／IK調整・アクセサリ制作・Unityセットアップ（PC / Quest）',
        design: [
          {
            title: 'ぬいぐるみのようなやさしい質感',
            body: '細かな布目のテクスチャ、ジト目の表情、お腹のジッパーや肉球ワッペンまで丁寧に作り込み、VR空間で近くから見ても愛着のわく仕上がりを目指しました。',
          },
          {
            title: '片耳にちょこんと乗る着脱式シルクハット',
            body: '猫耳が突き抜けない形状でフィットさせたハロウィン風ミニシルクハットを制作。VRChat内のEXメニューからワンタップで付け外しでき、ほかの人にも同期して見えます。',
          },
          {
            title: 'VRでの自然な動きとQuest軽量化の両立',
            body: 'VR装着時に腕が自然に下りるよう視点とボーン比率を調整。Quest版は帽子込みでも15,000ポリゴン以内（Medium帯）に収まるよう軽量化しています。',
          },
        ],
        features: [
          'PC版および Quest 単体版の両対応（Quest版は帽子込みでMediumランク基準内）',
          '15音素のリップシンク・まばたき・自然な目線追従（Eye Look）',
          'EXメニューから切り替えられる8種類の表情アニメーション',
          'ワンタップで着脱でき、状態保存・他プレイヤー同期に対応したハロウィン風シルクハット',
          '動きに合わせて自然に揺れ、掴むこともできるPhysBone尻尾',
          'VR装着時の立ち姿勢・腕の角度を検証したリグおよび視点調整',
          'モバイル対応トゥーンシェーダーとアトラス化による軽量設計',
        ],
      },
      zh: {
        name: 'Futeneko 傲娇猫',
        short: '拥有毛绒织物质感、8种表情切换与可摘戴万圣节迷你礼帽的VRChat原创3D猫咪虚拟形象。',
        genre: 'VRChat 3D虚拟形象（PC / Quest）',
        headline: '支持表情切换与礼帽摘戴的PC・Quest双端原创猫咪3D形象。',
        summary:
          '使用Blender和Unity打造的VRChat原创3D猫咪虚拟形象。以柔和的毛绒织物质感与腹部拉链、肉球徽章为特色，具备口型同步、视线追踪、PhysBone摆动尾巴与8种表情切换，还配备了一顶单耳斜戴的万圣节迷你礼帽，可在VRChat菜单中随时摘戴。',
        audience: '希望制作原创3D虚拟形象或VRChat专属配饰的创作者与个人用户',
        role: '3D建模・贴图绘制・骨骼绑定・VR视角与IK调优・配饰制作・Unity配置（PC / Quest）',
        design: [
          {
            title: '柔软的毛绒玩偶质感',
            body: '细腻的斜纹织物贴图、慵懒的眼神、腹部拉链与肉球徽章等细节，让角色在VR中近距离观看也充满亲和力。',
          },
          {
            title: '单耳斜戴的可摘戴礼帽',
            body: '万圣节迷你礼帽精准贴合单侧猫耳不穿模，可通过VRChat菜单一键佩戴或摘下，并向其他玩家同步显示。',
          },
          {
            title: '兼顾VR自然姿态与Quest轻量化',
            body: '精细校准了VR视角与肩臂比例，让双臂自然下垂；Quest版即使佩戴礼帽也控制在15,000面以内（Medium等级标准）。',
          },
        ],
        features: [
          '同时支持PC与Meta Quest独立版（Quest版含礼帽保持在Medium面数标准内）',
          '15音素口型同步、自动眨眼与自然视线追踪',
          '可通过表情菜单切换的8种面部表情动画',
          '支持一键摘戴、状态保存与多人同步的万圣节迷你礼帽配饰',
          '随动作自然摆动、支持抓取互动的PhysBone尾巴',
          '针对VR站姿与手臂角度验证校准的人形骨骼与视角设置',
          '采用移动端卡通着色器与贴图图集，保证流畅轻量运行',
        ],
      },
    },
  },
  {
    slug: 'tomo-travel-channel',
    kind: 'video',
    url: 'https://www.youtube.com/@TomoTravel-PM',
    urlLabel: 'youtube.com/@TomoTravel-PM',
    tint: '#1A0F14',
    glow: '#FF5A4F',
    cover: {
      src: img('video/T8fWpREZLpY.webp'),
      alt: l('A thumbnail from Tomo Travel Channel: an episode introducing the new facilities at Takanawa Gateway', '「とも旅ちゃんねる」の動画サムネイル。高輪ゲートウェイの施設を紹介する回', '“Tomo Travel Channel”的视频缩略图：介绍高轮Gateway新设施的一期'),
    },
    text: {
      en: {
        name: 'Tomo Travel Channel',
        short: 'My travel YouTube channel — planned, filmed and edited by me.',
        genre: 'Travel YouTube channel',
        summary:
          'My own YouTube channel sharing the reality of solo travel, mainly in Southeast Asia. I handle everything myself: planning, filming, editing, captions and thumbnails. I also make videos introducing the shops and venues I visit.',
        role: 'Planning, filming, editing and thumbnails',
        features: ['Video planning', 'Filming', 'Editing', 'Captions and subtitles', 'Thumbnail design', 'Travel vlogs', 'Venue promotion', '360° / VR video'],
      },
      ja: {
        name: 'とも旅ちゃんねる',
        short: '企画から撮影・編集まで自分で手がける旅行YouTube。',
        genre: '旅行YouTubeチャンネル',
        summary:
          '東南アジアを中心に、一人旅のリアルを発信している自分のYouTubeチャンネルです。企画、撮影、編集、テロップ、サムネイル制作まで、すべて自分で手がけています。旅先の店舗を紹介する動画も制作しています。',
        role: '企画・撮影・編集・サムネイル制作',
        features: ['動画企画', '撮影', '編集', 'テロップ・字幕', 'サムネイル制作', '旅行Vlog', '店舗プロモーション', '360度・VR動画'],
      },
      zh: {
        name: 'Tomo Travel Channel',
        short: '从策划、拍摄到剪辑全部亲手完成的旅行YouTube频道。',
        genre: '旅行YouTube频道',
        summary:
          '以东南亚为中心，分享独自旅行真实体验的个人YouTube频道。策划、拍摄、剪辑、字幕和缩略图全部亲手完成，也制作介绍旅途中店铺的视频。',
        role: '策划・拍摄・剪辑・缩略图制作',
        features: ['视频策划', '拍摄', '剪辑', '字幕', '缩略图制作', '旅行Vlog', '店铺宣传', '360度・VR视频'],
      },
    },
  },
];

const shot = (s: RawShot | undefined, lang: Lang): Shot | undefined => (s ? { src: s.src, alt: s.alt[lang] } : undefined);

function localize(w: RawWork, lang: Lang) {
  return {
    slug: w.slug,
    kind: w.kind,
    url: w.url,
    urlLabel: w.urlLabel ?? (w.url && new URL(w.url).host),
    apk: w.apk,
    itch: w.itch,
    sharedDomain: w.sharedDomain,
    tint: w.tint,
    glow: w.glow,
    cover: shot(w.cover, lang)!,
    desktop: shot(w.desktop, lang),
    desktopFull: shot(w.desktopFull, lang),
    mobile: shot(w.mobile, lang),
    mobileFull: shot(w.mobileFull, lang),
    gallery: w.gallery && { pc: w.gallery.pc.map((s) => shot(s, lang)!), sp: w.gallery.sp.map((s) => shot(s, lang)!) },
    phones: w.phones?.map((s) => shot(s, lang)!),
    press: w.press && { url: w.press.url, text: w.press.text[lang], link: w.press.link[lang] },
    t: { ...w.text[lang], tabTitle: w.tabTitle },
  };
}
export type LocalizedWork = ReturnType<typeof localize>;

export const workSlugs = works.map((w) => w.slug);
export const worksFor = (lang: Lang) => works.map((w) => localize(w, lang));
export const webWorksFor = (lang: Lang) => worksFor(lang).filter((w) => w.kind === 'web');
export const getWork = (slug: string, lang: Lang) => localize(works.find((w) => w.slug === slug)!, lang);

/** 動画実績で紹介する動画（タイトルは独自の説明文。YouTube上の題名とは異なります） */
const rawVideos = [
  {
    id: 'T8fWpREZLpY', length: '20:58', thumb: img('video/T8fWpREZLpY.webp'),
    text: {
      en: { title: 'A spot guide to the new facilities at Takanawa Gateway, Tokyo', tag: 'Spot guide' },
      ja: { title: '東京・高輪ゲートウェイの新施設を紹介するスポットガイド', tag: '施設紹介' },
      zh: { title: '介绍东京高轮Gateway新设施的景点指南', tag: '景点介绍' },
    },
  },
  {
    id: 'l4wZmpjWOeE', length: '21:49', thumb: img('video/l4wZmpjWOeE.webp'),
    text: {
      en: { title: 'From Manila’s airport to the city: a trip-prep guide', tag: 'Travel guide' },
      ja: { title: 'マニラの空港から市内中心部まで、旅の準備をまとめたガイド', tag: '旅行ガイド' },
      zh: { title: '从马尼拉机场到市中心的出行准备指南', tag: '旅行指南' },
    },
  },
  {
    id: 'r8HFuXCMu74', length: '20:03', thumb: img('video/r8HFuXCMu74.webp'),
    text: {
      en: { title: 'Walking Train Street in Hanoi, Vietnam — a travel vlog', tag: 'Travel vlog' },
      ja: { title: 'ベトナム・ハノイのトレインストリートを歩く旅行Vlog', tag: '旅行Vlog' },
      zh: { title: '漫步越南河内火车街的旅行Vlog', tag: '旅行Vlog' },
    },
  },
  {
    id: 'uf67dP5Cg70', length: '17:50', thumb: img('video/uf67dP5Cg70.webp'),
    text: {
      en: { title: 'Inside a lounge in Manila — a venue feature', tag: 'Venue feature' },
      ja: { title: 'マニラのラウンジを取材した店舗紹介', tag: '店舗紹介' },
      zh: { title: '实地探访马尼拉酒廊的店铺介绍', tag: '店铺介绍' },
    },
  },
];
export const videosFor = (lang: Lang) =>
  rawVideos.map((v) => ({ id: v.id, length: v.length, thumb: v.thumb, t: v.text[lang], url: `https://www.youtube.com/watch?v=${v.id}` }));
export type LocalizedVideo = ReturnType<typeof videosFor>[number];

/** 英字だけの名前は英語の見出し書体で表示する */
export const isLatin = (s: string) => /^[\x20-\x7E]+$/.test(s);
