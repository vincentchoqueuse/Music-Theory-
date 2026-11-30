<script setup lang="ts">
// Two sinusoids of frequencies f and g = ρ f, and their sum. If ρ = p/q the sum is periodic,
// with period q periods of the first one (p periods of the second).
import { computed, ref } from 'vue'

const choices = [
  { label: '2', p: 2, q: 1 },
  { label: '3/2', p: 3, q: 2 },
  { label: '4/3', p: 4, q: 3 },
  { label: '5/4', p: 5, q: 4 },
  { label: '√2', p: Math.SQRT2, q: 0 },
]
const sel = ref(1)
const c = computed(() => choices[sel.value])
const rho = computed(() => (c.value.q ? c.value.p / c.value.q : c.value.p))
const T = 8 // time axis, in periods of the first sinusoid
const W = 640, PL = 64, PR = 12, RH = 62, PT = 10
const H = PT + 3 * RH + 34
const sx = (t: number) => PL + (t / T) * (W - PL - PR)
const mid = (k: number) => PT + k * RH + RH / 2
const path = (k: number, fn: (t: number) => number, amp: number) => {
  let d = ''
  for (let m = 0; m <= 640; m++) {
    const t = (T * m) / 640
    d += `${m ? 'L' : 'M'}${sx(t).toFixed(1)},${(mid(k) - amp * fn(t)).toFixed(1)} `
  }
  return d
}
const s1 = (t: number) => Math.cos(2 * Math.PI * t)
const s2 = (t: number) => Math.cos(2 * Math.PI * rho.value * t)
const paths = computed(() => [path(0, s1, 22), path(1, s2, 22), path(2, (t) => s1(t) + s2(t), 13)])
const periods = computed(() => (c.value.q ? Array.from({ length: Math.floor(T / c.value.q) + 1 }, (_, m) => m * c.value.q) : []))
</script>

<template>
  <div class="lg-widget">
    <div class="controls">
      <span>ratio ρ = g / f</span>
      <button v-for="(ch, k) in choices" :key="ch.label" :class="{ active: k === sel }" @click="sel = k">{{ ch.label }}</button>
      <span class="readout" v-if="c.q">the sum repeats every {{ c.q }} period{{ c.q > 1 ? 's' : '' }} of the first sinusoid</span>
      <span class="readout" v-else>the sum never repeats</span>
    </div>
    <svg :viewBox="`0 0 ${W} ${H}`" width="100%">
      <rect v-for="(t, m) in periods.slice(0, -1)" :key="'p' + t" v-show="m % 2 === 0" :x="sx(t)" :y="PT" :width="sx(c.q) - sx(0)" :height="3 * RH"
        fill="var(--lg-onset)" fill-opacity="0.07" />
      <line v-for="t in periods" :key="'l' + t" :x1="sx(t)" :y1="PT" :x2="sx(t)" :y2="PT + 3 * RH" stroke="var(--lg-onset)" stroke-width="1.5" />
      <g v-for="(lab, k) in ['f', 'g = ρ f', 'sum']" :key="lab">
        <line :x1="PL" :y1="mid(k)" :x2="W - PR" :y2="mid(k)" stroke="var(--vp-c-divider)" />
        <text :x="PL - 10" :y="mid(k) + 4" font-size="13" font-style="italic" text-anchor="end" fill="var(--vp-c-text-2)">{{ lab }}</text>
        <path :d="paths[k]" fill="none" :stroke="k === 2 ? 'var(--vp-c-text-1)' : 'var(--lg-latent)'" :stroke-width="k === 2 ? 2 : 1.6" />
      </g>
      <g v-for="t in T + 1" :key="'t' + t">
        <text :x="sx(t - 1)" :y="H - 16" font-size="12" text-anchor="middle" fill="var(--vp-c-text-3)">{{ t - 1 }}</text>
      </g>
      <text :x="W - PR" :y="H - 1" font-size="12" text-anchor="end" fill="var(--vp-c-text-3)">time, in periods of the first sinusoid</text>
    </svg>
    <div class="caption">Two sinusoids and their sum. Blue lines: the instants where both start again together. The
      simpler the ratio, the sooner this happens.</div>
  </div>
</template>

<style scoped>
button { margin: 0 3px; padding: 2px 10px; border: 1px solid var(--vp-c-divider); border-radius: 6px; font-size: 13px; }
button.active { border-color: var(--lg-onset); color: var(--lg-onset); font-weight: 700; }
</style>
