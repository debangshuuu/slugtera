import sys

html_code = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Slugtera</title>
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body {
      background: #0a0a1a;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      height: 100vh;
      font-family: 'Segoe UI', sans-serif;
      overflow: hidden;
    }
    #game-wrapper {
      position: relative;
      border: 2px solid #39ff14;
      box-shadow: 0 0 30px #39ff1466, 0 0 60px #39ff1422;
      border-radius: 8px;
      overflow: hidden;
    }
    canvas {
      display: block;
      background: #0d1b2a;
    }
    /* ── HUD overlay ── */
    #hud {
      position: absolute;
      top: 0; left: 0; right: 0;
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 10px 18px;
      background: linear-gradient(180deg,rgba(0,0,0,.7) 0%,transparent 100%);
      pointer-events: none;
      font-size: 16px;
      font-weight: 700;
      letter-spacing: 1px;
    }
    .hud-item { display: flex; align-items: center; gap: 6px; color: #fff; text-shadow: 1px 1px 2px #000; }
    #hp-hearts span  { font-size: 20px; }
    #score-val       { color: #ffd700; font-size: 18px; text-shadow: 0 0 5px #ffd700; }
    #power-badge     {
      background: #39ff14; color: #000; padding: 2px 10px;
      border-radius: 20px; font-size: 13px;
      display: none;
      animation: pulse 0.6s infinite alternate;
      box-shadow: 0 0 10px #39ff14;
    }
    @keyframes pulse { from { opacity:1; box-shadow: 0 0 15px #39ff14; } to { opacity:.4; box-shadow: 0 0 5px #39ff14;} }

    /* ── Overlay panels ── */
    .panel {
      position: absolute; inset: 0;
      display: none;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      background: rgba(5,5,20,.88);
      color: #fff;
      text-align: center;
      gap: 20px;
      backdrop-filter: blur(4px);
    }
    .panel h1 {
      font-size: 3rem;
      text-transform: uppercase;
      letter-spacing: 4px;
      text-shadow: 0 0 15px currentColor;
    }
    .panel p { font-size: 1.1rem; color: #aaa; }
    .panel button {
      margin-top: 8px;
      padding: 12px 36px;
      font-size: 1rem;
      font-weight: 700;
      border: none;
      border-radius: 40px;
      cursor: pointer;
      letter-spacing: 2px;
      text-transform: uppercase;
      transition: all .2s;
      box-shadow: 0 0 10px currentColor;
    }
    .panel button:hover { transform: scale(1.06); filter: brightness(1.2); }
    #start-screen h1 { color: #39ff14; }
    #start-screen button { background: #39ff14; color: #000; }
    #gameover-screen h1 { color: #ff4444; }
    #gameover-screen button { background: #ff4444; color: #fff; }
    #win-screen h1 { color: #ffd700; }
    #win-screen button { background: #ffd700; color: #000; }

    /* controls hint */
    #controls {
      margin-top: 10px;
      color: #555;
      font-size: 13px;
      letter-spacing: .5px;
    }
    
    #crt-overlay {
      position: absolute;
      top: 0; left: 0; width: 100%; height: 100%;
      pointer-events: none;
      background: linear-gradient(rgba(18, 16, 16, 0) 50%, rgba(0, 0, 0, 0.25) 50%), linear-gradient(90deg, rgba(255, 0, 0, 0.06), rgba(0, 255, 0, 0.02), rgba(0, 0, 255, 0.06));
      background-size: 100% 2px, 3px 100%;
      z-index: 10;
      opacity: 0.4;
    }
  </style>
</head>
<body>

<div id="game-wrapper">
  <canvas id="c" width="900" height="500"></canvas>
  <div id="crt-overlay"></div>

  <!-- HUD -->
  <div id="hud">
    <div class="hud-item" id="hp-hearts">❤️❤️❤️</div>
    <div class="hud-item">SCORE: <span id="score-val">0</span></div>
    <div id="power-badge">⚡ POWERED UP</div>
  </div>

  <!-- Start -->
  <div class="panel" id="start-screen" style="display:flex">
    <h1>Slugtera</h1>
    <p>Shoot the Grublins · Survive the Boss · Collect Canisters</p>
    <div style="background:#111;border-radius:12px;padding:14px 28px;font-size:14px;color:#aaa;line-height:2;text-align:left; border: 1px solid #333;">
      <b style="color:#fff">Controls</b><br>
      🡄 🡆 &nbsp;&nbsp;Move &nbsp;&nbsp;|&nbsp;&nbsp; Space: Jump<br>
      🖱 Left Click: Shoot (aim with mouse)
    </div>
    <button onclick="startGame()">▶ Start Game</button>
  </div>

  <!-- Game Over -->
  <div class="panel" id="gameover-screen">
    <h1>Game Over</h1>
    <p id="go-score">Score: 0</p>
    <button onclick="startGame()">↺ Retry</button>
  </div>

  <!-- Win -->
  <div class="panel" id="win-screen">
    <h1>Boss Defeated!</h1>
    <p id="win-score">Score: 0</p>
    <p style="color:#39ff14">Area cleared — proceed to the Arena!</p>
    <button onclick="startGame()">↺ Play Again</button>
  </div>
</div>

<div id="controls">Mouse to Aim, Click to Shoot. A/D to Move, W/Space to Jump</div>

<script>
// ─────────────────────────────────────────────
//  SLUGTERA  –  browser port of the Unity game
//  REALISM UPDATE
// ─────────────────────────────────────────────
const canvas = document.getElementById('c');
const ctx    = canvas.getContext('2d');

const W = canvas.width;
const H = canvas.height;
// Increase world size for camera
const WORLD_W = 2000;
const GROUND_Y = H - 60;
const GRAVITY   = 0.55;
const FRICTION = 0.85;

// DOM refs
const hudHearts  = document.getElementById('hp-hearts');
const hudScore   = document.getElementById('score-val');
const powerBadge = document.getElementById('power-badge');
const goScoreEl  = document.getElementById('go-score');
const winScoreEl = document.getElementById('win-score');

let gameState = 'idle';  // idle | playing | over | win
let score = 0;
let animId;

// ── Audio System (Synth) ─────────────────────
const audioCtx = new (window.AudioContext || window.webkitAudioContext)();
const sfx = {
  playTone(freq, type, duration, vol=0.1, slideFreq=null) {
    if (audioCtx.state === 'suspended') audioCtx.resume();
    const osc = audioCtx.createOscillator();
    const gain = audioCtx.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(freq, audioCtx.currentTime);
    if(slideFreq) {
      osc.frequency.exponentialRampToValueAtTime(slideFreq, audioCtx.currentTime + duration);
    }
    gain.gain.setValueAtTime(vol, audioCtx.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.01, audioCtx.currentTime + duration);
    osc.connect(gain);
    gain.connect(audioCtx.destination);
    osc.start();
    osc.stop(audioCtx.currentTime + duration);
  },
  shoot() { this.playTone(600, 'square', 0.15, 0.05, 100); },
  shootPower() { this.playTone(800, 'sawtooth', 0.2, 0.06, 50); },
  jump() { this.playTone(300, 'sine', 0.2, 0.08, 600); },
  hit() { this.playTone(150, 'square', 0.2, 0.08, 50); }, // enemy hit
  hurt() { this.playTone(100, 'sawtooth', 0.3, 0.15, 40); }, // player hurt
  powerup() { this.playTone(400, 'sine', 0.5, 0.1, 1200); },
  explosion() { this.playTone(100, 'square', 0.5, 0.15, 20); }
};

// ── Input ──────────────────────────────────────
const keys  = {};
const mouse = { x: W/2, y: H/2, worldX: W/2, worldY: H/2, down: false };

window.addEventListener('keydown', e => keys[e.code] = true);
window.addEventListener('keyup',   e => keys[e.code] = false);
canvas.addEventListener('mousemove', e => {
  const r = canvas.getBoundingClientRect();
  mouse.x = e.clientX - r.left;
  mouse.y = e.clientY - r.top;
});
canvas.addEventListener('mousedown', () => mouse.down = true);
canvas.addEventListener('mouseup',   () => mouse.down = false);

// ── Camera & Polish ────────────────────────────
const camera = {
  x: 0, y: 0,
  shakeX: 0, shakeY: 0, shakeIntensity: 0,
  update() {
    // track player
    const targetX = player.x - W/2 + player.w/2;
    // clamp to world
    const clampedTargetX = Math.max(0, Math.min(WORLD_W - W, targetX));
    this.x += (clampedTargetX - this.x) * 0.1;

    // screen shake
    if (this.shakeIntensity > 0) {
      this.shakeX = (Math.random() - 0.5) * this.shakeIntensity;
      this.shakeY = (Math.random() - 0.5) * this.shakeIntensity;
      this.shakeIntensity *= 0.85;
      if (this.shakeIntensity < 0.5) this.shakeIntensity = 0;
    } else {
      this.shakeX = 0; this.shakeY = 0;
    }
  },
  shake(amt) { this.shakeIntensity = Math.max(this.shakeIntensity, amt); }
};

let hitStopFrames = 0;
function hitStop(frames) { hitStopFrames = frames; }

// ── Helpers ────────────────────────────────────
function rectsOverlap(a, b) {
  return a.x < b.x+b.w && a.x+a.w > b.x &&
         a.y < b.y+b.h && a.y+a.h > b.y;
}
function updateHUD() {
  let h = '';
  for (let i = 0; i < player.health; i++) h += '❤️';
  hudHearts.textContent = h || '💀';
  hudScore.textContent  = score;
  powerBadge.style.display = player.powered ? 'block' : 'none';
}

// ══════════════════════════════════════════════
//  PLAYER
// ══════════════════════════════════════════════
const player = {
  x: W/2, y: GROUND_Y - 50, w: 36, h: 50,
  vx: 0, vy: 0,
  accel: 1.2, maxSpeed: 6, jumpForce: 13,
  health: 3,
  powered: false, powerTimer: 0,
  grounded: false,
  fireRate: 0.25, nextFire: 0,
  facingRight: true,
  walkCycle: 0,
  trail: [],

  reset() {
    this.x=W/2; this.y=GROUND_Y-50; this.vx=0; this.vy=0;
    this.health=3; this.powered=false; this.powerTimer=0;
    this.grounded=false; this.nextFire=0; this.facingRight=true;
    this.trail=[]; this.walkCycle=0;
  },

  update(dt) {
    // horizontal movement
    if (keys['ArrowLeft']  || keys['KeyA']) { this.vx -= this.accel; this.facingRight=false; }
    if (keys['ArrowRight'] || keys['KeyD']) { this.vx += this.accel; this.facingRight=true;  }

    // friction
    this.vx *= FRICTION;
    if (Math.abs(this.vx) > this.maxSpeed) this.vx = Math.sign(this.vx) * this.maxSpeed;
    if (Math.abs(this.vx) < 0.1) this.vx = 0;

    // walk cycle for animation
    if (this.grounded && Math.abs(this.vx) > 0.5) {
      this.walkCycle += Math.abs(this.vx) * 0.1;
    } else {
      this.walkCycle = 0;
    }

    // jump
    if ((keys['Space'] || keys['ArrowUp'] || keys['KeyW']) && this.grounded) {
      this.vy = -this.jumpForce;
      this.grounded = false;
      sfx.jump();
      // add dust particles
      spawnParticles(this.x+this.w/2, this.y+this.h, '#aaa', 5, 0, -2);
    }

    // gravity
    this.vy += GRAVITY;

    this.x += this.vx;
    this.y += this.vy;

    // ground
    if (this.y + this.h >= GROUND_Y) {
      // landing impact ?
      if(!this.grounded && this.vy > 10) camera.shake(2);
      this.y = GROUND_Y - this.h;
      this.vy = 0;
      this.grounded = true;
    }

    // world walls
    this.x = Math.max(0, Math.min(WORLD_W - this.w, this.x));

    // power-up timer
    if (this.powered) {
      this.powerTimer -= dt;
      if (this.powerTimer <= 0) {
        this.powered = false;
        updateHUD();
      }
    }

    // aim logic based on world mouse coords
    mouse.worldX = mouse.x + camera.x;
    mouse.worldY = mouse.y + camera.y;

    if (mouse.worldX < this.x + this.w/2) this.facingRight = false;
    else this.facingRight = true;

    // shoot
    this.nextFire -= dt;
    if (mouse.down && this.nextFire <= 0) {
      this.nextFire = this.fireRate;
      const cx = this.x + this.w/2;
      const cy = this.y + this.h/3;
      const dx = mouse.worldX - cx;
      const dy = mouse.worldY - cy;
      const len = Math.sqrt(dx*dx+dy*dy)||1;
      slugs.push(new Slug(cx, cy, dx/len, dy/len, this.powered));
      
      // recoil
      this.vx -= (dx/len) * 3;
      camera.shake(this.powered ? 4 : 2);
      
      // muzzle flash particles
      const mx = cx + (dx/len)*20;
      const my = cy + (dy/len)*20;
      spawnParticles(mx, my, this.powered ? '#ff0' : '#0ff', 5, dx/len*5, dy/len*5);

      if(this.powered) sfx.shootPower();
      else sfx.shoot();
    }

    // trail
    if (this.powered && (Math.abs(this.vx)>1||Math.abs(this.vy)>1)) {
      this.trail.push({x: this.x+this.w/2, y: this.y+this.h/2, life:8});
    }
    this.trail = this.trail.filter(t => { t.life--; return t.life>0; });
  },

  takeDamage(dmg) {
    this.health -= dmg;
    sfx.hurt();
    camera.shake(10);
    spawnParticles(this.x+this.w/2, this.y+this.h/2, '#f00', 20);
    hitStop(5);
    updateHUD();
    if (this.health <= 0) triggerGameOver();
    else {
      // invincible knockback
      this.vy = -6;
      this.vx = this.facingRight ? -8 : 8;
    }
  },

  powerUp() {
    this.powered = true;
    this.powerTimer = 8;
    sfx.powerup();
    camera.shake(5);
    updateHUD();
  },

  draw() {
    // trail
    for (const t of this.trail) {
      ctx.beginPath();
      ctx.arc(t.x, t.y, t.life*.8, 0, Math.PI*2);
      ctx.fillStyle = `rgba(57,255,20,${t.life/8*.5})`;
      ctx.fill();
    }

    const cx = this.x;
    const cy = this.y;

    ctx.save();
    // Use center of player as pivot for flip
    ctx.translate(cx + this.w/2, cy);
    if (!this.facingRight) {
      ctx.scale(-1,1);
    }
    // Now draw at -w/2 relative to pivot
    const px = -this.w/2;
    const pcy = 0; // Relative cy is 0 due to translate

    // Body wobble if moving
    const yBop = this.grounded ? Math.abs(Math.sin(this.walkCycle))*3 : 0;

    // body
    const bodyGrad = ctx.createLinearGradient(px, pcy+yBop, px+this.w, pcy+this.h+yBop);
    bodyGrad.addColorStop(0, this.powered ? '#aaff44' : '#44aaff');
    bodyGrad.addColorStop(1, this.powered ? '#228800' : '#0055cc');
    ctx.fillStyle = bodyGrad;
    ctx.beginPath();
    ctx.roundRect(px, pcy+14+yBop, this.w, this.h-14-yBop, 6);
    ctx.fill();

    // helmet
    ctx.fillStyle = this.powered ? '#ddff00' : '#99ccff';
    ctx.beginPath();
    ctx.ellipse(px+this.w/2, pcy+14+yBop, this.w/2, 16, 0, Math.PI, 0);
    ctx.fill();

    // visor
    ctx.fillStyle = 'rgba(0,200,255,0.6)';
    ctx.beginPath();
    ctx.ellipse(px+this.w/2+2, pcy+14+yBop, this.w/2-6, 10, 0, Math.PI, 0);
    ctx.fill();

    // legs (procedural animation)
    const legSwing = Math.sin(this.walkCycle) * 8;
    ctx.fillStyle = this.powered ? '#446600' : '#003399';
    // Back leg
    ctx.fillRect(px+4 - legSwing, pcy+this.h-5, 10, 10 + (legSwing > 0 ? -legSwing : 0));
    // Front leg
    ctx.fillRect(px+this.w-14 + legSwing, pcy+this.h-5, 10, 10 + (legSwing < 0 ? legSwing : 0));

    // gun aiming towards mouse
    let gunAngle = 0;
    if (this.facingRight) {
      gunAngle = Math.atan2(mouse.worldY - (this.y + this.h/3), mouse.worldX - (this.x + this.w/2));
    } else {
      gunAngle = Math.atan2(mouse.worldY - (this.y + this.h/3), -(mouse.worldX - (this.x + this.w/2))); // Flipped coord system
    }
    
    ctx.save();
    ctx.translate(px+this.w/2, pcy+20+yBop);
    ctx.rotate(gunAngle);
    
    ctx.fillStyle = '#888';
    ctx.fillRect(0, -4, 22, 8); // Gun barrel
    ctx.fillStyle = this.powered ? '#39ff14' : '#00ffff';
    ctx.fillRect(16, -2, 6, 4); // glow tip
    
    ctx.restore();

    ctx.restore();
  }
};

// ══════════════════════════════════════════════
//  SLUG PROJECTILE
// ══════════════════════════════════════════════
class Slug {
  constructor(x, y, dx, dy, powered) {
    this.x = x; this.y = y;
    this.dx = dx; this.dy = dy;
    this.powered = powered;
    this.speed = powered ? 25 : 15;
    this.w = powered ? 18 : 12;
    this.h = powered ? 8  : 6;
    this.life = 2; // seconds
    this.angle = Math.atan2(dy, dx);
    this.dead = false;
    this.trail = [];
  }
  update(dt) {
    this.x += this.dx * this.speed;
    this.y += this.dy * this.speed;
    this.life -= dt;
    if (this.life <= 0 || this.x<0||this.x>WORLD_W||this.y<0||this.y>H) this.dead=true;
    
    this.trail.push({x: this.x, y: this.y, life:5});
    this.trail = this.trail.filter(t => { t.life--; return t.life>0; });
  }
  getBounds() { return {x:this.x-this.w/2, y:this.y-this.h/2, w:this.w, h:this.h}; }
  draw() {
    ctx.save();
    
    // draw trail
    ctx.globalCompositeOperation = 'lighter';
    ctx.beginPath();
    if(this.trail.length > 0) {
      ctx.moveTo(this.trail[0].x, this.trail[0].y);
      for(let i=1; i<this.trail.length; i++) ctx.lineTo(this.trail[i].x, this.trail[i].y);
    }
    ctx.strokeStyle = this.powered ? 'rgba(255,255,0,0.5)' : 'rgba(0,255,255,0.5)';
    ctx.lineWidth = this.h;
    ctx.stroke();
    
    ctx.translate(this.x, this.y);
    ctx.rotate(this.angle);
    const g = ctx.createLinearGradient(-this.w/2,0,this.w/2,0);
    if (this.powered) {
      g.addColorStop(0,'#ffff00');
      g.addColorStop(1,'#ff8800');
    } else {
      g.addColorStop(0,'#00ffff');
      g.addColorStop(1,'#0088ff');
    }
    ctx.fillStyle = g;
    ctx.shadowColor = this.powered ? '#ffff00' : '#00ffff';
    ctx.shadowBlur  = 10;
    ctx.beginPath();
    ctx.ellipse(0,0,this.w/2,this.h/2,0,0,Math.PI*2);
    ctx.fill();
    ctx.globalCompositeOperation = 'source-over';
    ctx.restore();
  }
}

// ══════════════════════════════════════════════
//  ENEMY GRUBLIN
// ══════════════════════════════════════════════
class Grublin {
  constructor(x) {
    this.x = x; this.y = GROUND_Y - 42;
    this.w = 34; this.h = 42;
    this.speed = 1.4 + Math.random()*0.6;
    this.health = 2;
    this.scoreValue = 10;
    this.dead = false;
    this.hitFlash = 0;
    this.walkCycle = Math.random()*Math.PI*2;
  }
  update() {
    // walk toward player
    const dist = (player.x + player.w/2) - (this.x + this.w/2);
    const dir = Math.sign(dist);
    this.x += dir * this.speed;
    this.walkCycle += this.speed * 0.15;
    
    if (this.hitFlash > 0) this.hitFlash--;

    // damage player on touch
    if (rectsOverlap(this, player)) {
      player.takeDamage(1);
      this.dead = true; // despawn after hitting
    }
  }
  takeDamage(dmg) {
    this.health -= dmg;
    this.hitFlash = 6;
    sfx.hit();
    spawnDamageText(this.x+this.w/2, this.y, dmg);
    
    if (this.health <= 0) {
      addScore(this.scoreValue);
      this.dead = true;
      spawnParticles(this.x+this.w/2, this.y+this.h/2, '#7c4', 15);
      spawnParticles(this.x+this.w/2, this.y+this.h/2, '#ff6600', 5); // small explosion piece
      hitStop(2);
      camera.shake(3);
    } else {
      spawnParticles(this.x+this.w/2, this.y+this.h/2, '#7c4', 3); // blood
    }
  }
  draw() {
    const cx = this.x;
    const cy = this.y;
    
    const yBop = Math.abs(Math.sin(this.walkCycle)) * 4;
    
    if (this.hitFlash > 0 && this.hitFlash % 2 === 0) {
      ctx.fillStyle = '#fff';
      ctx.fillRect(cx, cy, this.w, this.h);
      return;
    }
    
    // legs
    const legSwing = Math.sin(this.walkCycle) * 6;
    ctx.fillStyle = '#361';
    ctx.fillRect(cx+6 - legSwing, cy+this.h-8, 6, 8);
    ctx.fillRect(cx+this.w-12 + legSwing, cy+this.h-8, 6, 8);
    
    // body
    ctx.fillStyle = '#5a2';
    ctx.beginPath();
    ctx.roundRect(cx, cy+12-yBop, this.w, this.h-12, 5);
    ctx.fill();
    // head
    ctx.fillStyle = '#7c4';
    ctx.beginPath();
    ctx.arc(cx+this.w/2, cy+12-yBop, 14, 0, Math.PI*2);
    ctx.fill();
    // eyes
    const lookOff = player.x > this.x ? 2 : -2;
    ctx.fillStyle = '#ff0';
    ctx.beginPath(); ctx.arc(cx+this.w/2-5 + lookOff, cy+10-yBop, 3, 0, Math.PI*2); ctx.fill();
    ctx.beginPath(); ctx.arc(cx+this.w/2+5 + lookOff, cy+10-yBop, 3, 0, Math.PI*2); ctx.fill();
    ctx.fillStyle = '#f00'; // red evil pupils
    ctx.beginPath(); ctx.arc(cx+this.w/2-5 + lookOff, cy+10-yBop, 1.5, 0, Math.PI*2); ctx.fill();
    ctx.beginPath(); ctx.arc(cx+this.w/2+5 + lookOff, cy+10-yBop, 1.5, 0, Math.PI*2); ctx.fill();
    
    // HP bar (only if damaged)
    if(this.health < 2) {
      ctx.fillStyle = '#300';
      ctx.fillRect(cx, cy-8-yBop, this.w, 4);
      ctx.fillStyle = '#0f0';
      ctx.fillRect(cx, cy-8-yBop, this.w*(this.health/2), 4);
    }
  }
}

// ══════════════════════════════════════════════
//  BOSS
// ══════════════════════════════════════════════
class Boss {
  constructor() {
    this.w = 90; this.h = 100;
    // Spawn somewhat near player
    this.x = player.x + W/2 + 200;
    if(this.x > WORLD_W - this.w) this.x = WORLD_W - this.w - 50;
    this.y = GROUND_Y - this.h;
    this.maxHealth = 40;
    this.health = 40;
    this.speed = 1.2;
    this.chargeSpeed = 10;
    this.chargeInterval = 4;
    this.chargeTimer = 2;
    this.charging = false;
    this.chargeStopTimer = 0;
    this.vx = 0;
    this.dead = false;
    this.hitFlash = 0;
    this.phase2 = false; // berserker mode at half HP
    this.walkCycle = 0;
  }
  update(dt) {
    if (this.health <= this.maxHealth/2 && !this.phase2) {
      this.phase2 = true;
      sfx.explosion();
      camera.shake(20);
      hitStop(10);
      spawnParticles(this.x+this.w/2, this.y+this.h/2, '#f0f', 50, 0, -2);
    }

    this.chargeTimer -= dt;
    if (this.chargeStopTimer > 0) { this.chargeStopTimer -= dt; }

    if (!this.charging) {
      // walk slowly toward player
      const spd = this.phase2 ? this.speed*1.8 : this.speed;
      const dir = player.x < this.x ? -1 : 1;
      this.x += dir * spd;
      this.walkCycle += spd * 0.1;

      // trigger charge
      if (this.chargeTimer <= 0) {
        this.charging = true;
        sfx.hurt(); // use hurt sound as a roar
        const dx = (player.x+player.w/2) - (this.x+this.w/2);
        const len = Math.abs(dx)||1;
        this.vx = (dx/len) * this.chargeSpeed * (this.phase2 ? 1.4 : 1);
        this.chargeStopTimer = 0.6;
        this.chargeTimer = this.phase2 ? 2.5 : this.chargeInterval;
        
        // telegraph particle burst
        spawnParticles(this.x+this.w/2, this.y+this.h, '#aaa', 15);
      }
    } else {
      this.x += this.vx;
      if (Math.random() < 0.3) spawnParticles(this.x+this.w/2, this.y+this.h, '#888', 2);
      
      if (this.chargeStopTimer <= 0) {
        this.charging = false;
        this.vx = 0;
        camera.shake(8); // thud on stop
      }
    }

    // clamp
    this.x = Math.max(0, Math.min(WORLD_W-this.w, this.x));
    this.y = GROUND_Y - this.h;

    // damage player
    if (rectsOverlap(this, player)) {
      player.takeDamage(2); // boss hits harder
      // knockback player
      player.vx = player.x < this.x ? -12 : 12;
      player.vy = -5;
    }

    if (this.hitFlash > 0) this.hitFlash--;
  }
  takeDamage(dmg) {
    this.health -= dmg;
    this.hitFlash = 6;
    sfx.hit();
    spawnDamageText(this.x+this.w/2, this.y-10, dmg);
    
    // blood
    spawnParticles(this.x+Math.random()*this.w, this.y+Math.random()*this.h, this.phase2 ? '#f0f' : '#f40', 8);

    if (this.health <= 0) {
      addScore(500);
      this.dead = true;
      sfx.explosion();
      camera.shake(30);
      hitStop(20);
      spawnParticles(this.x+this.w/2, this.y+this.h/2, '#ff4400', 80, 0, -5);
      spawnParticles(this.x+this.w/2, this.y+this.h/2, '#f00', 40, 0, -10);
      triggerWin();
    }
  }
  draw() {
    const cx = this.x;
    const cy = this.y;
    
    if (this.hitFlash > 0 && this.hitFlash%2===0) {
      ctx.fillStyle = '#fff';
      ctx.fillRect(cx, cy, this.w, this.h);
      return;
    }

    const col1 = this.phase2 ? '#cc00ff' : '#883300';
    const col2 = this.phase2 ? '#ff66ff' : '#bb5522';
    
    const yBop = this.charging ? Math.random()*4 : Math.abs(Math.sin(this.walkCycle))*5;

    // legs
    const legSwing = this.charging ? 0 : Math.sin(this.walkCycle) * 10;
    ctx.fillStyle = '#331100';
    ctx.fillRect(cx+15 - legSwing, cy+this.h-16, 20, 16);
    ctx.fillRect(cx+this.w-35 + legSwing, cy+this.h-16, 20, 16);

    // body
    const bg = ctx.createLinearGradient(cx,cy,cx+this.w,cy+this.h);
    bg.addColorStop(0, col2); bg.addColorStop(1, col1);
    ctx.fillStyle = bg;
    ctx.beginPath();
    ctx.roundRect(cx, cy+22+yBop, this.w, this.h-22-yBop, 8);
    ctx.fill();

    // head
    ctx.fillStyle = col2;
    ctx.beginPath();
    ctx.arc(cx+this.w/2, cy+22+yBop, 30, 0, Math.PI*2);
    ctx.fill();

    // horns
    ctx.fillStyle = '#220000';
    ctx.beginPath();
    ctx.moveTo(cx+10,cy+10+yBop); ctx.lineTo(cx+4,cy-20+yBop); ctx.lineTo(cx+24,cy+10+yBop); ctx.closePath(); ctx.fill();
    ctx.beginPath();
    ctx.moveTo(cx+this.w-10,cy+10+yBop); ctx.lineTo(cx+this.w-4,cy-20+yBop); ctx.lineTo(cx+this.w-24,cy+10+yBop); ctx.closePath(); ctx.fill();

    // eyes
    const lookOff = player.x > this.x ? 4 : -4;
    ctx.fillStyle = this.phase2 ? '#fff':'#ff8800';
    ctx.shadowColor = this.phase2 ? '#ff00ff':'#ff8800';
    ctx.shadowBlur = this.phase2 ? 20 : 10;
    ctx.beginPath(); ctx.arc(cx+this.w/2-12 + lookOff, cy+20+yBop, 6, 0, Math.PI*2); ctx.fill();
    ctx.beginPath(); ctx.arc(cx+this.w/2+12 + lookOff, cy+20+yBop, 6, 0, Math.PI*2); ctx.fill();
    ctx.shadowBlur = 0;

    // HP bar layout above boss
    ctx.fillStyle = '#200';
    ctx.fillRect(cx - 10, cy-25, this.w + 20, 10);
    const frac = Math.max(0,this.health/this.maxHealth);
    const hcol = this.phase2 ? '#ff00ff' : '#ff3300';
    ctx.fillStyle = hcol;
    ctx.fillRect(cx - 10, cy-25, (this.w + 20)*frac, 10);
    
    // Boss Name
    ctx.fillStyle='#fff'; ctx.font='bold 12px sans-serif'; ctx.textAlign='center';
    ctx.shadowColor = '#000'; ctx.shadowBlur = 4;
    ctx.fillText(this.phase2 ? 'VOID GOLIATH' : 'GOLIATH', cx+this.w/2, cy-30);
    ctx.shadowBlur = 0;
  }
}

// ══════════════════════════════════════════════
//  SLUG CANISTER
// ══════════════════════════════════════════════
class Canister {
  constructor(x) {
    this.x = x; this.y = GROUND_Y - 28;
    this.w = 22; this.h = 28;
    this.dead = false;
    this.bob = 0;
  }
  update() {
    this.bob += 0.08;
    if (rectsOverlap(this, player)) {
      player.powerUp();
      this.dead = true;
      spawnParticles(this.x+this.w/2, this.y+this.h/2, '#39ff14', 25);
    }
  }
  draw() {
    const cy = this.y + Math.sin(this.bob)*4;
    // glow
    ctx.shadowColor = '#39ff14';
    ctx.shadowBlur  = 14;
    // body
    const cg = ctx.createLinearGradient(this.x,cy,this.x+this.w,cy+this.h);
    cg.addColorStop(0,'#88ff44'); cg.addColorStop(1,'#22aa00');
    ctx.fillStyle = cg;
    ctx.beginPath();
    ctx.roundRect(this.x, cy+6, this.w, this.h-6, 5);
    ctx.fill();
    // top cap
    ctx.fillStyle='#aaff66';
    ctx.fillRect(this.x+4,cy,this.w-8,8);
    // label
    ctx.fillStyle='#fff';
    ctx.font='bold 8px sans-serif'; ctx.textAlign='center';
    ctx.fillText('⚡',this.x+this.w/2, cy+this.h-4);
    ctx.shadowBlur=0;
  }
}

// ══════════════════════════════════════════════
//  PARTICLES & TEXT
// ══════════════════════════════════════════════
let particles = [];
let damageTexts = [];

function spawnParticles(x, y, color, count, baseVx=0, baseVy=0) {
  for (let i=0;i<count;i++) {
    const a = Math.random()*Math.PI*2;
    const s = Math.random()*5+1;
    particles.push({
      x, y, 
      vx: Math.cos(a)*s + baseVx,
      vy: Math.sin(a)*s - 2 + baseVy,
      life: 1 + Math.random()*0.5,
      color,
      size: Math.random()*4 + 2
    });
  }
}

function spawnDamageText(x, y, dmg) {
  damageTexts.push({
    x, y, life: 1, text: `-${dmg}`,
    vy: -2, vx: (Math.random()-0.5)
  });
}

// ══════════════════════════════════════════════
//  GAME STATE
// ══════════════════════════════════════════════
let slugs=[], grublins=[], canisters=[], boss=null;
let bossSpawned=false;
let grublinTimer=0, grublinInterval=2.5;
let canisterTimer=0;
let wave=0;

function addScore(s) {
  score += s;
  updateHUD();
}

// Multi-layer parallax background
const bgLayers = [
  { // layer 0: distant nebula / stars
    speed: 0.1, 
    items: Array.from({length:150}, ()=>({
      x:Math.random()*WORLD_W*2, y:Math.random()*H, r:Math.random()*1.5+0.5, 
      c:`rgba(255,255,255,${Math.random()})`, pulse: Math.random()
    }))
  },
  { // layer 1: distant mountains
    speed: 0.3, 
    mountains: Array.from({length:20}, (_,i)=>({
      x: i * 300 - 200, w: 250 + Math.random()*200, h: 200 + Math.random()*150, c: '#081422'
    }))
  },
  { // layer 2: mid-ground alien tech/buildings
    speed: 0.6,
    buildings: Array.from({length:30}, (_,i)=>({
     x: i * 200 - 100, w: 40 + Math.random()*60, h: 50 + Math.random()*150, c: '#0f2030'
    }))
  }
];

// ─── Scrolling BG platforms (now static in world coords) ────────────────────
const platforms = [
  {x:150, y:GROUND_Y-100, w:120, h:12},
  {x:380, y:GROUND_Y-180, w:100, h:12},
  {x:680, y:GROUND_Y-120,  w:130, h:12},
  {x:920, y:GROUND_Y-160, w:80,  h:12},
  {x:1200, y:GROUND_Y-100, w:150, h:12},
  {x:1500, y:GROUND_Y-140, w:200, h:12},
];

function spawnGrublin() {
  // spawn left or right, off screen relative to camera
  const leftEdge = camera.x - 100;
  const rightEdge = camera.x + W + 100;
  const x = Math.random() > 0.5 ? leftEdge : rightEdge;
  // clamp
  const validX = Math.max(0, Math.min(WORLD_W-34, x));
  grublins.push(new Grublin(validX));
}

function maybeSpawnCanister() {
  if (Math.random() < 0.4) {
    const leftLimit = Math.max(0, camera.x);
    const rightLimit = Math.min(camera.x + W, WORLD_W - 50);
    const x = leftLimit + Math.random()*(rightLimit - leftLimit);
    canisters.push(new Canister(x));
  }
}

function triggerGameOver() {
  gameState='over';
  goScoreEl.textContent='Score: '+score;
  document.getElementById('gameover-screen').style.display='flex';
}

function triggerWin() {
  gameState='win';
  winScoreEl.textContent='Score: '+score;
  document.getElementById('win-screen').style.display='flex';
}

let lastTime=0;
function gameLoop(ts) {
  const dt = Math.min((ts - lastTime)/1000, 0.05);
  lastTime=ts;

  if (gameState!=='playing') { animId=requestAnimationFrame(gameLoop); return; }

  // Hit stop logic
  if(hitStopFrames > 0) {
    hitStopFrames--;
    render(); // just render, no update
  } else {
    update(dt);
    render();
  }

  animId=requestAnimationFrame(gameLoop);
}

function update(dt) {
  camera.update();
  player.update(dt);

  // Background animation
  for (const s of bgLayers[0].items) {
    s.pulse += dt*2;
  }

  // Grublin spawn
  if (!bossSpawned) {
    grublinTimer -= dt;
    if (grublinTimer <= 0) {
      wave++;
      const count = Math.min(1+Math.floor(wave/2), 6);
      for (let i=0;i<count;i++) spawnGrublin();
      grublinTimer = Math.max(1.0, grublinInterval - wave*0.1);
    }
    // Canister spawn every 12s
    canisterTimer -= dt;
    if (canisterTimer <= 0) {
      maybeSpawnCanister();
      canisterTimer = 12;
    }
    // Spawn boss at wave 10
    if (wave >= 10 && !bossSpawned) {
      boss = new Boss();
      bossSpawned = true;
    }
  }

  // Update entities
  grublins.forEach(g=>g.update());
  grublins = grublins.filter(g=>!g.dead);

  canisters.forEach(c=>c.update());
  canisters = canisters.filter(c=>!c.dead);

  if (boss && !boss.dead) boss.update(dt);

  slugs.forEach(s=>s.update(dt));

  // Slug collision with grublins
  for (const slug of slugs) {
    if (slug.dead) continue;
    for (const g of grublins) {
      if (rectsOverlap(slug.getBounds(), g)) {
        g.takeDamage(slug.powered ? 2 : 1);
        slug.dead=true;
        break;
      }
    }
    // Slug vs boss
    if (boss && !boss.dead && rectsOverlap(slug.getBounds(), boss)) {
      boss.takeDamage(slug.powered ? 2 : 1);
      slug.dead=true;
    }
  }
  slugs = slugs.filter(s=>!s.dead);

  // Platform collision (player)
  player.grounded = false;
  if (player.y + player.h >= GROUND_Y) {
    player.y = GROUND_Y - player.h;
    player.vy = 0;
    player.grounded = true;
  }
  // checking falling down 
  if (player.vy >= 0) {
    for (const p of platforms) {
      if (player.x + player.w - 10 > p.x && player.x + 10 < p.x+p.w &&
          player.y + player.h >= p.y && player.y + player.h <= p.y + p.h + player.vy + 2) {
        player.y = p.y - player.h;
        player.vy = 0;
        player.grounded = true;
      }
    }
  }

  // Particles
  for (const p of particles) {
    p.vy += GRAVITY * 0.5; // less gravity for floaty feel
    p.vx *= 0.95; // friction
    p.x+=p.vx; p.y+=p.vy; p.life-=dt*2;
  }
  particles=particles.filter(p=>p.life>0);
  
  // Damage Texts
  for(const dt of damageTexts) {
    dt.y += dt.vy;
    dt.x += dt.vx;
    dt.life -= 0.03;
  }
  damageTexts = damageTexts.filter(dt=>dt.life>0);
}

function render() {
  // ── Background ──
  const bgGrad = ctx.createLinearGradient(0,0,0,GROUND_Y);
  bgGrad.addColorStop(0,'#050212');
  bgGrad.addColorStop(1,'#0d1b2a');
  ctx.fillStyle=bgGrad;
  ctx.fillRect(0,0,W,H);

  ctx.save();
  // Apply Camera & Screen Shake
  ctx.translate(-camera.x + camera.shakeX, -camera.y + camera.shakeY);

  // Draw Layers
  // Layer 0: Stars
  for (const s of bgLayers[0].items) {
    const px = s.x - camera.x * bgLayers[0].speed;
    const py = s.y;
    // only draw visible
    if(px > camera.x - 50 && px < camera.x + W + 50) {
      ctx.fillStyle = s.c;
      ctx.globalAlpha = 0.5 + 0.5*Math.sin(s.pulse);
      ctx.beginPath(); ctx.arc(px,py,s.r,0,Math.PI*2); ctx.fill();
    }
  }
  ctx.globalAlpha = 1;

  // Layer 1: Mountains
  ctx.fillStyle = '#081422';
  for (const m of bgLayers[1].mountains) {
    const px = m.x + camera.x * (1 - bgLayers[1].speed); // parallax eq
    ctx.beginPath();
    ctx.moveTo(px, GROUND_Y);
    ctx.lineTo(px + m.w/2, GROUND_Y - m.h);
    ctx.lineTo(px + m.w, GROUND_Y);
    ctx.fill();
  }
  
  // Layer 2: Buildings/Mid-ground
  for (const b of bgLayers[2].buildings) {
    const px = b.x + camera.x * (1 - bgLayers[2].speed);
    ctx.fillStyle = b.c;
    ctx.fillRect(px, GROUND_Y - b.h, b.w, b.h);
    // little lights
    ctx.fillStyle = '#fff4';
    if(b.w > 40) ctx.fillRect(px+10, GROUND_Y - b.h + 20, 4, 4);
    if(b.w > 60) ctx.fillRect(px+30, GROUND_Y - b.h + 40, 4, 4);
  }

  // Dynamic Lighting global blend mode for action
  ctx.globalCompositeOperation = 'source-over'; // default

  // Platforms
  for (const p of platforms) {
    const pg = ctx.createLinearGradient(p.x,p.y,p.x,p.y+p.h);
    pg.addColorStop(0,'#334466'); pg.addColorStop(1,'#1a2233');
    ctx.fillStyle=pg;
    ctx.beginPath(); ctx.roundRect(p.x,p.y,p.w,p.h,3); ctx.fill();
    ctx.fillStyle='rgba(100,160,255,0.15)';
    ctx.fillRect(p.x,p.y,p.w,3);
  }

  // Ground
  const gg = ctx.createLinearGradient(0,GROUND_Y,0,H+100);
  gg.addColorStop(0,'#1a3a1a'); gg.addColorStop(1,'#040a04');
  ctx.fillStyle=gg;
  ctx.fillRect(0,GROUND_Y,WORLD_W,H-GROUND_Y+100);

  // glowing edge
  ctx.fillStyle='#39ff14';
  ctx.shadowColor = '#39ff14';
  ctx.shadowBlur = 10;
  ctx.fillRect(0,GROUND_Y,WORLD_W,2);
  ctx.shadowBlur = 0;

  // Grid lines on ground
  ctx.strokeStyle='rgba(57,255,20,0.1)';
  ctx.lineWidth=1;
  ctx.beginPath();
  for (let gx=0;gx<WORLD_W;gx+=40) {
    ctx.moveTo(gx,GROUND_Y); ctx.lineTo(gx - 20,H+100); // angled grid
  }
  ctx.stroke();

  // Entities
  canisters.forEach(c=>c.draw());
  grublins.forEach(g=>g.draw());
  if (boss && !boss.dead) boss.draw();
  slugs.forEach(s=>s.draw());
  player.draw();

  // Particles
  ctx.globalCompositeOperation = 'lighter';
  for (const p of particles) {
    ctx.globalAlpha = p.life > 1 ? 1 : p.life;
    ctx.fillStyle = p.color;
    ctx.shadowColor = p.color;
    ctx.shadowBlur = 5;
    ctx.beginPath(); ctx.arc(p.x,p.y,p.size,0,Math.PI*2); ctx.fill();
  }
  ctx.globalAlpha=1;
  ctx.shadowBlur = 0;
  ctx.globalCompositeOperation = 'source-over';
  
  // Damage Texts
  for (const dt of damageTexts) {
    ctx.globalAlpha = dt.life;
    ctx.fillStyle='#fff'; 
    ctx.font='bold 16px sans-serif'; 
    ctx.textAlign='center';
    ctx.shadowColor = '#f00'; ctx.shadowBlur = 4;
    ctx.fillText(dt.text, dt.x, dt.y);
  }
  ctx.globalAlpha=1;
  ctx.shadowBlur = 0;

  // Wave indicator (before boss) fixed to screen
  if (!bossSpawned) {
    ctx.fillStyle='rgba(255,255,255,0.4)';
    ctx.font='14px sans-serif'; ctx.textAlign='left';
    ctx.fillText(`Wave ${wave}  ·  Boss at wave 10`, camera.x + 20, camera.y + H - 15);
  }
  
  // World bounds indicator
  ctx.strokeStyle = '#f004';
  ctx.lineWidth = 10;
  ctx.strokeRect(0, 0, WORLD_W, H);

  ctx.restore();
}

function startGame() {
  // Init Audio Context properly on user interaction
  if (audioCtx.state === 'suspended') audioCtx.resume();
  
  // hide panels
  document.getElementById('start-screen').style.display='none';
  document.getElementById('gameover-screen').style.display='none';
  document.getElementById('win-screen').style.display='none';

  // reset state
  score=0; slugs=[]; grublins=[]; canisters=[]; particles=[]; damageTexts=[];
  boss=null; bossSpawned=false;
  grublinTimer=2; canisterTimer=12; wave=0;
  
  camera.x = 0; camera.y = 0; camera.shakeIntensity = 0;

  player.reset();
  updateHUD();
  gameState='playing';
  lastTime=performance.now();

  if (!animId) animId=requestAnimationFrame(gameLoop);
}

// Kick off the loop so start screen renders background
animId=requestAnimationFrame(gameLoop);
</script>
</body>
</html>
"""

with open('/Users/debangshusarkar/slugtera/index.html', 'w') as f:
    f.write(html_code)
print("Game successfully rewritten to index.html with all realism features integrated.")
