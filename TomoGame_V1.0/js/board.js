class Board {
    constructor(canvas) {
        this.canvas = canvas;
        this.ctx = canvas.getContext('2d');
        this.bursts = [];
        this.resize();
    }

    resize() {
        const width = Math.ceil(this.canvas.clientWidth * Math.min(2.5, window.devicePixelRatio || 1));
        if (!width || this.canvas.width === width) return;
        this.canvas.width = width;
        this.canvas.height = Math.round(width * FIELD.height / FIELD.width);
        this.ctx.setTransform(width/FIELD.width, 0, 0, this.canvas.height/FIELD.height, 0, 0);
        this.ctx.imageSmoothingQuality = 'high';
    }

    circle(x,y,r,fill,stroke,weight = 2) {
        const ctx = this.ctx;
        ctx.beginPath();
        ctx.arc(x,y,r,0,2*Math.PI);
        if (fill) {
            ctx.fillStyle = fill;
            ctx.fill();
        }
        if (stroke) {
            ctx.strokeStyle = stroke;
            ctx.lineWidth = weight;
            ctx.stroke();
        }
    }

    text(value, x, y, size, color) {
        const ctx = this.ctx;
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.lineJoin = 'round';
        ctx.font = '1000 '+size+'px Nunito, sans-serif';
        ctx.lineWidth = size * .19;
        ctx.strokeStyle = '#11134a';
        ctx.fillStyle = color;
        ctx.strokeText(value,x,y);
        ctx.fillText(value,x,y);
    }

    drawOrb(cat,x,y,r,angle,numbers) {
        const ctx = this.ctx;
        this.circle(x,y+2,r,'#07093760');
        ctx.save();
        ctx.translate(x,y);
        ctx.rotate(angle);
        ctx.drawImage(Orbs.texture(cat),-r,-r,2*r,2*r);
        ctx.restore();
        if (cat.level && numbers) {
            const s = clamp(r*.33,13,21);
            this.circle(x,y+r-s*.55,s*.76,'#161948',Orbs.color(cat));
            this.text(cat.level,x,y+r-s*.51,s,'#fff');
        }
    }

    guide(round,balls) {
        const {current:cat, x} = round;
        if (cat.isBomb || cat.isYoshiki) return;
        const r = cat.radius;
        const top = FIELD.top+2*r;
        let y = FIELD.height-FIELD.inset-r;
        let hit;
        for (const ball of balls) {
            const dx = Math.abs(ball.position.x - x);
            const distance = r+ball.circleRadius;
            if (dx >= distance || ball.position.y < FIELD.top+r) continue;
            const contact = ball.position.y-Math.sqrt(distance**2-dx**2);
            if (contact < y) {
                y = contact;
                hit = ball;
            }
        }
        y = Math.max(y, FIELD.top+r);
        const match = hit && hit.plugin.cat.level === cat.level;
        const color = match ? '#fff786' : Orbs.color(cat);
        if (match) this.circle(hit.position.x,hit.position.y,hit.circleRadius+3,null,color,4);
        for (let i=top+10; i<y-r-6; i+=13) {
            if (!round.drops && i>265 && i<435 && Math.abs(x-FIELD.width/2)<125) continue;
            this.circle(x,i,2.1,color+'be');
        }
        this.circle(x,y,r-1,color+'25',color+'d4',2.4);
        this.circle(x,y,3,color);
    }

    burst(data,time) {
        this.bursts.push({...data, time});
    }

    drawBurst(fx, t, reduce) {
        const {x,y,cat,text,combo} = fx;
        const ctx = this.ctx;
        const color = Orbs.color(cat);
        ctx.save();
        ctx.globalAlpha = 1 - Math.max(0,(t-.62)/.38);
        if (!reduce && t < .66) {
            const p = t/.66;
            const dist = cat.radius*(.6+.9*(1-(1-p)**3));
            ctx.save();
            ctx.globalAlpha = 1-p;
            this.circle(x,y,dist,null,color,5*(1-p));
            for (let i=0;i<12;i++) {
                const a = i*Math.PI/6 + .12;
                const d = dist + (i%2 ? 13 : 31)*p;
                const dx = x+Math.cos(a)*d;
                const dy = y+Math.sin(a)*d+30*p*p;
                if (i%2) this.circle(dx,dy,4,color);
                else {
                    ctx.save();
                    ctx.translate(dx,dy);
                    ctx.rotate(p+i);
                    ctx.beginPath();
                    for (let j=0; j<8; j++) {
                        const l = j%2 ? 3 : 10;
                        ctx.lineTo(Math.cos(j*Math.PI/4)*l,Math.sin(j*Math.PI/4)*l);
                    }
                    ctx.closePath();
                    ctx.fillStyle = '#fff6a2';
                    ctx.fill();
                    ctx.restore();
                }
            }
            ctx.restore();
        }
        const px = clamp(x, text.length > 6 ? 110 : 69, FIELD.width - (text.length > 6 ? 110 : 69));
        const py = Math.max(combo>1 ? 58 : 26, y-cat.radius*.65-(reduce ? 0 : 79*t));
        if (text) this.text(text,px,py,30,'#fff');
        if (combo>1) this.text(combo+' CHAIN',px,py-31,23,'#ffe154');
        ctx.restore();
    }

    draw(round, prefs) {
        const {ctx} = this;
        const balls = round.balls;
        ctx.clearRect(0,0,FIELD.width,FIELD.height);
        if (round.ready && round.moves) this.guide(round,balls);
        for (const b of balls) {
            const {x,y} = b.position;
            const {cat,born,merged} = b.plugin;
            const t = Math.min((round.time-born)/310,1);
            const pop = !prefs.reducedMotion && merged ? 1-.28*Math.cos(8*t)*(1-t)**3 : 1;
            const angle = prefs.reducedMotion ? 0 : Math.sin(b.angle)*.33;
            if (round.stage === 'select' && !round.selectable(b)) ctx.globalAlpha = .34;
            this.drawOrb(cat,x,y,b.circleRadius*pop,angle,prefs.numbers);
            ctx.globalAlpha = 1;
            if (round.selected.includes(b)) {
                this.circle(x,y,b.circleRadius,'#ff4b7f55','#ffea65',5);
                this.text('✓',x,y,32,'white');
            }
            if (round.stage === 'select' && round.cursor === b) {
                this.circle(x,y,b.circleRadius-5,null,'#fff',4);
            }
        }
        if (round.ready && round.moves) {
            const cat = round.current;
            this.drawOrb(cat,round.x,FIELD.top+cat.radius,cat.radius,0,prefs.numbers);
        }
        this.bursts = this.bursts.filter(fx => round.time-fx.time < 850);
        for (const fx of this.bursts) this.drawBurst(fx,(round.time-fx.time)/850,prefs.reducedMotion);
    }
}
