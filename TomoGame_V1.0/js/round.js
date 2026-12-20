// Fixed world coordinates keep the difficulty independent of viewport size and refresh rate.
const FIELD = { width: 440, height: 660, inset: 6, limit: 112, top: 8 };
const STEP = 1000 / 60;
const COMBO_MS = 2400;
const FEVER = 5;
const SKILLS = [
    { level: 1, count: 6, file: 'sakashinskill', clear: [1, 2], points: 5, delay: 720,
        text: '6個集まると、Lv.1とLv.2を引き寄せて消します。' },
    { level: 2, count: 6, file: 'tama2skill', select: 3,
        text: '6個集まると、Lv.6以下の玉を最大3個選んで消せます。' },
    { level: 3, count: 5, file: 'skill3', clear: [1, 2, 3], points: 8,
        text: '5個集まると、Lv.3以下の玉をランダムに最大5個消します。' },
    { level: 4, count: 6, file: 'skill4', clear: [3, 4], points: 10, delay: 530, spawn: 10,
        text: 'Lv.4が6個、Lv.2が3個以上でLv.3とLv.4を消し、Lv.10が登場。すでにLv.10がいるときは発動しません。' },
    { level: 5, count: 4, file: 'skill5', clear: [3, 5], points: 8, spawn: 6,
        text: '4個集まると、Lv.3とLv.5が消えてLv.6が登場します。' }
];
const SPECIAL = { file: 'yoshiki', select: 1, text: '好きな玉を1つ選んで消せます。' };
const { Engine, Bodies, Body, Composite, Events } = Matter;
const clamp = (n, lo, hi) => Math.max(lo, Math.min(hi, n));

function randomOrb(allowSpecial = true, exclude) {
    if (allowSpecial) {
        if (Math.random() < TAMA12_CHANCE) return TAMA12_OBJECT;
        if (Math.random() < BOMB_CHANCE) return BOMB_OBJECT;
    }
    const pool = CAT_OBJECTS.slice(0, DROPPABLE_MAX_LEVEL).filter(cat => cat !== exclude);
    return pool[Math.floor(Math.random() * pool.length)];
}

class Round {
    constructor(emit) {
        this.emit = emit;
        this.engine = Engine.create({ gravity: { x: 0, y: 1.35 }, positionIterations: 8 });
        const { width, height, inset } = FIELD;
        const wall = { isStatic: true, friction: .38, restitution: .06 };
        Composite.add(this.engine.world, [
            Bodies.rectangle(inset-200, height/2, 400, height*3, wall),
            Bodies.rectangle(width-inset+200, height/2, 400, height*3, wall),
            Bodies.rectangle(width/2, height-inset+200, width*2, 400, wall),
            // Leave a little headroom, but keep bomb launches and last drops reachable.
            Bodies.rectangle(width/2, -212, width*2, 400, wall)
        ]);
        this.contacts = [];
        Events.on(this.engine, 'collisionStart', ({pairs}) => {
            for (const {bodyA,bodyB} of pairs) {
                if (bodyA.plugin.cat && bodyA.plugin.cat.level === bodyB.plugin.cat?.level) {
                    this.contacts.push([bodyA, bodyB]);
                }
            }
        });
        this.time = this.score = this.combo = this.maxCombo = this.merges = 0;
        this.comboEnd = this.maxLevel = this.readyAt = this.drops = 0;
        this.stage = 'play';
        this.continued = false;
        this.danger = false;
        this.moves = 2;
        this.graceUntil = 0;
        this.skillSince = new Map();
        this.selected = [];
        this.holds = this.rerolls = 5;
        this.held = null;
        this.current = randomOrb(false);
        this.next = randomOrb();
        this.aim(width / 2);
    }

    get balls() { return Composite.allBodies(this.engine.world).filter(b => b.plugin.cat); }
    get ready() { return this.stage === 'play' && !this.readyAt; }

    aim(x) {
        const margin = FIELD.inset + this.current.radius + 1;
        this.x = clamp(x, margin, FIELD.width - margin);
    }

    advance() {
        this.current = this.next;
        this.next = randomOrb();
        this.readyAt = 0;
        this.aim(this.x);
        this.emit('hud');
    }

    hold() {
        if (!this.ready || !this.holds || this.current.isBomb) return;
        this.holds--;
        [this.current, this.held] = [this.held, this.current];
        if (!this.current) this.advance();
        this.aim(this.x);
        this.emit('click');
        this.emit('hud');
    }

    reroll() {
        if (!this.ready || !this.rerolls || this.current.isBomb) return;
        this.rerolls--;
        this.current = randomOrb(false, this.current);
        this.aim(this.x);
        this.emit('click');
        this.emit('hud');
    }

    skipBomb() {
        if (!this.ready || !this.current.isBomb) return;
        this.advance();
        this.emit('click');
    }

    drop() {
        if (!this.ready || this.moves === 0) return;
        const cat = this.current;
        if (this.danger) {
            this.moves--;
            this.graceUntil = this.time + 1500;
        }
        this.drops++;
        if (cat.isYoshiki && this.balls.length) {
            this.beginSkill(SPECIAL);
            return;
        }
        this.readyAt = this.time + 340;
        if (cat.isBomb) {
            for (const ball of this.balls) {
                Body.setVelocity(ball, {x: Math.random()*13-6.5, y: -6-Math.random()*7});
                Body.setAngularVelocity(ball, (Math.random()-.5)*.25);
            }
            this.score += 50;
            this.emit('blast', {x: this.x, y: 155, text: 'BOMB  +50', cat});
        } else if (cat.isYoshiki) {
            this.emit('notice', '消せる玉がありません');
        } else {
            this.spawn(cat, this.x, FIELD.top + cat.radius);
            this.emit('drop');
        }
        this.emit('hud');
    }

    spawn(cat, x, y, merged = false) {
        const r = cat.radius;
        const margin = FIELD.inset + r;
        const ball = Bodies.circle(clamp(x, margin, FIELD.width-margin), Math.min(y, FIELD.height-margin), r, {
            restitution: .14, friction: .36, frictionStatic: .44,
            frictionAir: .012, density: cat.level <= 4 ? .0015 : .001,
            plugin: { born: this.time, merged }
        }, 36);
        // Matter clones the options object. Keep a shared portrait for the sprite cache.
        ball.plugin.cat = cat;
        Composite.add(this.engine.world, ball);
        Body.setVelocity(ball, {x: 0, y: merged ? -2.2 : 2.8});
        this.maxLevel = Math.max(this.maxLevel, cat.level);
        return ball;
    }

    remove(ball) {
        if (ball.plugin.removed) return false;
        ball.plugin.removed = true;
        Composite.remove(this.engine.world, ball);
        return true;
    }

    merge(a, b) {
        if (a.plugin.removed || b.plugin.removed) return;
        this.remove(a);
        this.remove(b);
        const x = (a.position.x + b.position.x)/2;
        const y = (a.position.y + b.position.y)/2;
        const cat = CAT_OBJECTS[a.plugin.cat.level];
        this.merges++;
        this.combo++;
        this.maxCombo = Math.max(this.maxCombo, this.combo);
        this.comboEnd = this.time + COMBO_MS;
        if (!cat) {
            for (const ball of this.balls) this.remove(ball);
            this.score *= 2;
            this.emit('blast', {x, y, text: 'ALL CLEAR ×2', cat: a.plugin.cat});
        } else {
            this.spawn(cat, x, y, true);
            const points = (cat.score + (this.combo > 1 ? this.combo * 2 : 0)) * (this.combo >= FEVER ? 2 : 1);
            this.score += points;
            this.emit('merge', {cat, x, y, text: '+' + points, combo: this.combo});
        }
        this.emit('hud');
    }

    checkDanger(balls) {
        const high = balls.filter(b => b.position.y - b.circleRadius < FIELD.limit);
        const settled = high.some(b => this.time-b.plugin.born > 580 && b.speed < .7);
        // A moving ball must not reset the two rescue moves on every bounce.
        if (!high.length) {
            if (!this.danger) return;
            this.clearSince ??= this.time;
            if (this.time - this.clearSince < 280) return;
            this.danger = false;
            this.moves = 2;
            this.emit('hud');
            return;
        }
        this.clearSince = null;
        if (!this.danger && settled) {
            this.danger = true;
            this.emit('hud');
        }
        const timedOut = this.time > this.graceUntil + 1800;
        if (this.danger && this.moves === 0 && this.time >= this.graceUntil && (settled || timedOut)) {
            this.stage = 'over';
            this.combo = 0;
            this.emit('end');
        }
    }

    revive() {
        if (this.stage !== 'over' || this.continued) return;
        this.continued = true;
        for (const ball of this.balls) {
            if (ball.plugin.cat.level <= 3 || ball.position.y - ball.circleRadius < FIELD.limit) {
                this.remove(ball);
            }
        }
        this.moves = 2;
        this.danger = false;
        this.stage = 'play';
        this.skillSince.clear();
        this.emit('hud');
    }

    checkSkills(balls) {
        const counts = Array(12).fill(0);
        for (const b of balls) {
            if (this.time - b.plugin.born >= 1000) counts[b.plugin.cat.level]++;
        }
        for (const skill of SKILLS) {
            const lv = skill.level;
            if (counts[lv] < skill.count || (lv === 4 && (counts[2] < 3 || balls.some(b => b.plugin.cat.level === 10)))) {
                this.skillSince.delete(lv);
                continue;
            }
            if (!this.skillSince.has(lv)) this.skillSince.set(lv, this.time);
            if (this.time-this.skillSince.get(lv) >= 2000 && this.ready && !this.current.isBomb) {
                this.beginSkill(skill);
                return;
            }
        }
    }

    beginSkill(skill) {
        this.skillSince.clear();
        this.skill = skill;
        this.cursor = null;
        this.selected = [];
        this.stage = skill.select ? 'select' : 'video';
        this.emit('hud');
        if (skill.select) this.emit('skill');
        else this.emit('video', skill);
    }

    selectable(ball) {
        return this.stage === 'select' && (this.skill === SPECIAL || ball.plugin.cat.level <= 6);
    }

    selectAt(x, y) {
        const distance = b => Math.hypot(x-b.position.x, y-b.position.y);
        const target = this.balls.filter(b => this.selectable(b) && distance(b) <= b.circleRadius+5)
            .sort((a,b) => distance(a)-distance(b))[0];
        if (!target) return;
        if (this.selected.includes(target)) this.selected = this.selected.filter(b => b !== target);
        else if (this.selected.length < this.skill.select) this.selected.push(target);
        this.emit('click');
        this.emit('hud');
        if (this.skill === SPECIAL) this.confirm();
    }

    confirm() {
        if (this.stage !== 'select' || !this.selected.length) return;
        this.stage = 'video';
        this.emit('hud');
        this.emit('video', this.skill);
    }

    applySkill() {
        if (this.stage !== 'video') return;
        const skill = this.skill;
        this.stage = 'effect';
        this.emit('skill');
        this.targets = skill.select ? this.selected.slice() : this.balls.filter(b => skill.clear.includes(b.plugin.cat.level));
        if (skill.level === 2) {
            // Consume excess Lv.2 orbs so the same stack cannot immediately re-trigger.
            const extra = this.balls.filter(b => b.plugin.cat.level === 2 && !this.selected.includes(b));
            this.targets.push(...extra.slice(4, 6));
        }
        if (skill.level === 3) {
            for (let i = this.targets.length - 1; i > 0; i--) {
                const j = Math.floor(Math.random() * (i+1));
                [this.targets[i],this.targets[j]] = [this.targets[j],this.targets[i]];
            }
            this.targets.length = Math.min(this.targets.length, 5);
        }
        if (skill.level === 4) {
            for (const b of this.targets) Body.setVelocity(b, {x: Math.random()*4-2, y: -9});
        }
        this.effectAt = this.time + (skill.delay || 0);
        this.emit('hud');
    }

    stepEffect() {
        if (this.time < this.effectAt) {
            if (this.skill.level === 1) {
                for (const b of this.targets) {
                    if (!b.plugin.removed) Body.applyForce(b,b.position,{
                        x:(FIELD.width/2-b.position.x)*.00002, y:-.004
                    });
                }
            }
            return;
        }
        const ball = this.targets.shift();
        if (ball) {
            if (this.remove(ball)) {
                const cat = ball.plugin.cat;
                const points = this.skill.points ?? (this.selected.includes(ball) ? cat.score : 0);
                this.score += points;
                this.emit('blast', {...ball.position, cat, text: points ? '+'+points : ''});
                this.effectAt = this.time + 90;
                this.emit('hud');
            }
            return;
        }
        if (this.skill.spawn) {
            const cat = CAT_OBJECTS[this.skill.spawn-1];
            this.spawn(cat, FIELD.width/2, FIELD.limit + cat.radius, true);
            this.emit('merge', {x: FIELD.width/2, y: FIELD.limit+cat.radius, cat, text: 'Lv.'+cat.level});
        }
        this.selected = [];
        this.stage = 'play';
        if (this.skill === SPECIAL) this.advance();
        this.skill = null;
        this.emit('hud');
    }

    step() {
        if (this.stage !== 'play' && this.stage !== 'effect') return;
        this.time += STEP;
        if (this.combo && this.time >= this.comboEnd) {
            this.combo = 0;
            this.emit('hud');
        }
        Engine.update(this.engine, STEP);
        // Mutate the world after Matter has finished resolving the contact batch.
        for (const pair of this.contacts) this.merge(...pair);
        this.contacts.length = 0;
        const balls = this.balls;
        // Overlapping large merges can momentarily push a neighbour through a wall.
        for (const ball of balls) {
            const {x,y} = ball.position;
            if (x < 0 || x > FIELD.width || y < 0 || y > FIELD.height) {
                const r = ball.circleRadius;
                Body.setPosition(ball, {
                    x: clamp(x, FIELD.inset+r, FIELD.width-FIELD.inset-r),
                    y: clamp(y, r-12, FIELD.height-FIELD.inset-r)
                });
                Body.setVelocity(ball, {x:0, y:0});
            }
        }
        if (this.stage === 'effect') return this.stepEffect();
        if (this.readyAt && this.time >= this.readyAt) this.advance();
        this.checkDanger(balls);
        if (this.stage === 'play') this.checkSkills(balls);
    }
}
