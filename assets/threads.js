// Threads of light that re-weave as you scroll. Raw WebGL2, no libraries.
{
  const canvas = document.getElementById('threads');
  const gl = canvas.getContext('webgl2', { alpha: true, antialias: true, premultipliedAlpha: true });
  const still = matchMedia('(prefers-reduced-motion: reduce)');
  const N = 260, SEG = 72, TAU = Math.PI * 2;

  let s = 7;
  const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  const spread = a => (rnd() - .5) * 2 * a;

  // Each shape gives every thread a cubic curve (12 numbers) and a light timing (start, span, delay).
  const Q = [-1.45, .1, 0], S = [-.62, .0, 0], A = [1.4, .02, 0];
  const tall = innerWidth <= 860 ? 1 : .62;
  const R = [[.38, .82, -.25], [.52, .4, .3], [.56, -.04, -.35], [.5, -.47, .3], [.34, -.86, -.2]].map(([x, y, z]) => [x, y * tall, z]);
  const near = (p, a) => [p[0] + spread(a), p[1] + spread(a), p[2] + spread(a)];
  const link = (a, b, w) => {
    const d = (b[0] - a[0]) * .5;
    return [...near(a, .012), a[0] + d + spread(w * .3), a[1] + spread(w), a[2] + spread(w), b[0] - d + spread(w * .3), b[1] + spread(w), b[2] + spread(w), ...near(b, .012)];
  };
  const shapes = [
    i => i < 40 ? [link(Q, S, .13), [0, .3, rnd() * .05]]
      : i < 150 ? [link(S, R[i % 5], .15), [.28, .34, rnd() * .06]]
      : [link(R[i % 5], A, .15), [.6, .34, rnd() * .06]],
    i => {                                             // backend: stacked, ordered layers
      const y = (i % 4 - 1.5) * .46, k = Math.floor(i / 8) / (N / 8 - 1) * 2 - 1, e = 1.15;
      const c = i % 8 < 4 ? [-e, y, k, -e / 3, y, k, e / 3, y, k, e, y, k] : [k * e, y, -1, k * e, y, -.33, k * e, y, .33, k * e, y, 1];
      return [c, [0, 1, rnd()]];
    },
    i => {                                             // data: scattered sources, one stream, tidy columns
      const row = (i % 9 - 4) * .22, dep = (Math.floor(i / 9) % 5 - 2) * .09;
      return [[-1.6 + spread(.12), spread(1.05), spread(.8), -.35, spread(.16), spread(.1), -.25, row * .1, 0, 1.55, row, dep], [0, 1, rnd()]];
    },
    i => {                                             // AI: fan out from one centre and return
      const z = 1 - 2 * (i + .5) / N, a = i * 2.39996, r = Math.sqrt(1 - z * z), l = 1.45 + spread(.25);
      const d = [r * Math.cos(a), z, r * Math.sin(a)], b = a + .75, e = [r * Math.cos(b), z, r * Math.sin(b)];
      return [[0, 0, 0, ...d.map(v => v * l), ...e.map(v => v * l), 0, 0, 0], [0, 1, rnd()]];
    },
    i => {                                             // contact: calm water
      const y = (i / N - .5) * 1.1, z = (i / N - .5) * 2, w = .34 * Math.sin(i * .045);
      return [[-3, y, z, -1, y + .3 + w, z, 1, y - .3 - w, z, 3, y, z], [0, 1, rnd()]];
    }
  ];

  const VS = `#version 300 es
  precision highp float;
  layout(location=0) in float t; layout(location=1) in float seed;
  layout(location=2) in vec3 a0; layout(location=3) in vec3 a1; layout(location=4) in vec3 a2; layout(location=5) in vec3 a3; layout(location=6) in vec3 ai;
  layout(location=7) in vec3 b0; layout(location=8) in vec3 b1; layout(location=9) in vec3 b2; layout(location=10) in vec3 b3; layout(location=11) in vec3 bi;
  uniform float m,time,bead,dpr,scale; uniform vec2 rot,off,res; out float light; out float fade;
  vec3 bez(vec3 a,vec3 b,vec3 c,vec3 d,float t){float u=1.-t;return u*u*u*a+3.*u*u*t*b+3.*u*t*t*c+t*t*t*d;}
  float head(vec3 i){return (fract(time/7.+i.z)-i.x)/i.y;}
  float glow(vec3 i,float t){float d=head(i)-t;return d<0.?exp(d*60.):exp(-d*7.);}
  void main(){
    float k=smoothstep(0.,1.,clamp(m*1.5-seed*.5,0.,1.)), u=t;
    if(bead>.5) u=mix(clamp(head(ai),0.,1.),clamp(head(bi),0.,1.),k);
    vec3 p=mix(bez(a0,a1,a2,a3,u),bez(b0,b1,b2,b3,u),k);
    float mid=sin(3.14159*u);
    p+=mid*.022*vec3(sin(time*.5+seed*40.),cos(time*.43+seed*57.+u*3.),sin(time*.37+seed*31.));
    p+=sin(3.14159*k)*.22*mid*vec3(sin(seed*50.),cos(seed*70.),sin(seed*90.));
    float cy=cos(rot.x),sy=sin(rot.x),cx=cos(rot.y),sx=sin(rot.y);
    p=vec3(cy*p.x+sy*p.z,p.y,-sy*p.x+cy*p.z); p=vec3(p.x,cx*p.y-sx*p.z,sx*p.y+cx*p.z);
    float w=1./(3.6-p.z);
    vec2 q=p.xy*scale*3.6*w+off; q.x*=res.y/res.x;
    gl_Position=vec4(q,0.,1.);
    fade=smoothstep(.17,.42,w);
    float edge=bead>.5?smoothstep(0.,.04,u)*smoothstep(1.,.96,u):1.;
    light=(bead>.5?1.:mix(glow(ai,t),glow(bi,t),k))*edge;
    gl_PointSize=(1.4+seed*1.8)*dpr*3.6*w;
  }`;
  const FS = `#version 300 es
  precision highp float; in float light; in float fade; uniform float bead,alpha; uniform vec3 tint; out vec4 o;
  void main(){
    float a; vec3 c;
    if(bead>.5){float d=length(gl_PointCoord-.5);a=smoothstep(.5,.1,d)*light*fade*.8;c=vec3(1.,.97,.93);}
    else{a=(.17+light*.75)*fade;c=mix(tint,vec3(1.,.97,.93),light*.55);}
    a*=alpha; o=vec4(c*a,a*.6);
  }`;

  const start = () => {
    const prog = gl.createProgram();
    for (const [type, src] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, FS]]) {
      const sh = gl.createShader(type); gl.shaderSource(sh, src); gl.compileShader(sh);
      if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(sh));
      gl.attachShader(prog, sh);
    }
    gl.linkProgram(prog); gl.useProgram(prog);
    const U = Object.fromEntries(['m', 'time', 'bead', 'dpr', 'scale', 'rot', 'off', 'res', 'alpha', 'tint'].map(n => [n, gl.getUniformLocation(prog, n)]));
    const buffer = data => { const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(data), gl.STATIC_DRAW); return b; };
    buffer(Array.from({ length: SEG }, (_, i) => i / (SEG - 1)));
    gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 1, gl.FLOAT, false, 0, 0);
    buffer(Array.from({ length: N }, rnd));
    gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 1, gl.FLOAT, false, 0, 0); gl.vertexAttribDivisor(1, 1);
    const bufs = shapes.map(f => buffer(Array.from({ length: N }, (_, i) => f(i).flat()).flat()));
    const bind = (shape, loc) => {
      gl.bindBuffer(gl.ARRAY_BUFFER, bufs[shape]);
      for (let i = 0; i < 5; i++) { gl.enableVertexAttribArray(loc + i); gl.vertexAttribPointer(loc + i, 3, gl.FLOAT, false, 60, i * 12); gl.vertexAttribDivisor(loc + i, 1); }
    };
    gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);

    // Where the threads sit for each section: shape, x, y, scale, opacity, turn, tilt, colour
    const BLUE = [.55, .69, 1], SAND = [.95, .76, .56], CORAL = [1, .52, .39], PEARL = [.93, .86, .8];
    const looks = {
      top: [0, 0, .27, .9, 1, -.12, .1, CORAL], intro: [0, .885, 0, .43, innerWidth > 860 ? .85 : .25, .1, .1, CORAL], backend: [1, .86, 0, .6, 1, .62, .42, BLUE], data: [2, -.88, 0, .62, 1, .2, .12, SAND],
      ai: [3, .84, 0, .7, 1, .5, .3, CORAL], strengths: [3, .84, .2, .8, 0, .7, .3, CORAL], work: [3, .66, .3, .9, 0, .9, .3, CORAL], writing: [4, 0, -.68, 1, 0, 0, .35, PEARL], resources: [4, 0, -.68, 1, 0, 0, .35, CORAL], contact: [4, 0, -.68, 1, .8, 0, .35, CORAL]
    };
    const stops = Object.entries(looks).map(([id, v]) => ({ el: document.getElementById(id), v }));
    const labels = [...document.querySelectorAll('.tag')], at = [Q, S, R[0], A];
    const narrow = matchMedia('(max-width: 860px)');
    let W, H, dpr, mx = 0, my = 0, px = 0, py = 0, raf = 0;

    const size = () => {
      W = innerWidth; H = canvas.clientHeight; dpr = Math.min(devicePixelRatio || 1, 2);
      canvas.width = W * dpr; canvas.height = H * dpr; gl.viewport(0, 0, canvas.width, canvas.height); draw();
    };
    const lerp = (a, b, k) => a + (b - a) * k;
    const draw = (now = performance.now()) => {
      const mid = innerHeight / 2, c = stops.map(o => { const r = o.el.getBoundingClientRect(); return r.top + Math.min(r.height, innerHeight * 1.4) / 2; });
      let i = 0; while (i < stops.length - 2 && c[i + 1] < mid) i++;
      let k = Math.min(1, Math.max(0, (mid - c[i]) / (c[i + 1] - c[i])));
      k = Math.min(1, Math.max(0, (k - .2) / .6)); k = k * k * (3 - 2 * k);
      const a = stops[i].v, b = stops[i + 1].v, v = [1, 2, 3, 4, 5, 6].map(n => lerp(a[n], b[n], k));
      let [x, y, sc, al, yaw, tilt] = v;
      if (narrow.matches) { const h = i ? 0 : 1 - k; x *= .04; y = lerp(y, .4, h); sc = lerp(sc * .62 * Math.min(1, W / H * 1.75), W / H * .59, h); al *= lerp(.34, 1, h); }
      else { const f = Math.min(1.12, W / H / 1.5); x *= f; sc *= f; }
      if (i > 0 && i < 4) al *= 1 - .6 * Math.sin(Math.PI * k);   // dim while crossing behind text
      px += (mx - px) * .05; py += (my - py) * .05;
      const T = still.matches ? 3.2 : now / 1000;
      yaw += px * .22 + Math.sin(T * .16) * .09; tilt += py * .12;
      gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
      if (al > .01) {
        bind(a[0], 2); bind(b[0], 7);
        gl.uniform1f(U.m, a[0] === b[0] ? 0 : k); gl.uniform1f(U.time, T); gl.uniform1f(U.dpr, dpr); gl.uniform1f(U.scale, sc); gl.uniform1f(U.alpha, al);
        gl.uniform2f(U.rot, yaw, tilt); gl.uniform2f(U.off, x, y); gl.uniform2f(U.res, W, H);
        gl.uniform3fv(U.tint, a[7].map((q, n) => lerp(q, b[7][n], k)));
        gl.uniform1f(U.bead, 0); gl.drawArraysInstanced(gl.LINE_STRIP, 0, SEG, N);
        gl.uniform1f(U.bead, 1); gl.drawArraysInstanced(gl.POINTS, 0, 1, N);
      }
      const show = Math.max(0, 1 - scrollY / (H * .12));
      labels.forEach((el, n) => {
        el.style.opacity = show; if (!show) return;
        const [X, Y, Z] = at[n], cy = Math.cos(yaw), sy = Math.sin(yaw), cx = Math.cos(tilt), sx = Math.sin(tilt);
        const x1 = cy * X + sy * Z, z1 = -sy * X + cy * Z, y2 = cx * Y - sx * z1, z2 = sx * Y + cx * z1, w = 3.6 / (3.6 - z2);
        el.style.transform = `translate(${W / 2 + (x1 * sc * w + x) * H / 2}px,${H / 2 - (y2 * sc * w + y) * H / 2}px)`;
      });
    };
    const loop = now => { draw(now); raf = requestAnimationFrame(loop); };
    const go = () => { cancelAnimationFrame(raf); if (still.matches || document.hidden) draw(); else raf = requestAnimationFrame(loop); };
    addEventListener('resize', size); document.addEventListener('visibilitychange', go); still.addEventListener('change', go);
    addEventListener('scroll', () => still.matches && draw(), { passive: true });
    addEventListener('pointermove', e => { if (e.pointerType === 'mouse') { mx = e.clientX / W * 2 - 1; my = e.clientY / H * 2 - 1; } }, { passive: true });
    size(); go();
  };
  if (gl) try { start(); } catch (e) { console.warn('Threads are off:', e); document.documentElement.classList.add('flat'); }
  else document.documentElement.classList.add('flat');
}
