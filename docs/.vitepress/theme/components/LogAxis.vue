<script setup lang="ts">
// The change of variable v = log2(f / f0): a uniform grid on v (vertical axis) is a grid of
// constant ratio on f (horizontal axis).
import { computed, ref } from 'vue'

const F0 = 110, OCT = 3, SUB = 4 // three doublings, 4 uniform marks per doubling
const v = ref(1.35)
const f = computed(() => F0 * Math.pow(2, v.value))
const W = 640, H = 330, PL = 64, PR = 16, PT = 16, PB = 46
const FMAX = F0 * Math.pow(2, OCT)
const sx = (hz: number) => PL + ((hz - F0) / (FMAX - F0)) * (W - PL - PR)
const sy = (u: number) => H - PB - (u / OCT) * (H - PT - PB)
const marks = Array.from({ length: OCT * SUB + 1 }, (_, m) => {
  const u = m / SUB
  return { u, hz: F0 * Math.pow(2, u), major: m % SUB === 0 }
})
const curve = computed(() => {
  let d = ''
  for (let m = 0; m <= 200; m++) {
    const u = (OCT * m) / 200
    d += `${m ? 'L' : 'M'}${sx(F0 * Math.pow(2, u)).toFixed(1)},${sy(u).toFixed(1)} `
  }
  return d
})
</script>

<template>
  <div class="lg-widget">
    <div class="controls">
      <label>position <input type="range" min="0" :max="OCT" step="0.01" v-model.number="v" style="width:220px" /></label>
      <span class="readout">f = {{ f.toFixed(1) }} Hz   ·   log₂(f / f₀) = {{ v.toFixed(2) }}</span>
    </div>
    <svg :viewBox="`0 0 ${W} ${H}`" width="100%">
      <!-- uniform grid on the vertical axis, its image on the horizontal axis -->
      <g v-for="m in marks" :key="m.u">
        <line :x1="PL" :y1="sy(m.u)" :x2="sx(m.hz)" :y2="sy(m.u)" stroke="var(--vp-c-divider)" :stroke-width="m.major ? 1.4 : 0.8" />
        <line :x1="sx(m.hz)" :y1="sy(m.u)" :x2="sx(m.hz)" :y2="H - PB" stroke="var(--vp-c-divider)" :stroke-width="m.major ? 1.4 : 0.8" />
        <line :x1="PL - 5" :y1="sy(m.u)" :x2="PL" :y2="sy(m.u)" stroke="var(--lg-onset)" :stroke-width="m.major ? 2.5 : 1.5" />
        <line :x1="sx(m.hz)" :y1="H - PB" :x2="sx(m.hz)" :y2="H - PB + 6" stroke="var(--lg-latent)" :stroke-width="m.major ? 2.5 : 1.5" />
        <text v-if="m.major" :x="PL - 10" :y="sy(m.u) + 4" font-size="12" text-anchor="end" fill="var(--lg-onset)">{{ m.u }}</text>
        <text v-if="m.major" :x="sx(m.hz)" :y="H - PB + 20" font-size="12" text-anchor="middle" fill="var(--lg-latent)">{{ m.hz }}</text>
      </g>
      <line :x1="PL" :y1="PT" :x2="PL" :y2="H - PB" stroke="var(--lg-grid)" />
      <line :x1="PL" :y1="H - PB" :x2="W - PR" :y2="H - PB" stroke="var(--lg-grid)" />
      <text :x="W - PR" :y="H - 8" font-size="13" text-anchor="end" fill="var(--lg-latent)">frequency f (Hz): marks at a constant ratio</text>
      <text :x="14" :y="(PT + H - PB) / 2" font-size="13" text-anchor="middle" fill="var(--lg-onset)"
        :transform="`rotate(-90 14 ${(PT + H - PB) / 2})`">log₂(f / f₀): uniform marks</text>
      <!-- the function -->
      <path :d="curve" stroke="var(--vp-c-text-1)" stroke-width="2.2" fill="none" />
      <text :x="sx(560)" :y="sy(2.05)" font-size="13" font-style="italic" fill="var(--vp-c-text-1)">log₂(f / f₀)</text>
      <!-- the current value -->
      <line :x1="sx(f)" :y1="sy(v)" :x2="sx(f)" :y2="H - PB" stroke="var(--lg-latent)" stroke-width="1.5" stroke-dasharray="4 3" />
      <line :x1="PL" :y1="sy(v)" :x2="sx(f)" :y2="sy(v)" stroke="var(--lg-onset)" stroke-width="1.5" stroke-dasharray="4 3" />
      <circle :cx="sx(f)" :cy="H - PB" r="5" fill="var(--lg-latent)" />
      <circle :cx="PL" :cy="sy(v)" r="5" fill="var(--lg-onset)" />
      <circle :cx="sx(f)" :cy="sy(v)" r="5" fill="var(--vp-c-text-1)" />
    </svg>
    <div class="caption">Horizontal axis: the frequency in hertz. Vertical axis: its logarithm. The curve goes from one
      to the other. Equal steps on the vertical axis (blue) are steps of constant ratio on the horizontal axis
      (orange): tight at the bottom, wide at the top.</div>
  </div>
</template>
