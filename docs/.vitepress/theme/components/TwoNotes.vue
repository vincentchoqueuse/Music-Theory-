<script setup lang="ts">
// Two notes f and g. Move f while keeping either the difference g − f (hertz) or the ratio g / f.
// Heard: only the constant ratio keeps the same jump. Seen: the gap on a hertz axis and on a log axis.
import { computed, ref } from 'vue'
import { audio } from '../lib/grid'

const mode = ref<'diff' | 'ratio'>('diff')
const pos = ref(1) // f = 110 · 2^pos
const f = computed(() => 110 * Math.pow(2, pos.value))
const pair = (hz: number) => (mode.value === 'diff' ? hz + 110 : hz * 1.5) // both give 330 at f = 220
const g = computed(() => pair(f.value))

function beep(hz: number, t: number, dur: number) {
  const a = audio()
  const o = a.createOscillator(), gn = a.createGain()
  o.type = 'sine'; o.frequency.value = hz
  gn.gain.setValueAtTime(0, t); gn.gain.linearRampToValueAtTime(0.2, t + 0.02)
  gn.gain.setValueAtTime(0.2, t + dur - 0.05); gn.gain.linearRampToValueAtTime(0, t + dur)
  o.connect(gn).connect(a.destination); o.start(t); o.stop(t + dur + 0.02)
}
function jump(hz: number, t: number) { beep(hz, t, 0.5); beep(pair(hz), t + 0.55, 0.5) }
function listen() { jump(f.value, audio().currentTime + 0.05) }
function compare() {
  const t = audio().currentTime + 0.05
  ;[220, 440, 880].forEach((hz, c) => {
    jump(hz, t + c * 1.4)
    setTimeout(() => (pos.value = Math.log2(hz / 110)), 50 + c * 1400)
  })
}

// drawing
const W = 640, PL = 16, PR = 16, DUR = 0.02
const sx = (t: number) => PL + (t / DUR) * (W - PL - PR)
const wave = (hz: number, mid: number) => {
  let d = ''
  for (let m = 0; m <= 600; m++) {
    const t = (DUR * m) / 600
    d += `${m ? 'L' : 'M'}${sx(t).toFixed(1)},${(mid - 20 * Math.cos(2 * Math.PI * hz * t)).toFixed(1)} `
  }
  return d
}
const HZ0 = 0, HZ1 = 1400, V0 = 0, V1 = Math.log2(1400 / 110)
const xh = (hz: number) => PL + 40 + ((hz - HZ0) / (HZ1 - HZ0)) * (W - PL - PR - 40)
const xv = (hz: number) => PL + 40 + ((Math.log2(hz / 110) - V0) / (V1 - V0)) * (W - PL - PR - 40)
const hzTicks = [110, 220, 440, 880, 1320]
const YH = 160, YV = 216
</script>

<template>
  <div class="lg-widget">
    <div class="controls">
      <label><input type="radio" value="diff" v-model="mode" /> same difference: <i>g</i> = <i>f</i> + 110 Hz</label>
      <label><input type="radio" value="ratio" v-model="mode" /> same ratio: <i>g</i> = 1.5 <i>f</i></label>
    </div>
    <div class="controls">
      <label><i>f</i> <input type="range" min="0" max="3" step="0.005" v-model.number="pos" style="width:200px" /></label>
      <button @click="listen">▶ f then g</button>
      <button @click="compare">▶ at 220, 440, 880 Hz</button>
    </div>
    <div class="controls">
      <span class="readout">f = {{ f.toFixed(0) }} Hz · g = {{ g.toFixed(0) }} Hz · g − f = {{ (g - f).toFixed(0) }} Hz · log₂(g / f) = {{ Math.log2(g / f).toFixed(3) }}</span>
    </div>
    <svg :viewBox="`0 0 ${W} 250`" width="100%">
      <!-- the two sinusoids over 20 ms -->
      <text :x="PL" y="12" font-size="12" fill="var(--lg-latent)">f</text>
      <path :d="wave(f, 34)" fill="none" stroke="var(--lg-latent)" stroke-width="1.8" />
      <text :x="PL" y="70" font-size="12" fill="var(--lg-onset)">g</text>
      <path :d="wave(g, 92)" fill="none" stroke="var(--lg-onset)" stroke-width="1.8" />
      <text :x="W - PR" y="128" font-size="11" text-anchor="end" fill="var(--vp-c-text-3)">20 ms</text>
      <!-- hertz axis -->
      <text :x="PL" :y="YH + 4" font-size="12" fill="var(--vp-c-text-2)">hertz</text>
      <line :x1="xh(HZ0)" :y1="YH" :x2="xh(HZ1)" :y2="YH" stroke="var(--lg-grid)" />
      <g v-for="hz in hzTicks" :key="'h' + hz">
        <line :x1="xh(hz)" :y1="YH - 4" :x2="xh(hz)" :y2="YH + 4" stroke="var(--vp-c-text-3)" />
        <text :x="xh(hz)" :y="YH + 18" font-size="10" text-anchor="middle" fill="var(--vp-c-text-3)">{{ hz }}</text>
      </g>
      <line :x1="xh(f)" :y1="YH" :x2="xh(g)" :y2="YH" stroke="var(--vp-c-text-1)" stroke-width="5" stroke-opacity="0.5" />
      <circle :cx="xh(f)" :cy="YH" r="5" fill="var(--lg-latent)" />
      <circle :cx="xh(g)" :cy="YH" r="5" fill="var(--lg-onset)" />
      <!-- log axis -->
      <text :x="PL" :y="YV + 4" font-size="12" fill="var(--vp-c-text-2)">log</text>
      <line :x1="xv(110)" :y1="YV" :x2="xv(HZ1)" :y2="YV" stroke="var(--lg-grid)" />
      <g v-for="hz in hzTicks" :key="'v' + hz">
        <line :x1="xv(hz)" :y1="YV - 4" :x2="xv(hz)" :y2="YV + 4" stroke="var(--vp-c-text-3)" />
        <text :x="xv(hz)" :y="YV + 18" font-size="10" text-anchor="middle" fill="var(--vp-c-text-3)">{{ hz }}</text>
      </g>
      <line :x1="xv(f)" :y1="YV" :x2="xv(g)" :y2="YV" stroke="var(--vp-c-text-1)" stroke-width="5" stroke-opacity="0.5" />
      <circle :cx="xv(f)" :cy="YV" r="5" fill="var(--lg-latent)" />
      <circle :cx="xv(g)" :cy="YV" r="5" fill="var(--lg-onset)" />
    </svg>
    <div class="caption">Two notes, f (orange) and g (blue), and the gap between them on a hertz axis and on a logarithmic
      axis. With the same difference in hertz the jump heard shrinks as f rises; with the same ratio it stays the same,
      and so does the gap on the logarithmic axis.</div>
  </div>
</template>
