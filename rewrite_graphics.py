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
      background: #000;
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
      border: 2px solid #555;
      box-shadow: 0 0 40px #0a0a2a;
      border-radius: 4px;
      overflow: hidden;
    }
    canvas {
      display: block;
      background: #000;
      image-rendering: pixelated; /* crispy pixel art */
    }
    /* ── HUD overlay ── */
    #hud {
      position: absolute;
      top: 0; left: 0; right: 0;
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 15px 24px;
      background: linear-gradient(180deg,rgba(0,0,0,.9) 0%,transparent 100%);
      pointer-events: none;
      font-size: 18px;
      font-weight: 800;
      letter-spacing: 2px;
      z-index: 20;
    }
    .hud-item { display: flex; align-items: center; gap: 8px; color: #fff; text-shadow: 2px 2px 4px #000; }
    #hp-hearts span  { font-size: 24px; filter: drop-shadow(0 0 5px #f00); }
    #score-val       { color: #00ffff; font-size: 20px; text-shadow: 0 0 8px #00ffff; }
    #power-badge     {
      background: #39ff14; color: #000; padding: 4px 14px;
      border-radius: 20px; font-size: 14px;
      display: none;
      animation: pulse 0.5s infinite alternate;
      box-shadow: 0 0 15px #39ff14;
    }
    @keyframes pulse { from { opacity:1; filter:brightness(1.5); } to { opacity:.6; filter:brightness(1);} }

    /* ── Overlay panels ── */
    #loading-screen {
      position: absolute; inset: 0;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      background: #000;
      color: #fff;
      z-index: 100;
    }
    #loading-bar-container {
      width: 300px; height: 20px; border: 2px solid #555; border-radius: 10px; margin-top: 20px;
      overflow: hidden; background: #222;
    }
    #loading-bar {
      width: 0%; height: 100%; background: #0aa; transition: width 0.1s;
    }

    .panel {
      position: absolute; inset: 0;
      display: none;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      background: rgba(0,0,15,.85);
      color: #fff;
      text-align: center;
      gap: 24px;
      backdrop-filter: blur(8px);
      z-index: 50;
    }
    .panel h1 {
      font-size: 4rem;
      text-transform: uppercase;
      letter-spacing: 6px;
      text-shadow: 0 0 20px currentColor;
      margin-bottom: -10px;
    }
    .panel p { font-size: 1.2rem; color: #ccc; }
    .panel button {
      margin-top: 15px;
      padding: 16px 48px;
      font-size: 1.2rem;
      font-weight: 800;
      border: none;
      border-radius: 50px;
      cursor: pointer;
      letter-spacing: 3px;
      text-transform: uppercase;
      transition: all .2s;
      box-shadow: 0 0 15px currentColor;
    }
    .panel button:hover { transform: scale(1.08); filter: brightness(1.3); }
    #start-screen h1 { color: #00ffff; }
    #start-screen button { background: #00ffff; color: #000; }
    #gameover-screen h1 { color: #ff0055; }
    #gameover-screen button { background: #ff0055; color: #fff; }
    #win-screen h1 { color: #ffff00; }
    #win-screen button { background: #ffff00; color: #000; }

    /* controls hint */
    #controls {
      margin-top: 15px;
      color: #666;
      font-size: 14px;
      letter-spacing: 1px;
    }
    
    #crt-overlay {
      position: absolute;
      top: 0; left: 0; width: 100%; height: 100%;
      pointer-events: none;
      background: linear-gradient(rgba(18, 16, 16, 0) 50%, rgba(0, 0, 0, 0.3) 50%), linear-gradient(90deg, rgba(255, 0, 0, 0.04), rgba(0, 255, 0, 0.01), rgba(0, 0, 255, 0.04));
      background-size: 100% 3px, 3px 100%;
      z-index: 30;
      opacity: 0.5;
    }
  </style>
</head>
<body>

<div id="game-wrapper">
  <canvas id="c" width="1024" height="576"></canvas>
  <div id="crt-overlay"></div>

  <!-- Loading -->
  <div id="loading-screen">
    <h2 style="letter-spacing: 4px; color: #0aa;">INITIALIZING ASSETS</h2>
    <div id="loading-bar-container"><div id="loading-bar"></div></div>
  </div>

  <!-- HUD -->
  <div id="hud" style="display:none;">
    <div class="hud-item" id="hp-hearts">❤️❤️❤️</div>
    <div class="hud-item">SCORE: <span id="score-val">0</span></div>
    <div id="power-badge">⚡ POWERED UP</div>
  </div>

  <!-- Start -->
  <div class="panel" id="start-screen">
    <h1>Slugtera</h1>
    <p>Shoot the Grublins · Survive the Boss · Collect Canisters</p>
    <div style="background:rgba(0,0,0,0.6);border-radius:12px;padding:18px 32px;font-size:15px;color:#ddd;line-height:2.2;text-align:left; border: 1px solid #00ffff33; box-shadow: inset 0 0 20px #00ffff11;">
      <b style="color:#00ffff; font-size: 18px; display:block; margin-bottom: 8px;">Controls</b>
      🡄 🡆 &nbsp;&nbsp;Move &nbsp;&nbsp;|&nbsp;&nbsp; Space: Jump<br>
      🖱 Left Click: Shoot (aim with mouse)
    </div>
    <button onclick="startGame()">▶ Start Engine</button>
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
    <p style="color:#00ffff; font-weight: bold; font-size: 1.4rem;">Area cleared — proceed to the Arena!</p>
    <button onclick="startGame()">↺ Play Again</button>
  </div>
</div>

<div id="controls">Mouse to Aim, Click to Shoot. A/D to Move, W/Space to Jump</div>

<script>
// ─────────────────────────────────────────────
//  SLUGTERA  –  High-Res Asset Update
// ─────────────────────────────────────────────
const canvas = document.getElementById('c');
const ctx    = canvas.getContext('2d');
// Disable image smoothing for pixel art styles
ctx.imageSmoothingEnabled = false;

const W = canvas.width;  // 1024
const H = canvas.height; // 576
const WORLD_W = 2400;
const GROUND_Y = H - 80;
const GRAVITY   = 0.6;
const FRICTION = 0.82;

// DOM refs
const hud = document.getElementById('hud');
const hudHearts  = document.getElementById('hp-hearts');
const hudScore   = document.getElementById('score-val');
const powerBadge = document.getElementById('power-badge');
const goScoreEl  = document.getElementById('go-score');
const winScoreEl = document.getElementById('win-score');
const startScreen = document.getElementById('start-screen');
const loadingScreen = document.getElementById('loading-screen');
const loadingBar = document.getElementById('loading-bar');

let gameState = 'loading'; // loading | idle | playing | over | win
let score = 0;
let animId;

// ── Asset Manager ────────────────────────────────
const assets = {
  player: new Image(),
  grublin: new Image(),
  boss: new Image(),
  bg1: new Image(),
};

const assetPaths = {
  player: 'assets/player_sprite_transparent.png',
  grublin: 'assets/grublin_sprite_transparent.png',
  boss: 'assets/boss_sprite_transparent.png',
  bg1: 'assets/bg_layer_1.png'
};

let assetsLoaded = 0;
const totalAssets = Object.keys(assetPaths).length;

function loadAssets() {
  for (const [key, path] of Object.entries(assetPaths)) {
    assets[key].onload = () => {
      assetsLoaded++;
      loadingBar.style.width = (assetsLoaded / totalAssets * 100) + '%';
      if (assetsLoaded === totalAssets) {
        setTimeout(() => {
          loadingScreen.style.display = 'none';
          startScreen.style.display = 'flex';
          gameState = 'idle';
          animId = requestAnimationFrame(gameLoop); // start logic for bg
        }, 500);
      }
    };
    assets[key].onerror = () => {
      console.error("Failed to load:", path);
      // Failsafe increment so we don't hang forever
      assetsLoaded++;
    };
    assets[key].src = path;
  }
}

// ── Audio System (Synth - from previous realism update) ────
const audioCtx = new (window.AudioContext || window.webkitAudioContext)();
const sfx = {
  playTone(freq, type, duration, vol=0.1, slideFreq=null) {
    if (audioCtx.state === 'suspended') return; // fail softly if not resumed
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
  hit() { this.playTone(150, 'square', 0.2, 0.08, 50); },
  hurt() { this.playTone(100, 'sawtooth', 0.3, 0.15, 40); },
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
  mouse.x = (e.clientX - r.left) * (W / r.width);
  mouse.y = (e.clientY - r.top) * (H / r.height);
});
canvas.addEventListener('mousedown', () => mouse.down = true);
canvas.addEventListener('mouseup',   () => mouse.down = false);

// ── Camera ────────────────────────────────────
const camera = {
  x: 0, y: 0,
  shakeX: 0, shakeY: 0, shakeIntensity: 0,
  update() {
    const targetX = player.x - W/2 + player.w/2;
    const clampedTargetX = Math.max(0, Math.min(WORLD_W - W, targetX));
    this.x += (clampedTargetX - this.x) * 0.1;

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
  // Add some padding to image bounds makes gameplay fairer
  const padA = a.pad || 0;
  const padB = b.pad || 0;
  return a.x+padA < b.x+b.w-padB && a.x+a.w-padA > b.x+padB &&
         a.y+padA < b.y+b.h-padB && a.y+a.h-padA > b.y+padB;
}
function updateHUD() {
  let h = '';
  for (let i = 0; i < player.health; i++) h += '❤️';
  hudHearts.textContent = h || '💀';
  hudScore.textContent  = score;
  powerBadge.style.display = player.powered ? 'block' : 'none';
}

// ══════════════════════════════════════════════
//  PLAYER (Image Based)
// ══════════════════════════════════════════════
const player = {
  x: W/2, y: GROUND_Y - 90, w: 70, h: 90, pad: 15,
  vx: 0, vy: 0,
  accel: 1.5, maxSpeed: 7, jumpForce: 14,
  health: 3,
  powered: false, powerTimer: 0,
  grounded: false,
  fireRate: 0.2, nextFire: 0,
  facingRight: true,
  yBop: 0, walkCycle: 0,

  reset() {
    this.x=W/2; this.y=GROUND_Y-this.h; this.vx=0; this.vy=0;
    this.health=3; this.powered=false; this.powerTimer=0;
    this.grounded=false; this.nextFire=0; this.facingRight=true;
  },

  update(dt) {
    if (keys['ArrowLeft']  || keys['KeyA']) { this.vx -= this.accel; this.facingRight=false; }
    if (keys['ArrowRight'] || keys['KeyD']) { this.vx += this.accel; this.facingRight=true;  }

    this.vx *= FRICTION;
    if (Math.abs(this.vx) > this.maxSpeed) this.vx = Math.sign(this.vx) * this.maxSpeed;
    if (Math.abs(this.vx) < 0.1) this.vx = 0;

    if (this.grounded && Math.abs(this.vx) > 0.5) {
      this.walkCycle += Math.abs(this.vx) * 0.1;
      this.yBop = Math.abs(Math.sin(this.walkCycle)) * 4;
    } else {
      this.walkCycle = 0; this.yBop = 0;
    }

    if ((keys['Space'] || keys['ArrowUp'] || keys['KeyW']) && this.grounded) {
      this.vy = -this.jumpForce;
      this.grounded = false;
      sfx.jump();
      spawnParticles(this.x+this.w/2, this.y+this.h, '#888', 8, 0, -2);
    }

    this.vy += GRAVITY;
    this.x += this.vx;
    this.y += this.vy;

    if (this.y + this.h >= GROUND_Y) {
      if(!this.grounded && this.vy > 10) camera.shake(3);
      this.y = GROUND_Y - this.h;
      this.vy = 0;
      this.grounded = true;
    }

    this.x = Math.max(0, Math.min(WORLD_W - this.w, this.x));

    if (this.powered) {
      this.powerTimer -= dt;
      if (this.powerTimer <= 0) {
        this.powered = false;
        updateHUD();
      }
    }

    mouse.worldX = mouse.x + camera.x;
    mouse.worldY = mouse.y + camera.y;

    if (mouse.worldX < this.x + this.w/2) this.facingRight = false;
    else this.facingRight = true;

    this.nextFire -= dt;
    if (mouse.down && this.nextFire <= 0) {
      this.nextFire = this.fireRate;
      const cx = this.x + this.w/2;
      const cy = this.y + this.h*0.4; // roughly gun height
      const dx = mouse.worldX - cx;
      const dy = mouse.worldY - cy;
      const len = Math.sqrt(dx*dx+dy*dy)||1;
      slugs.push(new Slug(cx, cy, dx/len, dy/len, this.powered));
      
      this.vx -= (dx/len) * 4; // recoil
      camera.shake(this.powered ? 5 : 2);
      
      const mx = cx + (dx/len)*30;
      const my = cy + (dy/len)*30;
      spawnParticles(mx, my, this.powered ? '#ff0' : '#0ff', 6, dx/len*8, dy/len*8);

      if(this.powered) sfx.shootPower();
      else sfx.shoot();
    }
  },

  takeDamage(dmg) {
    this.health -= dmg;
    sfx.hurt();
    camera.shake(12);
    spawnParticles(this.x+this.w/2, this.y+this.h/2, '#f00', 30);
    hitStop(6);
    updateHUD();
    if (this.health <= 0) triggerGameOver();
    else {
      this.vy = -7;
      this.vx = this.facingRight ? -10 : 10;
    }
  },

  powerUp() {
    this.powered = true;
    this.powerTimer = 8;
    sfx.powerup();
    camera.shake(6);
    updateHUD();
  },

  draw() {
    const cx = this.x;
    const cy = this.y - this.yBop;

    ctx.save();
    
    // Draw trail if powered
    if(this.powered && (Math.abs(this.vx)>2 || Math.abs(this.vy)>2)) {
      ctx.globalAlpha = 0.3;
      ctx.globalCompositeOperation = 'lighter';
      for(let i=1; i<4; i++) {
        const tx = cx - this.vx*i*1.5;
        const ty = cy - this.vy*i*1.5;
        ctx.save();
        ctx.translate(tx + this.w/2, ty);
        if(!this.facingRight) ctx.scale(-1, 1);
        if(assets.player.complete) ctx.drawImage(assets.player, -this.w/2, 0, this.w, this.h);
        ctx.restore();
      }
      ctx.globalCompositeOperation = 'source-over';
      ctx.globalAlpha = 1.0;
      
      // glowing aura overlay
      ctx.shadowColor = '#39ff14';
      ctx.shadowBlur = 10;
    }

    ctx.translate(cx + this.w/2, cy);
    if (!this.facingRight) ctx.scale(-1,1);
    
    if (assets.player.complete && assets.player.naturalWidth > 0) {
      ctx.drawImage(assets.player, -this.w/2, 0, this.w, this.h);
    } else {
      // Fallback
      ctx.fillStyle = this.powered ? '#0f0' : '#00f';
      ctx.fillRect(-this.w/2, 0, this.w, this.h);
    }
    
    // reset shadow
    ctx.shadowBlur = 0;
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
    this.speed = powered ? 30 : 20;
    this.w = powered ? 24 : 16;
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
    
    ctx.globalCompositeOperation = 'lighter';
    ctx.beginPath();
    if(this.trail.length > 0) {
      ctx.moveTo(this.trail[0].x, this.trail[0].y);
      for(let i=1; i<this.trail.length; i++) ctx.lineTo(this.trail[i].x, this.trail[i].y);
    }
    ctx.strokeStyle = this.powered ? 'rgba(255,255,0,0.6)' : 'rgba(0,255,255,0.6)';
    ctx.lineWidth = this.h;
    ctx.stroke();
    
    ctx.translate(this.x, this.y);
    ctx.rotate(this.angle);
    const g = ctx.createLinearGradient(-this.w/2,0,this.w/2,0);
    if (this.powered) {
      g.addColorStop(0,'#ffff00'); g.addColorStop(1,'#ff8800');
    } else {
      g.addColorStop(0,'#00ffff'); g.addColorStop(1,'#0088ff');
    }
    ctx.fillStyle = g;
    ctx.shadowColor = this.powered ? '#ffff00' : '#00ffff';
    ctx.shadowBlur  = 15;
    ctx.beginPath();
    ctx.ellipse(0,0,this.w/2,this.h/2,0,0,Math.PI*2);
    ctx.fill();
    ctx.globalCompositeOperation = 'source-over';
    ctx.restore();
  }
}

// ══════════════════════════════════════════════
//  ENEMY GRUBLIN (Image Based)
// ══════════════════════════════════════════════
class Grublin {
  constructor(x) {
    this.w = 80; this.h = 60; this.pad = 12;
    this.x = x; this.y = GROUND_Y - this.h;
    this.speed = 2.0 + Math.random()*1.0;
    this.health = 2;
    this.scoreValue = 10;
    this.dead = false;
    this.hitFlash = 0;
    this.walkCycle = Math.random()*Math.PI*2;
    this.facingRight = false;
  }
  update() {
    const dist = (player.x + player.w/2) - (this.x + this.w/2);
    const dir = Math.sign(dist);
    this.x += dir * this.speed;
    this.facingRight = dir > 0;
    this.walkCycle += this.speed * 0.12;
    
    if (this.hitFlash > 0) this.hitFlash--;

    if (rectsOverlap(this, player)) {
      player.takeDamage(1);
      this.dead = true; 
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
      spawnParticles(this.x+this.w/2, this.y+this.h/2, '#4a2', 20);
      spawnParticles(this.x+this.w/2, this.y+this.h/2, '#8f0', 10);
      hitStop(3);
      camera.shake(4);
    } else {
      spawnParticles(this.x+this.w/2, this.y+this.h/2, '#4a2', 4);
    }
  }
  draw() {
    const cx = this.x;
    // Bop up and down based on walk
    const yBop = Math.abs(Math.sin(this.walkCycle)) * 4;
    const cy = this.y - yBop;
    
    ctx.save();
    if (this.hitFlash > 0 && this.hitFlash % 2 === 0) {
      ctx.globalCompositeOperation = 'plus-lighter'; // bright flash effect
      ctx.filter = 'brightness(200%) grayscale(100%)';
    }
    
    ctx.translate(cx + this.w/2, cy);
    if (!this.facingRight) ctx.scale(-1,1);
    
    if (assets.grublin.complete && assets.grublin.naturalWidth > 0) {
      ctx.drawImage(assets.grublin, -this.w/2, 0, this.w, this.h);
    } else {
      ctx.fillStyle = '#4a2';
      ctx.fillRect(-this.w/2, 0, this.w, this.h);
    }
    
    ctx.restore();
    
    // HP bar layout
    if(this.health < 2) {
      ctx.fillStyle = '#300';
      ctx.fillRect(cx+10, cy-10, this.w-20, 5);
      ctx.fillStyle = '#0f0';
      ctx.fillRect(cx+10, cy-10, (this.w-20)*(this.health/2), 5);
    }
  }
}

// ══════════════════════════════════════════════
//  BOSS (Image Based)
// ══════════════════════════════════════════════
class Boss {
  constructor() {
    this.w = 220; this.h = 240; this.pad = 30;
    this.x = player.x + W/2 + 300;
    if(this.x > WORLD_W - this.w) this.x = WORLD_W - this.w - 50;
    this.y = GROUND_Y - this.h;
    this.maxHealth = 40;
    this.health = 40;
    this.speed = 1.6;
    this.chargeSpeed = 12;
    this.chargeInterval = 4;
    this.chargeTimer = 2;
    this.charging = false;
    this.chargeStopTimer = 0;
    this.vx = 0;
    this.dead = false;
    this.hitFlash = 0;
    this.phase2 = false;
    this.walkCycle = 0;
    this.facingRight = false;
  }
  update(dt) {
    if (this.health <= this.maxHealth/2 && !this.phase2) {
      this.phase2 = true;
      sfx.explosion();
      camera.shake(25);
      hitStop(12);
      spawnParticles(this.x+this.w/2, this.y+this.h/2, '#f0f', 60, 0, -3);
    }

    this.chargeTimer -= dt;
    if (this.chargeStopTimer > 0) { this.chargeStopTimer -= dt; }

    const dist = (player.x + player.w/2) - (this.x + this.w/2);
    
    if (!this.charging) {
      const spd = this.phase2 ? this.speed*1.8 : this.speed;
      const dir = Math.sign(dist);
      this.facingRight = dir > 0;
      this.x += dir * spd;
      this.walkCycle += spd * 0.08;

      if (this.chargeTimer <= 0) {
        this.charging = true;
        sfx.hurt(); 
        const len = Math.abs(dist)||1;
        this.vx = (dist/len) * this.chargeSpeed * (this.phase2 ? 1.4 : 1);
        this.chargeStopTimer = 0.6;
        this.chargeTimer = this.phase2 ? 2.5 : this.chargeInterval;
        
        spawnParticles(this.x+this.w/2, this.y+this.h, '#aaa', 20);
      }
    } else {
      this.x += this.vx;
      if (Math.random() < 0.4) spawnParticles(this.x+this.w/2, this.y+this.h, '#555', 3);
      
      if (this.chargeStopTimer <= 0) {
        this.charging = false;
        this.vx = 0;
        camera.shake(10); // thud
      }
    }

    this.x = Math.max(0, Math.min(WORLD_W-this.w, this.x));
    this.y = GROUND_Y - this.h;

    // boss hit detection is a bit tighter than the huge sprite rect
    if (rectsOverlap(this, player)) {
      player.takeDamage(2); 
      player.vx = player.x < this.x ? -15 : 15;
      player.vy = -6;
    }

    if (this.hitFlash > 0) this.hitFlash--;
  }
  takeDamage(dmg) {
    this.health -= dmg;
    this.hitFlash = 6;
    sfx.hit();
    spawnDamageText(this.x+this.w/2, this.y-20, dmg);
    
    spawnParticles(this.x+Math.random()*this.w, this.y+Math.random()*this.h, this.phase2 ? '#f0f' : '#f40', 12);

    if (this.health <= 0) {
      addScore(1000);
      this.dead = true;
      sfx.explosion();
      camera.shake(40);
      hitStop(25);
      spawnParticles(this.x+this.w/2, this.y+this.h/2, '#ff4400', 120, 0, -6);
      spawnParticles(this.x+this.w/2, this.y+this.h/2, '#f00', 60, 0, -12);
      triggerWin();
    }
  }
  draw() {
    const cx = this.x;
    const yBop = this.charging ? Math.random()*8 : Math.abs(Math.sin(this.walkCycle))*8;
    const cy = this.y - yBop;
    
    ctx.save();
    if (this.hitFlash > 0 && this.hitFlash%2===0) {
      ctx.globalCompositeOperation = 'plus-lighter';
      ctx.filter = 'brightness(200%) sepia(100%) hue-rotate(300deg)';
    } else if (this.phase2) {
      // Glow red in phase 2 natively
      ctx.filter = 'brightness(130%) sepia(80%) hue-rotate(300deg)';
    }

    ctx.translate(cx + this.w/2, cy);
    if (!this.facingRight) ctx.scale(-1,1); // Original image is facing left
    
    if (assets.boss.complete && assets.boss.naturalWidth > 0) {
      ctx.drawImage(assets.boss, -this.w/2, 0, this.w, this.h);
    } else {
      ctx.fillStyle = this.phase2 ? '#f0f' : '#800';
      ctx.fillRect(-this.w/2, 0, this.w, this.h);
    }
    
    ctx.restore();

    // HP bar layout
    ctx.fillStyle = '#200';
    ctx.fillRect(cx, cy-30, this.w, 12);
    const frac = Math.max(0,this.health/this.maxHealth);
    const hcol = this.phase2 ? '#ff00ff' : '#ff3300';
    ctx.fillStyle = hcol;
    ctx.fillRect(cx, cy-30, this.w*frac, 12);
    
    ctx.fillStyle='#fff'; ctx.font='bold 16px sans-serif'; ctx.textAlign='center';
    ctx.shadowColor = '#000'; ctx.shadowBlur = 4;
    ctx.fillText(this.phase2 ? 'VOID OVERLORD' : 'OVERLORD', cx+this.w/2, cy-40);
    ctx.shadowBlur = 0;
  }
}

// ══════════════════════════════════════════════
//  SLUG CANISTER (Kept Procedural / Canvas drew)
// ══════════════════════════════════════════════
class Canister {
  constructor(x) {
    this.x = x; this.y = GROUND_Y - 32;
    this.w = 26; this.h = 32; this.pad = 0;
    this.dead = false;
    this.bob = 0;
  }
  update() {
    this.bob += 0.08;
    if (rectsOverlap(this, player)) {
      player.powerUp();
      this.dead = true;
      spawnParticles(this.x+this.w/2, this.y+this.h/2, '#39ff14', 30);
    }
  }
  draw() {
    const cy = this.y + Math.sin(this.bob)*6;
    ctx.shadowColor = '#39ff14';
    ctx.shadowBlur  = 20;
    const cg = ctx.createLinearGradient(this.x,cy,this.x+this.w,cy+this.h);
    cg.addColorStop(0,'#aaff44'); cg.addColorStop(1,'#22aa00');
    ctx.fillStyle = cg;
    ctx.beginPath();
    ctx.roundRect(this.x, cy+6, this.w, this.h-6, 5);
    ctx.fill();
    ctx.fillStyle='#ffffaa';
    ctx.fillRect(this.x+4,cy,this.w-8,8);
    ctx.fillStyle='#fff';
    ctx.font='bold 10px sans-serif'; ctx.textAlign='center';
    ctx.fillText('⚡',this.x+this.w/2, cy+this.h-6);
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
    const s = Math.random()*6+1;
    particles.push({
      x, y, 
      vx: Math.cos(a)*s + baseVx,
      vy: Math.sin(a)*s - 2 + baseVy,
      life: 1 + Math.random()*0.6,
      color,
      size: Math.random()*5 + 2
    });
  }
}

function spawnDamageText(x, y, dmg) {
  damageTexts.push({
    x: x + (Math.random()*40 - 20), 
    y, life: 1.5, text: `-${dmg}`,
    vy: -2.5, vx: (Math.random()-0.5)*2
  });
}

// ══════════════════════════════════════════════
//  GAME STATE
// ══════════════════════════════════════════════
let slugs=[], grublins=[], canisters=[], boss=null;
let bossSpawned=false;
let grublinTimer=0, grublinInterval=2.0;
let canisterTimer=0;
let wave=0;

function addScore(s) {
  score += s;
  updateHUD();
}

function spawnGrublin() {
  const leftEdge = camera.x - 100;
  const rightEdge = camera.x + W + 100;
  const x = Math.random() > 0.5 ? leftEdge : rightEdge;
  const validX = Math.max(0, Math.min(WORLD_W-80, x));
  grublins.push(new Grublin(validX));
}

function maybeSpawnCanister() {
  if (Math.random() < 0.5) {
    const leftLimit = Math.max(100, camera.x);
    const rightLimit = Math.min(camera.x + W, WORLD_W - 100);
    const x = leftLimit + Math.random()*(rightLimit - leftLimit);
    canisters.push(new Canister(x));
  }
}

function triggerGameOver() {
  gameState='over';
  hud.style.display = 'none';
  goScoreEl.textContent='FINAL SCORE: '+score;
  document.getElementById('gameover-screen').style.display='flex';
}

function triggerWin() {
  gameState='win';
  hud.style.display = 'none';
  winScoreEl.textContent='FINAL SCORE: '+score;
  document.getElementById('win-screen').style.display='flex';
}

let lastTime=0;
function gameLoop(ts) {
  const dt = Math.min((ts - lastTime)/1000, 0.05);
  lastTime=ts;

  if (gameState==='loading') return;

  if (gameState!=='playing') { 
    // Just render background behind menus
    camera.shakeIntensity = 0; 
    camera.update();
    render();
    animId=requestAnimationFrame(gameLoop); 
    return; 
  }

  if(hitStopFrames > 0) {
    hitStopFrames--;
    render(); 
  } else {
    update(dt);
    render();
  }

  animId=requestAnimationFrame(gameLoop);
}

function update(dt) {
  camera.update();
  player.update(dt);

  if (!bossSpawned) {
    grublinTimer -= dt;
    if (grublinTimer <= 0) {
      wave++;
      const count = Math.min(1+Math.floor(wave/2), 8);
      for (let i=0;i<count;i++) spawnGrublin();
      grublinTimer = Math.max(1.0, grublinInterval - wave*0.1);
    }
    canisterTimer -= dt;
    if (canisterTimer <= 0) {
      maybeSpawnCanister();
      canisterTimer = 10;
    }
    if (wave >= 12 && !bossSpawned) {
      boss = new Boss();
      bossSpawned = true;
    }
  }

  grublins.forEach(g=>g.update());
  grublins = grublins.filter(g=>!g.dead);

  canisters.forEach(c=>c.update());
  canisters = canisters.filter(c=>!c.dead);

  if (boss && !boss.dead) boss.update(dt);

  slugs.forEach(s=>s.update(dt));

  for (const slug of slugs) {
    if (slug.dead) continue;
    for (const g of grublins) {
      if (rectsOverlap(slug.getBounds(), g)) {
        g.takeDamage(slug.powered ? 2 : 1);
        slug.dead=true;
        break;
      }
    }
    if (boss && !boss.dead && rectsOverlap(slug.getBounds(), boss)) {
      boss.takeDamage(slug.powered ? 2 : 1);
      slug.dead=true;
    }
  }
  slugs = slugs.filter(s=>!s.dead);

  player.grounded = false;
  if (player.y + player.h >= GROUND_Y) {
    player.y = GROUND_Y - player.h;
    player.vy = 0;
    player.grounded = true;
  }

  for (const p of particles) {
    p.vy += GRAVITY * 0.4; 
    p.vx *= 0.96; 
    p.x+=p.vx; p.y+=p.vy; p.life-=dt*2.5;
  }
  particles=particles.filter(p=>p.life>0);
  
  for(const dt of damageTexts) {
    dt.y += dt.vy;
    dt.x += dt.vx;
    dt.life -= 0.02;
  }
  damageTexts = damageTexts.filter(dt=>dt.life>0);
}

function render() {
  // Bg logic
  ctx.fillStyle='#010105';
  ctx.fillRect(0,0,W,H);

  ctx.save();
  ctx.translate(-camera.x + camera.shakeX, -camera.y + camera.shakeY);

  // Parallax Layer 1 (Nebula Image)
  if (assets.bg1.complete && assets.bg1.naturalWidth > 0) {
    const parallaxSpeed = 0.2;
    // Draw repeating wide bg
    const bgScale = 1.0; 
    const drawW = assets.bg1.width * bgScale;
    const drawH = assets.bg1.height * bgScale;
    
    // offset so image starts offscreen to left
    let startX = -drawW/2 + camera.x * (1 - parallaxSpeed); 
    
    // tile across world breadth
    for(let i=0; i<3; i++) {
        // center vertically on the ground
        ctx.drawImage(assets.bg1, startX + (i*drawW), GROUND_Y - drawH + 100, drawW, drawH);
    }
  }

  // Draw Grid lines on floor
  ctx.strokeStyle='rgba(57,255,20,0.2)';
  ctx.lineWidth=2;
  ctx.beginPath();
  for (let gx=0;gx<WORLD_W;gx+=80) {
    ctx.moveTo(gx,GROUND_Y); ctx.lineTo(gx - 40,H+200);
  }
  ctx.stroke();
  
  // Floor Glow
  ctx.fillStyle='#39ff14';
  ctx.shadowColor = '#39ff14';
  ctx.shadowBlur = 15;
  ctx.fillRect(0,GROUND_Y,WORLD_W,3);
  ctx.shadowBlur = 0;

  // Ground solid
  const gg = ctx.createLinearGradient(0,GROUND_Y,0,H+200);
  gg.addColorStop(0,'#040a04'); gg.addColorStop(1,'#000');
  ctx.fillStyle=gg;
  ctx.fillRect(0,GROUND_Y+3,WORLD_W,H-GROUND_Y+200);

  // Entities
  canisters.forEach(c=>c.draw());
  grublins.forEach(g=>g.draw());
  if (boss && !boss.dead) boss.draw();
  slugs.forEach(s=>s.draw());
  player.draw();

  // Particles
  ctx.globalCompositeOperation = 'lighter';
  for (const p of particles) {
    ctx.globalAlpha = Math.max(0, p.life);
    ctx.fillStyle = p.color;
    ctx.shadowColor = p.color;
    ctx.shadowBlur = 8;
    ctx.beginPath(); ctx.arc(p.x,p.y,p.size,0,Math.PI*2); ctx.fill();
  }
  ctx.globalAlpha=1;
  ctx.shadowBlur = 0;
  ctx.globalCompositeOperation = 'source-over';
  
  // Damage Texts
  for (const dt of damageTexts) {
    ctx.globalAlpha = Math.max(0, dt.life);
    ctx.fillStyle='#fff'; 
    ctx.font='bold 24px "Segoe UI", sans-serif'; 
    ctx.textAlign='center';
    ctx.shadowColor = '#f00'; ctx.shadowBlur = 8;
    ctx.fillText(dt.text, dt.x, dt.y);
  }
  ctx.globalAlpha=1;
  ctx.shadowBlur = 0;

  if (gameState === 'playing' && !bossSpawned) {
    ctx.fillStyle='rgba(255,255,255,0.6)';
    ctx.font='16px sans-serif'; ctx.textAlign='left';
    ctx.fillText(`WAVE ${wave}  //  BOSS AT WAVE 12`, camera.x + 30, camera.y + H - 20);
  }

  ctx.restore();
}

function startGame() {
  if (audioCtx.state === 'suspended') audioCtx.resume();
  
  startScreen.style.display='none';
  document.getElementById('gameover-screen').style.display='none';
  document.getElementById('win-screen').style.display='none';
  hud.style.display = 'flex';

  score=0; slugs=[]; grublins=[]; canisters=[]; particles=[]; damageTexts=[];
  boss=null; bossSpawned=false;
  grublinTimer=1; canisterTimer=12; wave=0;
  
  camera.x = 0; camera.y = 0; camera.shakeIntensity = 0;

  player.reset();
  updateHUD();
  gameState='playing';
  lastTime=performance.now();
  
  sfx.jump(); // confirm sound
}

// Start loading process
loadAssets();

</script>
</body>
</html>
"""

with open('/Users/debangshusarkar/slugtera/index.html', 'w') as f:
    f.write(html_code)
print("Game rewritten successfully with high-res sprite logic.")
