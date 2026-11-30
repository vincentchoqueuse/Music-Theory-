<script setup lang="ts">
// Two axes for the same grid. Bottom: the perceived height v = log2(f / f0), where the grid is
// uniform (N steps per unit). Top: the frequency f in hertz, where the same grid has a constant ratio.
import { computed, ref } from 'vue'
import { audio } from '../lib/grid'

const F0 = 440
const N = ref(12)
const sel = ref(0)
const W = 640, H = 250, PL = 28, PR = 28, YF = 54, YV = 196
const sxf = (hz: number) => PL + ((hz - F0 / 2) / (2 * F0 - F0 / 2)) * (W - PL - PR)
const sxv = (v: number) => PL + ((v + 1) / 2) * (W - PL - PR)
const marks = computed(() =>
  Array.from({ length: 2 * N.value + 1 }, (_, m) => {
    const n = m - N.value
    return { n, v: n / N.value, hz: F0 * Math.pow(2, n / N.value), major: n % N.value === 0 }
  }),
)
const cur = computed(() => marks.value.find((m) => m.n === sel.value) ?? marks.value[N.value])
function beep(hz: number, t: number, dur = 0.3) {
  const a = audio()
  const o = a.createOscillator(), g = a.createGain()
  o.type = 'sine'; o.frequency.value = hz
  g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(0.22, t + 0.015)
  g.gain.setValueAtTime(0.22, t + dur - 0.04); g.gain.linearRampToValueAtTime(0, t + dur)
  o.connect(g).connect(a.destination); o.start(t); o.stop(t + dur + 0.02)
}
function pick(n: number, hz: number) { sel.value = n; beep(hz, audio().currentTime + 0.01, 0.5) }
function climb() {
  const t0 = audio().currentTime + 0.05
  marks.value.filter((m) => m.n >= 0).forEach((m, c) => {
    beep(m.hz, t0 + c * 0.28, 0.26)
    setTimeout(() => (sel.value = m.n), 50 + c * 280)
  })
}
function setN() { sel.value = 0 }
</script>

<template>
  <div class="lg-widget">
    <div class="controls">
      <label><i>N</i> <input type="range" min="1" max="24" step="1" v-model.number="N" @input="setN" style="width:160px" /> {{ N }}</label>
      <button @click="climb">▶ climb one doubling</button>
      <span class="readout">n = {{ cur.n }}   ·   v = {{ cur.v.toFixed(3) }}   ·   f = {{ cur.hz.toFixed(1) }} Hz</span>
    </div>
    <svg :viewBox="`0 0 ${W} ${H}`" width="100%">
      <text :x="PL" y="16" font-size="13" fill="var(--lg-latent)">frequency f (Hz): steps of constant ratio</text>
      <text :x="PL" :y="H - 6" font-size="13" fill="var(--lg-onset)">perceived height v = log₂(f / f₀): uniform steps</text>
      <line :x1="PL" :y1="YF" :x2="W - PR" :y2="YF" stroke="var(--lg-grid)" />
      <line :x1="PL" :y1="YV" :x2="W - PR" :y2="YV" stroke="var(--lg-grid)" />
      <g v-for="m in marks" :key="m.n" style="cursor:pointer" @click="pick(m.n, m.hz)">
        <line :x1="sxf(m.hz)" :y1="YF" :x2="sxv(m.v)" :y2="YV"
          :stroke="m.n === cur.n ? 'var(--vp-c-text-1)' : 'var(--vp-c-divider)'" :stroke-width="m.n === cur.n ? 2 : m.major ? 1.5 : 0.9" />
        <line :x1="sxf(m.hz)" :y1="YF - (m.major ? 10 : 6)" :x2="sxf(m.hz)" :y2="YF" stroke="var(--lg-latent)" :stroke-width="m.major ? 2.5 : 1.5" />
        <line :x1="sxv(m.v)" :y1="YV" :x2="sxv(m.v)" :y2="YV + (m.major ? 10 : 6)" stroke="var(--lg-onset)" :stroke-width="m.major ? 2.5 : 1.5" />
        <text v-if="m.major" :x="sxf(m.hz)" :y="YF - 16" font-size="12" text-anchor="middle" fill="var(--lg-latent)">{{ m.hz }}</text>
        <text v-if="m.major" :x="sxv(m.v)" :y="YV + 24" font-size="12" text-anchor="middle" fill="var(--lg-onset)">{{ m.v }}</text>
        <!-- wide invisible target for the finger -->
        <line :x1="sxf(m.hz)" :y1="YF - 12" :x2="sxv(m.v)" :y2="YV + 12" stroke="transparent" stroke-width="10" />
      </g>
      <circle :cx="sxf(cur.hz)" :cy="YF" r="5" fill="var(--lg-latent)" />
      <circle :cx="sxv(cur.v)" :cy="YV" r="5" fill="var(--lg-onset)" />
    </svg>
    <div class="caption">The same grid on two axes, f₀ = 440 Hz. Bottom: N equal steps per unit of v. Top: the same steps in
      hertz, each one a multiplication by 2^(1/N). Press a line to hear its step.</div>
  </div>
</template>
