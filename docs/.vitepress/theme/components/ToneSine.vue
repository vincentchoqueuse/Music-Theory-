<script setup lang="ts">
// One note = one frequency f: the sinusoid cos(2π f t), drawn over 20 ms, and heard.
import { computed, ref } from 'vue'
import { audio } from '../lib/grid'

const pos = ref(1) // slider position; f = 110 · 2^pos
const f = computed(() => 110 * Math.pow(2, pos.value))
const DUR = 0.02 // seconds shown
const W = 640, H = 170, PL = 16, PR = 16, MID = 78, AMP = 52
const sx = (t: number) => PL + (t / DUR) * (W - PL - PR)
const path = computed(() => {
  let d = ''
  for (let m = 0; m <= 800; m++) {
    const t = (DUR * m) / 800
    d += `${m ? 'L' : 'M'}${sx(t).toFixed(1)},${(MID - AMP * Math.cos(2 * Math.PI * f.value * t)).toFixed(1)} `
  }
  return d
})
function play() {
  const a = audio(), t = a.currentTime + 0.02
  const o = a.createOscillator(), g = a.createGain()
  o.type = 'sine'; o.frequency.value = f.value
  g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(0.25, t + 0.02)
  g.gain.setValueAtTime(0.25, t + 0.9); g.gain.linearRampToValueAtTime(0, t + 1)
  o.connect(g).connect(a.destination); o.start(t); o.stop(t + 1.05)
}
</script>

<template>
  <div class="lg-widget">
    <div class="controls">
      <label><i>f</i> <input type="range" min="0" max="3" step="0.005" v-model.number="pos" style="width:240px" /></label>
      <span class="readout">f = {{ f.toFixed(1) }} Hz   ·   one period = {{ (1000 / f).toFixed(2) }} ms</span>
      <button @click="play">▶ listen</button>
    </div>
    <svg :viewBox="`0 0 ${W} ${H}`" width="100%">
      <line :x1="PL" :y1="MID" :x2="W - PR" :y2="MID" stroke="var(--vp-c-divider)" />
      <rect :x="sx(0)" :y="MID - AMP - 6" :width="sx(1 / f) - sx(0)" :height="2 * AMP + 12" fill="var(--lg-onset)" fill-opacity="0.1" />
      <path :d="path" fill="none" stroke="var(--lg-latent)" stroke-width="2" />
      <g v-for="ms in [0, 5, 10, 15, 20]" :key="ms">
        <line :x1="sx(ms / 1000)" :y1="H - 30" :x2="sx(ms / 1000)" :y2="H - 24" stroke="var(--vp-c-text-3)" />
        <text :x="sx(ms / 1000)" :y="H - 10" font-size="12" text-anchor="middle" fill="var(--vp-c-text-3)">{{ ms }} ms</text>
      </g>
    </svg>
    <div class="caption">The sinusoid cos(2π f t) over 20 milliseconds. Shaded: one period. A higher frequency
      gives a shorter period and a higher sound.</div>
  </div>
</template>
