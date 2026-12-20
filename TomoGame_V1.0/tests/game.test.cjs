// Run with node --test tests/game.test.cjs
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const folder = path.resolve(__dirname, '..');
const source = ['objects','round'].map(name => fs.readFileSync(path.join(folder,'js',name+'.js'),'utf8')).join('\n');
const { Round, CAT_OBJECTS, BOMB_OBJECT, TAMA12_OBJECT, BGM_LIST, SKILLS, COMBO_MS, STEP } =
    vm.runInNewContext(source+'\n({Round,CAT_OBJECTS,BOMB_OBJECT,TAMA12_OBJECT,BGM_LIST,SKILLS,COMBO_MS,STEP})',
        { Matter: require('../js/vendor/matter.min.js') });
const cat = n => CAT_OBJECTS[n-1];
function setup() {
    const game = new Round(() => {});
    game.current = cat(1);
    game.next = cat(2);
    return game;
}
function advance(game,ms) {
    for(let i=0;i<Math.ceil(ms/STEP);i++) game.step();
}

test('all portraits, skill movies and songs resolve to matching local files', () => {
    const names = [...CAT_OBJECTS,TAMA12_OBJECT,BOMB_OBJECT].map(c => c.image)
        .concat(BGM_LIST.map(t => t.file),SKILLS.map(s => 'assets/'+s.file+'.mp4'),'assets/yoshiki.mp4');
    for(const file of names) {
        assert.ok(fs.readdirSync(path.join(folder,path.dirname(file))).includes(path.basename(file)),file);
    }
});

test('two drops produce one higher-level portrait and the correct points', () => {
    const g = setup();
    g.next = cat(1);
    g.aim(-10);
    g.drop();
    g.drop();
    assert.equal(g.balls.length,1);
    advance(g,1500);
    g.drop();
    advance(g,1500);
    assert.equal(g.balls.length,1);
    assert.equal(g.balls[0].plugin.cat,cat(2));
    assert.equal(g.score,3);
    assert.equal(g.merges,1);
});

test('simultaneous three-way contact consumes each body only once', () => {
    const g = setup();
    [149,197,245].forEach(x => g.spawn(cat(1),x,500));
    g.step();
    assert.equal(g.merges,1);
    assert.equal(g.balls.length,2);
});

test('fifth merge doubles points and inactivity ends the chain', () => {
    const g = setup();
    for(let i=0;i<5;i++) {
        g.merge(g.spawn(cat(1),90,300),g.spawn(cat(1),150,300));
        g.remove(g.balls[0]);
    }
    assert.equal(g.score,3+7+9+11+26);
    assert.equal(g.maxCombo,5);
    advance(g,COMBO_MS+10);
    assert.equal(g.combo,0);
});

test('Lv.11 pair clears the board and doubles total score', () => {
    const g = setup();
    g.score = 250;
    g.spawn(cat(1),40,550);
    g.spawn(cat(11),220,280);
    g.spawn(cat(11),220,500);
    g.step();
    assert.equal(g.score,500);
    assert.equal(g.balls.length,0);
});

test('hold can draw a bomb and rerolls are distinct and limited', () => {
    const g = setup();
    g.next = BOMB_OBJECT;
    g.hold();
    assert.equal(g.held,cat(1));
    assert.equal(g.current,BOMB_OBJECT);
    g.hold();
    g.reroll();
    assert.equal(g.holds,4);
    assert.equal(g.rerolls,5);
    g.next = cat(3);
    g.skipBomb();
    for(let i=0;i<5;i++) {
        const old = g.current;
        g.reroll();
        assert.notEqual(g.current,old);
    }
    const current = g.current;
    g.reroll();
    assert.equal(g.current,current);
    g.current = BOMB_OBJECT;
    g.drop();
    assert.equal(g.score,50);
});

test('special selection pauses time, resolves once and advances the queue', () => {
    const g = setup();
    g.spawn(cat(7),200,400);
    g.current = TAMA12_OBJECT;
    g.drop();
    assert.equal(g.stage,'select');
    advance(g,4000);
    assert.equal(g.time,0);
    g.selectAt(200,400);
    assert.equal(g.stage,'video');
    g.applySkill();
    advance(g,500);
    assert.equal(g.stage,'play');
    assert.equal(g.current,cat(2));
    assert.equal(g.balls.length,0);
    assert.equal(g.score,28);
});

for(const skill of SKILLS) {
    test('Lv.'+skill.level+' activates after the delay and returns control', () => {
        const g = setup();
        for(let i=0;i<skill.count;i++) g.spawn(cat(skill.level),50+i*60,300);
        if (skill.level === 4) for(let i=0;i<3;i++) g.spawn(cat(2),80+i*100,460);
        g.time = 1010;
        g.checkSkills(g.balls);
        assert.equal(g.stage,'play');
        g.time += 2100;
        g.checkSkills(g.balls);
        if (skill.select) {
            assert.equal(g.stage,'select');
            g.selectAt(50,300);
            g.confirm();
        }
        assert.equal(g.stage,'video');
        assert.equal(g.skill,skill);
        g.applySkill();
        advance(g,2500);
        assert.equal(g.stage,'play');
        if (skill.spawn) assert.ok(g.maxLevel>=skill.spawn);
        assert.ok(g.score>0);
    });
}

test('overflow allows two rescue drops and a single revive', () => {
    const g = setup();
    const top = g.spawn(cat(4),100,90);
    top.speed = 0;
    g.time=1200;
    g.checkDanger([top]);
    assert.equal(g.danger,true);
    for(let i=0;i<2;i++) {
        g.current = cat(3);
        g.drop();
        g.advance();
        g.checkDanger([top]);
        assert.equal(g.stage,'play');
    }
    g.time+=1600;
    g.checkDanger([top]);
    assert.equal(g.stage,'over');
    g.revive();
    assert.equal(g.ready,true);
    assert.equal(g.danger,false);
    assert.equal(g.balls.length,0);
    g.stage='over';
    g.revive();
    assert.equal(g.stage,'over');
});

test('each menu trigger targets a unique dialog and every SVG icon resolves', () => {
    const html = fs.readFileSync(path.join(folder,'index.html'),'utf8');
    const ids = Array.from(html.matchAll(/\bid="([^"]+)"/g), m => m[1]);
    assert.equal(new Set(ids).size,ids.length);
    for (const [,id] of html.matchAll(/data-open="([^"]+)"/g)) assert.ok(html.includes('<dialog id="'+id+'"'),id);
    for (const [,id] of html.matchAll(/<use href="#([^"]+)"/g)) assert.ok(html.includes('<symbol id="'+id+'"'),id);
});

test('offline cache includes the exact versioned scripts, styles and application icons', () => {
    const sw = fs.readFileSync(path.join(folder,'sw.js'),'utf8');
    const core = vm.runInNewContext(sw+'\nCORE',{self:{addEventListener(){}}});
    const html = fs.readFileSync(path.join(folder,'index.html'),'utf8');
    const manifest = JSON.parse(fs.readFileSync(path.join(folder,'manifest.json'),'utf8'));
    for (const asset of core) assert.ok(fs.existsSync(path.join(folder,asset.split('?')[0])), asset);
    for (const [,url] of html.matchAll(/(?:src|href)="((?:js\/|style\.css|assets\/)[^"]*)"/g)) {
        assert.ok(core.includes('./'+url),url);
    }
    for(const icon of manifest.icons) assert.ok(core.includes('./'+icon.src),icon.src);
});

test('a ball pushed beyond the edge returns to the arena', () => {
    const g = setup();
    const ball = g.spawn(cat(3),170,360);
    const { Body } = require('../js/vendor/matter.min.js');
    Body.setPosition(ball,{x:-525, y:360});
    g.step();
    assert.ok(ball.position.x >= ball.circleRadius);
    assert.equal(g.balls.length,1);
});
