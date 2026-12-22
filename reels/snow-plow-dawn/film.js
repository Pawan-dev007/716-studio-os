// First Plow: a 716 Lawn Care truck clears a buried Buffalo driveway at dawn.
film({
  title: 'First Plow', seconds: 9, stage: '3d', size: [1080, 1920],
  look: { light: 'dusk', floor: '#a7b2c6', backdrop: '#26324f', top: '#121a30', key: '#c4d4ff', accent: '#ffb347', edge: .18, fillP: .45, haze: .045 },
  lens: { blur: .45, bloom: .55, exposure: 1.05, grain: .03, vignette: .45, saturation: 1.05 },

  moves: {
    'blade.y': [{ t: 0, v: .16 }, { t: .7, v: .16 }, { t: 1.25, v: 0, ease: 'fall', sound: 'clunk', db: 1, pitch: .8 }],
    'truck.z': [{ t: 0, v: -2.1 }, { t: 1.5, v: -2.1 }, { t: 5.6, v: .85, ease: 'io', pull: .1, wind: .22, sound: 'rumble', at: 'start', pitch: .7, db: 1 }],
    'pile.puff': [{ t: 5.58, v: 0 }, { t: 7.4, v: 1, ease: 'out', quiet: 'the stop thud' }],
  },
  follows: {
    pile: { of: 'truck.z', swing: .9, damp: .32, gain: .22 },     // the snow keeps going when the truck stops
    nod: { of: 'truck.z', swing: 1.7, damp: .26, gain: .05 },     // body rocks on its springs
    whip: { of: 'truck.z', swing: 2.4, damp: .14, gain: .55 },    // whip antenna trails and swings
  },
  light: {
    color: [{ t: 0, v: '#c4d4ff' }, { t: 5.5, v: '#c4d4ff' }, { t: 6.9, v: '#ffc690', ease: 'soft' }],
    key: [{ t: 0, v: 1.35 }, { t: 5.5, v: 1.35 }, { t: 6.8, v: 1.5, ease: 'soft' }],
    backdrop: [{ t: 0, v: .7 }, { t: 5.5, v: .7 }, { t: 7, v: .95, ease: 'soft' }],
    windows: [{ t: 0, v: .12 }, { t: 5.9, v: .12 }, { t: 6.0, v: 1, ease: 'out' }],
  },
  focus: [{ t: 0, on: 'truck' }],
  camera: [
    { t: 0, look: [-.15, .55, -1.8], from: [.6, .32, 1], wide: 2.6 },
    { t: 1.6, look: [-.15, .55, -1.75], from: [.58, .33, 1], wide: 2.55 },
    { t: 4.2, look: [-.15, .6, -.6], from: [.45, .44, 1], wide: 3.1 },
    { t: 6.3, look: [-.25, .68, -.35], from: [.32, .5, 1], wide: 3.45 },
    { t: 9, look: [-.25, .72, -.45], from: [.3, .52, 1], wide: 3.65, ease: 'soft' },
  ],
  sound: {
    bed: 'warm', hush: [[4.9, 5.6]],
    cues: [
      { t: 3.85, s: 'slide', db: -4, len: 2.2, pitch: .7, for: 'blade scraping the pavement at the peak of truck.z' },
      { t: 5.6, s: 'thud', db: 4, pitch: .75, for: 'the truck stops and the pile slams' },
      { t: 5.62, s: 'paper', db: -8, pitch: .6, for: 'powder bursts off the pile' },
      { t: 6.0, s: 'click', db: -6, for: 'house windows switch on' },
      { t: 6.35, s: 'shimmer', db: -9, for: 'sunrise warms the scene' },
    ],
  },
  words: [{ t: 6.2, text: 'Buried driveway?\n*716 Lawn Care clears it.*', y: .1, size: 76 }],

  setup(D) {
    const T = D.THREE;
    D.floor('#a7b2c6', { rough: .9 });
    const yardSnow = D.mat('#9aa6b9', { rough: .9 });
    const snow = D.mat('#cdd6e3', { rough: .85, sheen: .4, sheenColor: new T.Color('#ffffff') });
    const asphalt = D.mat('#15171b', { rough: .55, clearcoat: .25, clearcoatRoughness: .6 });
    const paint = D.mat('#3c8a50', { rough: .3, clearcoat: 1, clearcoatRoughness: .08 });
    const darkPaint = D.mat('#1f2a24', { rough: .55 });
    const chrome = D.mat('#c9ced4', { rough: .18, metal: 1 });
    const rubber = D.mat('#121316', { rough: .9 });
    const glass = D.mat('#141c26', { rough: .06, metal: .3, clearcoat: 1 });
    const steel = D.mat('#2b2e33', { rough: .45, metal: .6 });
    const edgeSteel = D.mat('#aeb4ba', { rough: .25, metal: 1 });

    // ground: driveway, street, yard blanket either side
    D.add(D.box(1.5, .02, 6.6, .005), asphalt, [0, .01, -.95]);
    D.add(D.box(14, .02, 2.6, .005), D.mat('#2a2e35', { rough: .75 }), [0, .005, 3.65]);
    for (const s of [-1, 1]) {
      D.add(D.box(5, .16, 6.6, .07), yardSnow, [s * (.75 + 2.5), .08, -.95]);
      for (let i = 0; i < 16; i++) { const r0 = D.rnd(i + 70 + s * 13), b = D.add(new T.SphereGeometry(.16, 20, 14), yardSnow, [s * (.86 + .06 * D.rnd(i + s * 30)), .1, -3.9 + i * .4 + .15 * D.rnd(i + 90 + s)]); b.scale.set(.9 + .4 * r0, .45 + .35 * r0, 1.2 + .8 * D.rnd(i + 120 + s)); }
    }
    // the snow still on the driveway (stretched as the blade eats it)
    D.slab = D.add(D.box(1.44, .15, 1, .05), snow, [0, .075, 0]);
    // tyre ruts from earlier traffic, on the slab
    D.ruts = [-.38, .38].map((x) => { const r = D.add(D.box(.16, .02, 1, .01), D.mat('#b6c0cf', { rough: .9 }), [x, .147, 0]); return r; });

    // the pile in front of the blade
    D.pileG = D.group();
    D.pileBits = []; for (let i = 0; i < 24; i++) { const k = D.rnd(i + 11), x = (D.rnd(i + 31) - .5) * 1.25, mid = 1 - Math.abs(x) / .7, b = D.add(new T.SphereGeometry(.13 + .1 * k * mid + .05, 20, 14), snow, [x, 0, 0], D.pileG); D.pileBits.push({ b, x, z: .04 + .3 * D.rnd(i + 51), k: .4 + .6 * mid * k + .2 * D.rnd(i + 71) }); }

    // ---- the truck (faces +z) ----
    D.truck = D.group(); D.mark('truck', D.truck);
    D.wheels = [];
    for (const [x, z] of [[-.4, .52], [.4, .52], [-.4, -.56], [.4, -.56]]) {
      const w = D.group([x, .19, z], D.truck); const tyre = D.add(new T.CylinderGeometry(.19, .19, .13, 32), rubber, [0, 0, 0], w); tyre.rotation.z = Math.PI / 2;
      const rim = D.add(new T.CylinderGeometry(.11, .11, .135, 24), chrome, [0, 0, 0], w); rim.rotation.z = Math.PI / 2;
      for (let k = 0; k < 5; k++) { const lug = D.add(new T.CylinderGeometry(.012, .012, .14, 8), steel, [0, .065 * Math.cos(k * 1.2566), .065 * Math.sin(k * 1.2566)], w); lug.rotation.z = Math.PI / 2; }
      D.wheels.push(w);
    }
    D.body = D.group([0, .2, 0], D.truck); const B = D.body, at = (x, y, z) => [x, y - .2, z];
    D.add(D.box(.86, .3, 1.02, .05), paint, at(0, .44, .28), B);                                    // lower cab + front
    D.add(D.box(.84, .06, .72, .02), darkPaint, at(0, .33, -.6), B);                               // bed floor
    for (const s of [-1, 1]) { D.add(D.box(.05, .26, .72, .02), paint, at(s * .405, .46, -.6), B); D.add(D.box(.07, .025, .74, .01), darkPaint, at(s * .405, .6, -.6), B); }
    D.add(D.box(.86, .26, .05, .02), paint, at(0, .46, -.95), B);                                  // tailgate
    D.add(D.box(.3, .03, .052, .01), chrome, at(0, .52, -.952), B);
    for (const s of [-1, 1]) D.add(D.box(.09, .1, .02, .02), D.glow('#ff3b2f', 2), at(s * .36, .5, -.98), B);   // tail lights
    // cab shell with a raked windscreen
    const cab = D.add(D.plate([[-.31, .58], [.40, .58], [.31, .96], [-.28, .96]], .8, .035), paint, at(0, 0, 0), B); cab.rotation.y = -Math.PI / 2;
    const side = D.add(D.plate([[-.25, .66], [.34, .66], [.27, .91], [-.23, .91]], .815, .012), glass, at(0, 0, 0), B); side.rotation.y = -Math.PI / 2;
    const ws = D.add(D.box(.7, .26, .015, .01), glass, at(0, .785, .356), B); ws.rotation.x = -.26;
    D.add(D.box(.6, .18, .015, .01), glass, at(0, .8, -.318), B);
    for (const s of [-1, 1]) { D.add(D.box(.01, .29, .012, .004), darkPaint, at(s * .412, .45, -.3), B); D.add(D.box(.012, .29, .012, .004), darkPaint, at(s * .432, .45, .34), B); D.add(D.box(.03, .02, .08, .008), chrome, at(s * .44, .55, -.2), B); }  // door seams + handles
    D.add(D.box(.82, .08, .43, .035), paint, at(0, .628, .565), B);                                  // hood
    D.add(D.box(.04, .015, .38, .006), darkPaint, at(0, .672, .56), B);                             // hood crease
    D.add(D.box(.64, .19, .03, .02), D.mat('#16191d', { rough: .6 }), at(0, .47, .79), B);           // grille
    for (let k = 0; k < 4; k++) D.add(D.box(.6, .014, .04, .005), chrome, at(0, .405 + k * .043, .8), B);
    D.add(D.box(.9, .08, .09, .03), chrome, at(0, .3, .81), B);                                     // bumper
    D.heads = [-1, 1].map((s) => { D.add(D.box(.15, .09, .03, .02), chrome, at(s * .32, .53, .79), B); const g = D.glow('#fff1d6', 5); D.add(D.box(.12, .065, .02, .015), g, at(s * .32, .53, .806), B); return g; });
    for (const s of [-1, 1]) { D.add(D.box(.12, .02, .5, .01), rubber, at(s * .44, .39, .52), B); D.add(D.box(.12, .02, .5, .01), rubber, at(s * .44, .39, -.56), B); D.add(D.box(.07, .025, .5, .01), rubber, at(s * .45, .27, -.02), B); }  // flares + steps
    for (const s of [-1, 1]) { D.add(D.box(.07, .015, .015, .005), steel, at(s * .44, .76, .27), B); D.add(D.box(.02, .11, .08, .01), steel, at(s * .48, .78, .27), B); }  // mirrors
    // roof light bar: two amber lenses that pulse in turn
    D.add(D.box(.52, .05, .13, .02), steel, at(0, .985, -.02), B);
    D.amber = [-1, 1].map((s) => { const g = D.glow('#ffad3a', 3); D.add(D.box(.22, .045, .11, .02), g, at(s * .12, 1.02, -.02), B); return g; });
    D.beacon = new T.PointLight('#ffa640', 0, 0, 1.3); D.beacon.position.set(0, .9, -.02); B.add(D.beacon);
    // door decal
    const cv = document.createElement('canvas'); cv.width = 512; cv.height = 160; const q = cv.getContext('2d');
    q.fillStyle = '#f2efe6'; q.font = '900 92px "Helvetica Neue",Arial,sans-serif'; q.textBaseline = 'middle'; q.fillText('716', 8, 66);
    q.fillStyle = '#ffb347'; q.font = '700 34px "Helvetica Neue",Arial,sans-serif'; q.fillText('LAWN CARE', 196, 50); q.fillStyle = '#f2efe6'; q.font = '600 26px "Helvetica Neue",Arial,sans-serif'; q.fillText('SNOW REMOVAL', 196, 92);
    const tex = new T.CanvasTexture(cv); tex.colorSpace = T.SRGBColorSpace; tex.anisotropy = 8;
    const decal = D.add(new T.PlaneGeometry(.56, .175), new T.MeshStandardMaterial({ map: tex, transparent: true, roughness: .4 }), at(.4335, .46, .03), B); decal.rotation.y = Math.PI / 2; decal.castShadow = false;
    // whip antenna on the front fender
    D.whipG = D.group(at(.38, .67, .72), B); D.add(new T.CylinderGeometry(.004, .008, .55, 6), steel, [0, .275, 0], D.whipG); D.add(new T.SphereGeometry(.012, 10, 8), D.glow('#ff6a3a', 2), [0, .55, 0], D.whipG);
    // plow: push frame, hydraulic ram, curved moldboard
    for (const s of [-1, 1]) D.add(D.tube([[s * .26, .28, .82], [s * .27, .25, .92], [s * .28, .24, 1.0]], .025), steel, [0, 0, 0], D.truck);
    D.add(D.tube([[0, .36, .84], [0, .34, .93], [0, .31, 1.0]], .03), chrome, [0, 0, 0], D.truck);
    D.blade = D.group([0, 0, 1.02], D.truck);
    const prof = [[0, 0], [-.05, .1], [-.075, .2], [-.06, .31], [-.02, .39], [.04, .44], [.07, .44], [.01, .38], [-.03, .30], [-.045, .2], [-.02, .1], [.035, 0]];
    const mb = D.add(D.plate(prof.map(([z, y]) => [-z, y]), 1.3, .008), D.mat('#2c3138', { rough: .38, metal: .5, clearcoat: .5 }), [0, .02, .02], D.blade); mb.rotation.y = -Math.PI / 2;
    D.add(D.box(1.3, .04, .03, .008), edgeSteel, [0, .03, .045], D.blade);
    for (let k = 0; k < 5; k++) D.add(D.box(.03, .3, .03, .008), steel, [-.52 + k * .26, .2, -.05], D.blade);
    for (const s of [-1, 1]) { D.add(new T.CylinderGeometry(.008, .008, .5, 8), D.mat('#e8e4da', { rough: .5 }), [s * .63, .65, -.02], D.blade); D.add(new T.CylinderGeometry(.013, .013, .07, 8), D.glow('#ff7a2a', 2.2), [s * .63, .92, -.02], D.blade); }  // blade markers
    D.contact(D.truck, 1.15, 0, .75);

    // headlight beams across the snow
    D.beams = [-1, 1].map(() => D.beam([0, .5, 0], [0, 0, 3], .05, .9, '#ffe9c8', .1));

    // the house, the garage and the trees behind, out of focus
    const H = D.group([0, 0, -5.2]);
    D.add(D.box(4.4, 2, 1.6, .03), D.mat('#4d5a6e', { rough: .8 }), [0, 1, 0], H);
    const roof = D.add(D.plate([[-2.5, 0], [2.5, 0], [0, 1.15]], 1.9, .02), D.mat('#2a2f38', { rough: .8 }), [0, 2, 0], H);
    const roofSnow = D.add(D.plate([[-2.55, .02], [2.55, .02], [0, 1.22]], 1.95, .03), snow, [0, 2.04, 0], H); roof.scale.z = roofSnow.scale.z = 1;
    D.add(D.box(1.56, 1.16, .05, .02), D.mat('#8d877b', { rough: .6 }), [0, .58, .81], H);
    for (let k = 1; k < 4; k++) D.add(D.box(1.5, .015, .06, .005), D.mat('#a9a395', { rough: .6 }), [0, k * .29, .82], H);
    D.win = D.glow('#ffbe6e', .3); for (const x of [-1.5, 1.5]) { D.add(D.box(.62, .55, .04, .01), D.mat('#e7e1d4'), [x, 1.05, .8], H); D.add(D.box(.54, .47, .05, .01), D.win, [x, 1.05, .805], H); }
    D.add(D.box(.6, .3, .04, .01), D.win, [0, 1.55, .8], H);
    D.porch = new T.PointLight('#ffb766', 0, 0, 1.4); D.porch.position.set(0, 1.4, 1.6); H.add(D.porch);
    D.add(D.box(.3, .7, .3, .02), D.mat('#5b3e35', { rough: .9 }), [1.3, 2.8, -.2], H);
    for (const [x, z, s] of [[-2.9, -4.1, 1.2], [3.0, -3.6, 1.05], [-3.6, -2.4, .85], [3.5, -1.9, .8]]) {
      const tg = D.group([x, 0, z]); D.add(new T.CylinderGeometry(.06, .08, .4, 10), D.mat('#3d2d24'), [0, .2, 0], tg);
      for (let k = 0; k < 3; k++) { D.add(new T.ConeGeometry(.75 * s * (1 - k * .25), 1.0 * s, 18), D.mat('#1e3a2e', { rough: .9 }), [0, .7 * s + k * .55 * s, 0], tg); D.add(new T.ConeGeometry(.6 * s * (1 - k * .25), .45 * s, 18), snow, [0, .98 * s + k * .55 * s, 0], tg); }
    }
    // a snow-capped mailbox at the street, near the lens
    const mbx = D.group([-1.3, 0, 2.7]); D.add(D.box(.07, .9, .07, .01), D.mat('#5a4636', { rough: .8 }), [0, .45, 0], mbx); D.add(D.box(.2, .18, .38, .06), D.mat('#20242a', { rough: .4, metal: .5 }), [0, .97, 0], mbx); D.add(D.box(.22, .06, .4, .03), snow, [0, 1.08, 0], mbx); D.add(D.box(.015, .1, .03, .004), D.mat('#c8392f'), [.11, 1.0, -.1], mbx);

    // falling snow and the powder burst
    D.flakes = new T.InstancedMesh(new T.SphereGeometry(.012, 6, 5), new T.MeshBasicMaterial({ color: new T.Color('#e8eefc').multiplyScalar(1.1) }), 520); D.scene.add(D.flakes);
    D.puff = new T.InstancedMesh(new T.SphereGeometry(.05, 10, 8), D.mat('#eef2f8', { rough: 1, transparent: true, opacity: .75 }), 90); D.scene.add(D.puff);
    D.chunks = new T.InstancedMesh(new T.SphereGeometry(.035, 8, 6), snow, 60); D.chunks.castShadow = true; D.scene.add(D.chunks);
    D.o = new T.Object3D();
  },

  draw(t, m, D) {
    const tz = m['truck.z'], zb0 = -2.1 + 1.06, zb = tz + 1.06, front = 2.35, o = D.o;
    // truck pose: travel, wheel spin, body nod, antenna whip, blade drop
    D.truck.position.set(0, 0, tz);
    D.wheels.forEach((w) => { w.rotation.x = (tz + 2.1) / .19; });
    D.body.rotation.x = m.nod * 2.2 + .004 * Math.sin(t * 9);   // engine idle shiver
    D.whipG.rotation.x = m.whip * 1.4 + .02 * Math.sin(t * 3.1);
    D.blade.position.y = m['blade.y'];
    const pa = Math.max(0, Math.sin(t * 7.5)) ** 3, pb = Math.max(0, Math.sin(t * 7.5 + Math.PI)) ** 3;
    D.amber[0].power(1.2 + 4.5 * pa); D.amber[1].power(1.2 + 4.5 * pb); D.beacon.intensity = 1.2 + 3 * (pa + pb);
    D.beams.forEach((b, i) => { const x = (i ? 1 : -1) * .32; b.aim([x, .53, tz + .82], [x * 1.5, .05, tz + 2.6]); b.power(.04); });
    const w = m['light.windows']; D.win.power(.3 + 2.2 * w); D.porch.intensity = 3.5 * w;

    // the snow still on the drive starts where the blade has been furthest
    const s0 = Math.max(zb, zb0), len = front - s0;
    D.slab.visible = len > .02; D.slab.scale.z = Math.max(.02, len); D.slab.position.z = s0 + len / 2;
    D.ruts.forEach((r) => { r.visible = D.slab.visible; r.scale.z = Math.max(.02, len - .1); r.position.z = s0 + len / 2; });
    // pile grows with the distance pushed, rides the blade, then slumps forward on the stop
    const p = D.clamp((s0 - zb0) / (front - .46 - zb0)), sz = .32 + .5 * Math.sqrt(p);
    D.pileG.position.set(0, .0, Math.max(zb, s0) + .03 + m.pile * .9);
    D.pileBits.forEach(({ b, x, z, k }) => { b.position.set(x * (.95 + .05 * p), .08 + .12 * sz * k, z * sz * .9 + .04); b.scale.set(1.5 + .4 * k, sz * (.55 + .45 * k), sz * (1.1 + .3 * k)); });

    // falling snow, each flake on its own loop
    for (let i = 0; i < 520; i++) {
      const y = 4.6 - ((D.rnd(i + 3) * 4.6 + t * (.35 + .25 * D.rnd(i + 9))) % 4.6), x = (D.rnd(i) - .5) * 9 + .25 * D.wander(t * .6, i), z = (D.rnd(i + 5) - .5) * 9 - .5;
      o.position.set(x, y, z); o.scale.setScalar(.5 + .8 * D.rnd(i + 17)); o.updateMatrix(); D.flakes.setMatrixAt(i, o.matrix);
    }
    D.flakes.instanceMatrix.needsUpdate = true;
    // chunks that spill off the right end of the blade while it moves
    for (let i = 0; i < 60; i++) {
      const t0 = 2.15 + i * .055, s = t - t0, life = .5;
      if (s < 0 || s > life || t0 > 5.3) { o.scale.setScalar(0); }
      else { const sd = i % 2 ? 1 : -1, vx = .7 + .6 * D.rnd(i + 40), vy = .9 + .7 * D.rnd(i + 41); o.position.set(sd * (.66 + vx * s), Math.max(.1, .25 + vy * s - 4.9 * s * s), zb + .1 - .25 * s + .1 * D.rnd(i + 42)); o.scale.setScalar(.6 + .9 * D.rnd(i + 43)); }
      o.updateMatrix(); D.chunks.setMatrixAt(i, o.matrix);
    }
    D.chunks.instanceMatrix.needsUpdate = true;
    // powder burst when the pile stops
    const pf = m['pile.puff'], ps = t - 5.58;
    for (let i = 0; i < 90; i++) {
      if (ps < 0 || pf >= 1) { o.scale.setScalar(0); }
      else { const a = (D.rnd(i + 60) - .5) * 2.6, v = .5 + 1.1 * D.rnd(i + 61), dr = 1 - Math.exp(-ps * 2.4); o.position.set(Math.sin(a) * v * dr * .8, .25 + .45 * D.rnd(i + 62) * dr + .25 * dr - .12 * ps * ps, zb + .35 + Math.cos(a) * .5 * v * dr); o.scale.setScalar((.6 + 1.6 * dr) * (1 - pf) * (.6 + .8 * D.rnd(i + 63))); }
      o.updateMatrix(); D.puff.setMatrixAt(i, o.matrix);
    }
    D.puff.instanceMatrix.needsUpdate = true;
  },
});
