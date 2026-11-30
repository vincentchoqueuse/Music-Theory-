<script setup lang="ts">
// A chain of K sounds linked by the ratio 3/2, folded into one doubling (one turn of the circle):
// positions n·log2(3/2) mod 1, n = 0..K−1. Same layout as ScaleCircle. Frequencies for q = 4,
// from the same first sound: 440 · 2^(−9/12) · 2^v. Past K = 12 the new sounds fall 19.6
// thousandths of a doubling beside the first twelve (the comma).
import { computed, ref } from 'vue'
import { audio } from '../lib/grid'

const ALPHA = Math.log2(3 / 2)
const F0 = 440 * Math.pow(2, -9 / 12)
const K = ref(7)
const sel = ref(-1)
const W = 640, H = 380, CX = 320, CY = 190, R = 118
const ang = (turn: number) => 2 * Math.PI * turn - Math.PI / 2
const at = (turn: number, rad: number) => ({ x: CX + rad * Math.cos(ang(turn)), y: CY + rad * Math.sin(ang(turn)) })
const anchor = (turn: number) => (Math.cos(ang(turn)) > 0.3 ? 'start' : Math.cos(ang(turn)) < -0.3 ? 'end' : 'middle')
const v = (n: number) => (n * ALPHA) % 1
const freq = (n: number) => F0 * Math.pow(2, v(n))
const sounds = computed(() => Array.from({ length: K.value }, (_, n) => {
  const a = anchor(v(n))
  return { n, p: at(v(n), R), l: at(v(n), a === 'middle' ? R + 30 : R + 18), a, last: n === K.value - 1 }
}))
// the sounds in increasing order of frequency, for listening
const order = computed(() => sounds.value.map((s) => s.n).sort((a, b) => v(a) - v(b)))
const shown = computed(() => (sel.value >= 0 && sel.value < K.value ? sel.value : K.value - 1))

function tone(f: number, t: number, dur: number) {
  const ctx = audio()
  const o = ctx.createOscillator(), g = ctx.createGain()
  o.type = 'triangle'; o.frequency.value = f
  g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(0.22, t + 0.015)
  g.gain.setValueAtTime(0.22, t + dur - 0.08); g.gain.linearRampToValueAtTime(0, t + dur - 0.02)
  o.connect(g).connect(ctx.destination); o.start(t); o.stop(t + dur)
}
function play(n: number) {
  sel.value = n
  tone(freq(n), audio().currentTime + 0.02, 0.7)
}
function listen() {
  const t0 = audio().currentTime + 0.05
  const seq = order.value
  seq.forEach((n, c) => {
    tone(freq(n), t0 + c * 0.32, 0.32)
    setTimeout(() => (sel.value = n), 50 + c * 320)
  })
  tone(2 * F0, t0 + seq.length * 0.32, 0.32)
  setTimeout(() => (sel.value = -1), 50 + (seq.length + 1) * 320)
}
</script>

<template>
  <div class="lg-widget">
    <div class="controls">
      <label><i>K</i> sounds <input type="range" min="2" max="24" step="1" v-model.number="K" style="width:170px" /> {{ K }}</label>
      <button v-for="k in [5, 7, 12, 13, 24]" :key="k" :class="{ active: K === k }" @click="K = k">{{ k }}</button>
      <button @click="listen">▶ listen</button>
    </div>
    <svg :viewBox="`0 0 ${W} ${H}`" width="100%">
      <circle :cx="CX" :cy="CY" :r="R" fill="none" stroke="var(--lg-grid)" stroke-width="1.5" />
      <g v-for="s in sounds" :key="s.n" style="cursor:pointer" @click="play(s.n)">
        <circle :cx="s.p.x" :cy="s.p.y" r="14" fill="transparent" />
        <circle :cx="s.p.x" :cy="s.p.y" :r="s.n === shown ? 9 : K > 12 ? 5 : 6.5" :fill="s.n < 12 ? 'var(--lg-onset)' : 'var(--vp-c-bg)'"
          :stroke="s.n === shown ? 'var(--lg-latent)' : 'var(--lg-onset)'" stroke-width="2.5" />
        <text v-if="K <= 12" :x="s.l.x" :y="s.l.y + 4" font-size="13" :text-anchor="s.a" fill="var(--vp-c-text-1)"><tspan font-weight="700">{{ s.n }}</tspan> · {{ freq(s.n).toFixed(1) }} Hz</text>
      </g>
      <text :x="CX" :y="CY - 22" font-size="13" text-anchor="middle" fill="var(--vp-c-text-2)">n = {{ shown }}, v = {{ (1000 * v(shown)).toFixed(1) }}</text>
      <text :x="CX" :y="CY + 2" font-size="16" font-weight="700" text-anchor="middle" fill="var(--lg-latent)">{{ freq(shown).toFixed(2) }} Hz</text>
      <text v-if="shown >= 12" :x="CX" :y="CY + 24" font-size="12" text-anchor="middle" fill="var(--vp-c-text-2)">19.6 beside sound n = {{ shown - 12 }}</text>
    </svg>
    <div class="caption">One turn = one doubling, K sounds linked by the ratio 3/2. Each sound: its index n in the chain and its frequency
      for q = 4. The centre shows the last sound added, or the one clicked. Past K = 12 the new sounds (hollow dots) fall beside
      the first twelve. Click a sound to hear it, or listen to all of them in order.</div>
  </div>
</template>
