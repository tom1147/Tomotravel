// Render every portrait once at high resolution, then reuse it across the UI and board.
const Orbs = (() => {
    const styles = [
        // rim, shadow, centre of the source portrait, visible diameter, exposure
        ['#59f799', '#00866f', 359, 385, 1.03],
        ['#ff697b', '#b00e51', 363, 378, 1.50],
        ['#bf97ff', '#6320c1', 363, 433, 1.08],
        ['#ff74cb', '#bc217f', 354, 386, 1.15],
        ['#ffad4b', '#d74234', 359, 414, 1.02],
        ['#5dfbff', '#047ad3', 363, 392, 1.01],
        ['#fe78a9', '#bd0b53', 359, 377, 1.32],
        ['#a6befe', '#3452cc', 363, 437, 1.04],
        ['#ffeb63', '#db7e00', 359, 423, 1.02],
        ['#ef8dff', '#7c17b7', 359, 422, 1.16],
        ['#64b4ff', '#3224be', 363, 444, 1.18],
        ['#fff76d', '#f332ad', 360, 438, 1.03],
        ['#ff8e49', '#c90c3e', 354, 395, 1]
    ];
    const cache = new Map();
    const size = 384;
    const index = cat => cat.isBomb ? 12 : cat.isYoshiki ? 11 : cat.level - 1;

    function paint(ctx, cat, image) {
        const [light, dark, cx, diameter, brightness] = styles[index(cat)];
        const gradient = (g, stops) => {
            for (const [t,color] of stops) g.addColorStop(t, color);
            return g;
        };
        const circle = (r, color) => {
            ctx.beginPath();
            ctx.arc(0, 0, r, 0, 2 * Math.PI);
            ctx.fillStyle = color;
            ctx.fill();
        };
        ctx.save();
        ctx.translate(size / 2, size / 2);
        ctx.scale(size / 200, size / 200);
        circle(100, '#142053');
        circle(98.6, gradient(ctx.createLinearGradient(-20,-100,22,100), [
            [0,'#fff'],[.1,light],[.48,dark],[.84,light],[1,'#fff']
        ]));
        circle(95.6, gradient(ctx.createLinearGradient(-36,-100,20,96), [
            [0,'white'],[.16,light],[.54,light],[.87,dark],[1,light]
        ]));
        circle(87.5, dark);
        circle(85.5, 'white');
        ctx.save();
        ctx.beginPath();
        ctx.arc(0,0,84,0,2*Math.PI);
        ctx.clip();
        if (image) {
            ctx.filter = `brightness(${brightness}) saturate(1.08)`;
            ctx.drawImage(image, cx - diameter/2, (image.height-diameter)/2, diameter, diameter, -84,-84,168,168);
        } else {
            ctx.font = '1000 68px Nunito, sans-serif';
            ctx.fillStyle = dark;
            ctx.textAlign = 'center';
            ctx.fillText(cat.level || cat.emoji, 0, 22);
        }
        ctx.restore();
        circle(85, gradient(ctx.createRadialGradient(-5,-10,40,0,0,86), [
            [0,'#1e185000'],[.7,'#19103e0d'],[1,dark+'82']
        ]));
        circle(96, gradient(ctx.createRadialGradient(-35,-70,0,0,0,98), [
            [0,'#ffffff6b'],[.35,'#ffffff00'],[.8,'#ffffff00'],[1,light+'55']
        ]));
        ctx.fillStyle = '#fffffff2';
        ctx.beginPath();
        ctx.ellipse(-49, -68, 23, 6, -.59, 0, Math.PI*2);
        ctx.fill();
        ctx.beginPath();
        ctx.arc(-75,-43,4.7,0,2*Math.PI);
        ctx.fill();
        ctx.beginPath();
        ctx.arc(0,0,90,.41,1.15);
        ctx.lineCap = 'round';
        ctx.strokeStyle = '#ffffffaa';
        ctx.lineWidth = 4;
        ctx.stroke();
        ctx.restore();
    }

    function sprite(cat) {
        if (!cache.has(cat)) {
            const surface = document.createElement('canvas');
            surface.width = surface.height = size;
            const ctx = surface.getContext('2d');
            const item = { surface, waiting: [] };
            cache.set(cat, item);
            paint(ctx, cat);
            const image = new Image();
            image.onload = () => {
                paint(ctx, cat, image);
                item.waiting.forEach(draw => draw());
                item.waiting = null;
            };
            image.onerror = () => { item.waiting = null; };
            image.src = cat.image;
        }
        return cache.get(cat);
    }

    function icon(cat, width = 116) {
        const el = document.createElement('canvas');
        el.className = 'orb';
        el.width = el.height = width;
        el.setAttribute('role', 'img');
        el.setAttribute('aria-label', cat.name);
        el.title = cat.name;
        const {surface, waiting} = sprite(cat);
        const ctx = el.getContext('2d');
        ctx.imageSmoothingQuality = 'high';
        const draw = () => ctx.drawImage(surface, 0, 0, width, width);
        draw();
        if (waiting) waiting.push(draw);
        return el;
    }

    return {
        icon,
        color: cat => styles[index(cat)][0],
        texture: cat => sprite(cat).surface
    };
})();
