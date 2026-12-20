// Tomo Game V2.0 — menus, sound and controls
const $ = id => document.getElementById(id);
const all = selector => document.querySelectorAll(selector);
const number = n => n.toLocaleString('ja-JP');
const nameOf = cat => cat.name.split(/[(（]/)[0];
const svg = id => `<svg aria-hidden="true"><use href="#${id}"/></svg>`;
const board = new Board($('game-canvas'));
let round = null;
let highScore = 0;
let startingRecord = 0;
let pointer = null;
let lastFrame = 0;
let elapsed = 0;
let noticeUntil = 0;
let chosen = 0;
let previewing = false;
let audioContext;
const bgm = new Audio();
bgm.volume = .3;
bgm.loop = true;
const settings = {
    sound: true, music: true, numbers: false, video: true,
    reducedMotion: matchMedia('(prefers-reduced-motion: reduce)').matches
};

function read(key) {
    try { return localStorage.getItem('tomogame_'+key); }
    catch { return null; }
}
function write(key,value) {
    try { localStorage.setItem('tomogame_'+key, value); }
    catch { /* In private mode settings still work for this session. */ }
}
function loadSettings() {
    highScore = Math.max(0,parseInt(read('highscore'),10) || 0);
    chosen = clamp(parseInt(read('bgm_index'),10) || 0,0,BGM_LIST.length-1);
    try {
        const stored = JSON.parse(read('preferences'));
        for (const key in settings) if (typeof stored?.[key] === 'boolean') settings[key] = stored[key];
    } catch { /* Ignore corrupt settings. */ }
}

function unlockAudio() {
    if (!settings.sound) return;
    const Context = window.AudioContext || window.webkitAudioContext;
    if (!Context) return;
    audioContext ??= new Context();
    if (audioContext.state === 'suspended') audioContext.resume().catch(() => {});
}
function chime(type, combo = 1) {
    if (!settings.sound || !audioContext || document.hidden) return;
    const notes = {
        drop: [410], click: [680], blast: [250,170], skill: [740,880,1110,1480],
        end: [440,370,330,220], merge: [523,659,784], start: [523,659,784,1047]
    }[type];
    if (!notes) return;
    notes.forEach((hz,i) => {
        const t = audioContext.currentTime + i * (type === 'end' ? .18 : .063);
        const osc = audioContext.createOscillator();
        const gain = audioContext.createGain();
        const f = hz * (type === 'merge' ? Math.pow(2,Math.min(combo-1,8)/12) : 1);
        const length = type === 'click' ? .085 : .23;
        osc.type = type === 'blast' ? 'triangle' : 'sine';
        osc.frequency.setValueAtTime(f,t);
        if (type === 'drop' || type === 'blast') osc.frequency.exponentialRampToValueAtTime(f*.39,t+length);
        gain.gain.setValueAtTime(.0001,t);
        gain.gain.linearRampToValueAtTime(.1,t+.009);
        gain.gain.exponentialRampToValueAtTime(.0001,t+length);
        osc.connect(gain).connect(audioContext.destination);
        osc.start(t);
        osc.stop(t+length);
    });
}

function syncMusic() {
    const listen = document.querySelector('.listen');
    const audible = settings.sound && settings.music;
    const wanted = audible && (round || previewing) && !document.hidden;
    const activePreview = !!(previewing && wanted);
    listen.setAttribute('aria-pressed',String(activePreview));
    listen.setAttribute('aria-label',activePreview ? '試聴を停止' : 'BGMを試聴');
    listen.innerHTML = svg(activePreview ? 'pause' : 'note');
    if (!wanted) {
        bgm.pause();
        return;
    }
    const file = BGM_LIST[chosen].file;
    if (bgm.getAttribute('src') !== file) bgm.src = file;
    bgm.volume = round?.stage === 'video' ? .055 : .3;
    if (bgm.paused) bgm.play().catch(error => {
        if (error.name === 'AbortError') return;
        previewing = false;
        listen.setAttribute('aria-pressed','false');
        listen.setAttribute('aria-label','BGMを再試聴');
        listen.innerHTML = svg('note');
        document.querySelector('.track-no').textContent = '再生できません';
    });
}

function syncSettings() {
    document.body.classList.toggle('reduce',settings.reducedMotion);
    $('sound-btn').innerHTML = svg(settings.sound ? 'sound' : 'silent');
    $('sound-btn').setAttribute('aria-pressed',String(settings.sound));
    $('skill-video').muted = !settings.sound;
    all('[data-pref]').forEach(btn => {
        btn.setAttribute('role','switch');
        btn.setAttribute('aria-checked',String(settings[btn.dataset.pref]));
    });
    write('preferences',JSON.stringify(settings));
    syncMusic();
    if (round) board.draw(round, settings);
}

function pickSong(index, listen = true) {
    chosen = (index+BGM_LIST.length) % BGM_LIST.length;
    const track = BGM_LIST[chosen];
    all('.track-name').forEach(el => { el.textContent = track.name; });
    document.querySelector('.track-no').textContent = `BGM  ${String(chosen+1).padStart(2,'0')} / ${BGM_LIST.length}`;
    all('#playlist button').forEach((el,i) => el.setAttribute('aria-pressed',String(i===chosen)));
    write('bgm_index',chosen);
    if (listen) {
        previewing = !round;
        settings.music = true;
        syncSettings();
    }
}

function makeMenu() {
    for (const level of [3,1,6,4,5]) $('lineup').append(Orbs.icon(CAT_OBJECTS[level-1],288));
    for (const el of all('.recipe')) {
        el.append(Orbs.icon(CAT_OBJECTS[0]), '+', Orbs.icon(CAT_OBJECTS[0]));
        el.insertAdjacentHTML('beforeend',svg('right'));
        el.append(Orbs.icon(CAT_OBJECTS[1],160));
    }
    for (const cat of [...CAT_OBJECTS, TAMA12_OBJECT]) {
        const entry = document.createElement('button');
        entry.innerHTML = `<small>${cat.level ? 'Lv.'+cat.level : 'SPECIAL'}</small>${nameOf(cat)}`;
        entry.prepend(Orbs.icon(cat,160));
        entry.onclick = () => showDetail(cat);
        $('cast-list').append(entry);
        if (cat.level) $('evolution-chart').append(Orbs.icon(cat));
    }
    BGM_LIST.forEach((track,i) => {
        const btn = document.createElement('button');
        btn.innerHTML = `<span>${String(i+1).padStart(2,'0')}</span>${track.name}`;
        btn.onclick = () => {
            pickSong(i);
            $('music').close();
        };
        $('playlist').append(btn);
    });
    $('title-best-score').textContent = number(highScore);
    pickSong(chosen,false);
    syncSettings();
}

function showDetail(cat) {
    $('detail-title').textContent = cat.level ? 'Lv.'+cat.level : 'SPECIAL';
    $('detail-image').replaceChildren(Orbs.icon(cat,320));
    $('detail-name').textContent = cat.name;
    $('detail-desc').innerHTML = cat.description;
    const skill = cat.isYoshiki ? SPECIAL : SKILLS.find(s => s.level === cat.level);
    $('detail-skill').textContent = skill?.text || '';
    const labels = {
        youtube: 'YouTube', youtube_channel: 'YouTubeチャンネル',
        youtube1: '動画 1', youtube2: '動画 2', twitter: 'X', map: 'お店の場所'
    };
    $('detail-links').replaceChildren();
    for (const [id,href] of Object.entries(cat.links)) {
        const link = document.createElement('a');
        link.href = href;
        link.textContent = labels[id] || id;
        link.target = '_blank';
        link.rel = 'noopener noreferrer';
        $('detail-links').append(link);
    }
    openPanel('detail');
}

function isPaused() {
    return document.hidden || Boolean(document.querySelector('dialog[open]'));
}

function openPanel(id) {
    pointer = null;
    const panel = $(id);
    if (id === 'settings') {
        $('settings-title').textContent = round ? '一時停止' : '設定';
        $('resume-btn').textContent = round ? 'ゲームを続ける' : '閉じる';
        $('quit-btn').hidden = !round;
    }
    panel.showModal();
    panel.querySelector('.sheet').scrollTop = 0;
    if (id === 'music') $('playlist').children[chosen].scrollIntoView({block:'center'});
    if (round?.stage === 'video') $('skill-video').pause();
}

function focusBoard() {
    if (round && !isPaused() && round.stage !== 'video') board.canvas.focus({preventScroll:true});
}

function startRound() {
    for (const panel of all('dialog[open]')) panel.close();
    previewing = false;
    round = new Round(handleEvent);
    startingRecord = highScore;
    noticeUntil = elapsed = lastFrame = 0;
    pointer = null;
    board.bursts = [];
    $('title-screen').hidden = true;
    $('game-container').hidden = false;
    document.body.classList.add('playing');
    $('play-hint').hidden = false;
    $('notice').textContent = '';
    board.resize();
    refreshHUD();
    board.draw(round,settings);
    focusBoard();
    unlockAudio();
    chime('start');
    syncMusic();
}

function home() {
    if (round?.stage === 'video') finishVideo(false);
    round = null;
    pointer = null;
    for (const panel of all('dialog[open]')) panel.close();
    document.body.classList.remove('playing');
    $('game-container').hidden = true;
    $('title-screen').hidden = false;
    $('title-best-score').textContent = number(highScore);
    $('start-btn').focus({preventScroll:true});
    syncMusic();
}

function results() {
    refreshHUD();
    const {score, maxLevel, maxCombo, merges, continued} = round;
    $('new-record').hidden = score <= startingRecord;
    $('final-score').textContent = number(score);
    $('highscore').textContent = number(highScore);
    $('final-max-level').textContent = 'Lv.'+maxLevel;
    $('result-combo').textContent = number(maxCombo);
    $('result-merges').textContent = number(merges);
    $('continue-btn').hidden = continued;
    $('restart-btn').classList.toggle('primary',continued);
    const url = document.querySelector('link[rel=canonical]').href;
    const text = `Tomo Game V2.0 で ${number(score)} 点！ 最高Lv.${maxLevel}、最大${maxCombo}連鎖！`;
    $('share-twitter').href = 'https://twitter.com/intent/tweet?' + new URLSearchParams({text,url});
    $('share-line').href = 'https://line.me/R/msg/text/?'+encodeURIComponent(text+' '+url);
    openPanel('game-over');
}

function updatePreview(el,cat) {
    if (el.dataset.src === (cat?.image || '')) return;
    el.dataset.src = cat?.image || '';
    if (cat) el.replaceChildren(Orbs.icon(cat,192));
    else el.innerHTML = svg('swap');
}

function refreshHUD() {
    const {score, combo, maxLevel, moves, danger, current, ready, skill, stage} = round;
    if (score > highScore) {
        highScore = score;
        write('highscore',highScore);
    }
    $('score').textContent = number(score);
    $('score').classList.toggle('long',score >= 10000);
    $('best-score').textContent = number(highScore);
    $('max-level').textContent = maxLevel || '–';
    $('play-hint').hidden = !!round.drops || current.isBomb || current.isYoshiki;
    const fever = combo >= FEVER;
    $('game-container').classList.toggle('fever',fever);
    $('game-container').classList.toggle('danger',danger);
    $('chain-label').textContent = combo ? combo+'連鎖' : 'FEVER';
    $('chain-goal').textContent = fever ? 'FEVER ×2' : '5連鎖で得点2倍';
    all('.segments i').forEach((el,i) => el.classList.toggle('lit',i<combo));
    all('#evolution-chart .orb').forEach((el,i) => el.classList.toggle('top',i+1===maxLevel));
    const reward = ['haa','aya','tomoend'][maxLevel-9];
    $('game-area').style.setProperty('--reward',reward ? 'url(assets/v2/'+reward+'.webp)' : 'none');

    $('hold-count').textContent = round.holds;
    $('reroll-count').textContent = round.rerolls;
    updatePreview($('hold-cat'),round.held);
    updatePreview($('next-cat'),round.next);
    const selecting = stage === 'select';
    $('selection').hidden = !selecting;
    document.querySelector('.up-next').hidden = selecting;
    $('skip-bomb-btn').hidden = !current.isBomb || selecting;
    $('skip-bomb-btn').disabled = !ready || !moves;
    $('hold-btn').hidden = $('reroll-btn').hidden = selecting || !!current.isBomb;
    $('hold-btn').disabled = !ready || !round.holds || !moves;
    $('reroll-btn').disabled = !ready || !round.rerolls || !moves;
    if (selecting) {
        $('select-info').textContent = skill === SPECIAL ? '消したい玉を1つ選択' : `Lv.6以下を選択　${round.selected.length}/3`;
        $('skill-execute-btn').hidden = skill === SPECIAL;
        $('skill-execute-btn').disabled = !round.selected.length;
        board.bursts.length = 0;
        board.draw(round,settings);
    }
    updateNotice();
}

function updateNotice() {
    let text = '';
    if (round.stage === 'select') text = '';
    else if (round.danger) text = round.moves ? 'ピンチ！ あと'+round.moves+'投' : 'ラストチャンス！';
    else if (round.ready && round.current.isBomb) text = 'ボムで盤面をシャッフル！';
    else if (round.ready && round.current.isYoshiki) text = '特殊玉で1つ消せる！';
    else if (noticeUntil > round.time) return;
    $('notice').textContent = text;
}

function handleEvent(type, data) {
    if (type === 'hud') return refreshHUD();
    if (type === 'video') return playVideo(data);
    if (type === 'notice') {
        noticeUntil = round.time + 1100;
        $('notice').textContent = data;
        return;
    }
    chime(type, data?.combo);
    if (type === 'end') results();
    if (type === 'blast' || type === 'merge') {
        board.burst(data,round.time);
        if (!settings.reducedMotion && $('score').animate) {
            $('score').animate([{transform:'scale(1.16)'},{transform:'scale(1)'}],200);
        }
        if (type === 'blast' && data.cat.isBomb && !settings.reducedMotion) {
            $('game-area').animate([0,-4,4,-3,2,0].map(n => ({transform:'translateX('+n+'px)'})),320);
        }
    }
}

const video = $('skill-video');
let videoRemaining = 0;
function playVideo(skill) {
    if (!settings.video) return round.applySkill();
    videoRemaining = 15000;
    $('skill-video-overlay').hidden = false;
    video.muted = !settings.sound;
    video.src = './assets/'+skill.file+'.mp4';
    video.onerror = video.onended = () => finishVideo();
    $('skill-video-skip').focus({preventScroll:true});
    syncMusic();
    resumeVideo();
}
function resumeVideo() {
    if (round?.stage !== 'video' || isPaused()) return;
    const active = round;
    video.play().catch(() => {
        if (active !== round || round.stage !== 'video' || isPaused()) return;
        video.muted = true;
        video.play().catch(() => {
            if (active === round && !isPaused()) finishVideo();
        });
    });
}
function finishVideo(apply = true) {
    if (round?.stage !== 'video') return;
    video.onended = video.onerror = null;
    video.pause();
    video.removeAttribute('src');
    video.load();
    $('skill-video-overlay').hidden = true;
    if (apply) round.applySkill();
    syncMusic();
    focusBoard();
}

function frame(now) {
    requestAnimationFrame(frame);
    const delta = lastFrame ? Math.min(100, now-lastFrame) : 0;
    lastFrame = now;
    if (!round || isPaused() || round.stage === 'over') return;
    if (round.stage === 'video') {
        videoRemaining -= delta;
        if (videoRemaining <= 0) finishVideo();
        return;
    }
    if (round.stage === 'select') return;
    elapsed += delta;
    while (elapsed >= STEP) {
        round.step();
        elapsed -= STEP;
    }
    if (noticeUntil && round.time >= noticeUntil) {
        noticeUntil = 0;
        updateNotice();
    }
    const ratio = round.combo ? clamp((round.comboEnd-round.time)/COMBO_MS,0,1) : 0;
    $('chain-time').style.transform = 'scaleX('+ratio+')';
    board.draw(round,settings);
}

function wireMenu() {
    $('start-btn').onclick = $('restart-btn').onclick = startRound;
    $('continue-btn').onclick = () => {
        $('game-over').close();
        round.revive();
        chime('start');
        focusBoard();
    };
    for (const btn of all('[data-home]')) btn.onclick = home;
    for (const btn of all('[data-open]')) btn.onclick = () => openPanel(btn.dataset.open);
    for (const btn of all('.close')) btn.onclick = () => btn.closest('dialog').close();
    for (const panel of all('dialog')) {
        panel.addEventListener('close', () => {
            focusBoard();
            resumeVideo();
        });
        if (panel.id === 'game-over') panel.oncancel = e => e.preventDefault();
        else panel.onclick = e => { if (e.target === panel) panel.close(); };
    }
    for (const btn of all('[data-pref],#sound-btn')) {
        btn.onclick = () => {
            const key = btn.dataset.pref || 'sound';
            settings[key] = !settings[key];
            if (!settings.sound || !settings.music) previewing = false;
            syncSettings();
            unlockAudio();
            chime('click');
        };
    }
    document.querySelector('.listen').onclick = () => {
        previewing = !previewing;
        if (previewing) settings.music = settings.sound = true;
        syncSettings();
    };
    document.querySelector('.prev').onclick = () => pickSong(chosen-1);
    document.querySelector('.next').onclick = () => pickSong(chosen+1);
    $('skill-video-skip').onclick = () => finishVideo();
    $('skill-execute-btn').onclick = () => round.confirm();
    for (const [id,action] of [['hold-btn','hold'],['reroll-btn','reroll'],['skip-bomb-btn','skipBomb']]) {
        $(id).onclick = () => {
            if (!round || isPaused()) return;
            round[action]();
            focusBoard();
        };
    }
}

function wireBoard() {
    const canvas = board.canvas;
    const coords = e => {
        const rect = canvas.getBoundingClientRect();
        return {
            x: (e.clientX-rect.left)*FIELD.width/rect.width,
            y: (e.clientY-rect.top)*FIELD.height/rect.height
        };
    };
    canvas.onpointerdown = e => {
        if (!e.isPrimary || e.button !== 0 || !round || isPaused()) return;
        if (round.stage !== 'play' && round.stage !== 'select') return;
        pointer = {id:e.pointerId,stage:round.stage};
        canvas.setPointerCapture(e.pointerId);
        focusBoard();
        if (round.stage === 'play') round.aim(coords(e).x);
    };
    canvas.onpointermove = e => {
        if (!round || isPaused() || round.stage !== 'play') return;
        if (e.pointerType === 'mouse' || pointer?.id === e.pointerId) round.aim(coords(e).x);
    };
    canvas.onpointerup = e => {
        if (pointer?.id !== e.pointerId) return;
        const stage = pointer.stage;
        pointer = null;
        if (!round || stage !== round.stage || isPaused()) return;
        const {x,y} = coords(e);
        if (x<0 || x>FIELD.width || y<0 || y>FIELD.height) return;
        if (stage === 'select') {
            round.selectAt(x,y);
            board.draw(round,settings);
        } else {
            round.aim(x);
            round.drop();
        }
    };
    canvas.onpointercancel = canvas.onlostpointercapture = e => {
        if (pointer?.id === e.pointerId) pointer = null;
    };
    document.addEventListener('keydown',e => {
        if (e.ctrlKey || e.altKey || e.metaKey || isPaused()) return;
        if (!round) {
            if (e.key === 'Enter' && e.target === document.body && !e.repeat) startRound();
            return;
        }
        if (e.key === 'Escape') {
            e.preventDefault();
            if (!e.repeat) openPanel('settings');
            return;
        }
        if (e.target.closest('button,a')) return;
        if (round.stage === 'select') {
            const targets = round.balls.filter(b => round.selectable(b));
            if (!targets.length) return;
            if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
                e.preventDefault();
                const index = targets.indexOf(round.cursor);
                const next = index < 0 ? 0 : index + (e.key === 'ArrowLeft' ? -1 : 1);
                round.cursor = targets[(next+targets.length)%targets.length];
            } else if (e.code === 'Space' && !e.repeat) {
                e.preventDefault();
                const {x,y} = (round.cursor || targets[0]).position;
                round.selectAt(x,y);
            } else if (e.key === 'Enter' && !e.repeat) {
                e.preventDefault();
                round.confirm();
            }
            board.draw(round,settings);
            return;
        }
        if (round.stage !== 'play') return;
        if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
            e.preventDefault();
            round.aim(round.x + (e.key === 'ArrowLeft' ? -14 : 14));
        } else if (e.code === 'Space' || e.key === 'Enter') {
            e.preventDefault();
            if (!e.repeat) round.drop();
        } else if (!e.repeat && e.code === 'KeyH') round.hold();
        else if (!e.repeat && e.code === 'KeyR') round.reroll();
    });
    window.addEventListener('resize', () => {
        if (!round) return;
        board.resize();
        board.draw(round,settings);
    });
    document.addEventListener('visibilitychange', () => {
        pointer = null;
        lastFrame = 0;
        if (document.hidden) {
            video.pause();
            if (round && !document.querySelector('dialog[open]')) openPanel('settings');
        }
        syncMusic();
    });
}

loadSettings();
makeMenu();
wireMenu();
wireBoard();
requestAnimationFrame(frame);
