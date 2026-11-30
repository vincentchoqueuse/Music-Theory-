<script setup lang="ts">
// |eps_N| for the ratio 3/2 on a grid of N equal steps per doubling:
// eps_N = N log2(3/2) - P(N log2(3/2)). Records (smaller than every smaller N) are highlighted.
const ALPHA = Math.log2(3 / 2)
const NMAX = 53
const P = (v: number) => Math.floor(v + 0.5)
let best = 1
const bars = Array.from({ length: NMAX }, (_, i) => {
  const N = i + 1
  const e = Math.abs(N * ALPHA - P(N * ALPHA))
  const record = e < best
  if (record) best = e
  return { N, e, record }
})
const W = 600, H = 250, PL = 46, PR = 12, PT = 28, PB = 34
const bw = (W - PL - PR) / NMAX
const sx = (N: number) => PL + (N - 1) * bw
const sy = (e: number) => PT + (1 - e / 0.5) * (H - PT - PB)
const labelled = [5, 12, 41, 53]
</script>

<template>
  <div class="lg-widget">
    <svg :viewBox="`0 0 ${W} ${H}`" width="100%">
      <text :x="PL" y="16" font-size="14" font-weight="700" fill="var(--vp-c-text-2)">error |ε| of the ratio 3/2, in steps, against N</text>
      <g v-for="v in [0, 0.25, 0.5]" :key="'y' + v">
        <line :x1="PL" :y1="sy(v)" :x2="W - PR" :y2="sy(v)" stroke="var(--vp-c-divider)" :stroke-dasharray="v ? '3 4' : ''" />
        <text :x="PL - 8" :y="sy(v) + 4" font-size="12" text-anchor="end" fill="var(--vp-c-text-3)">{{ v === 0.5 ? '½' : v === 0.25 ? '¼' : '0' }}</text>
      </g>
      <g v-for="b in bars" :key="b.N">
        <rect :x="sx(b.N) + 1.5" :y="sy(b.e)" :width="bw - 3" :height="Math.max(1.5, sy(0) - sy(b.e))" rx="1.5"
          :fill="b.record ? 'var(--lg-onset)' : 'var(--lg-grid)'" :fill-opacity="b.record ? 1 : 0.45" />
        <text v-if="labelled.includes(b.N)" :x="sx(b.N) + bw / 2" :y="sy(b.e) - 8" font-size="13" font-weight="700" text-anchor="middle" fill="var(--lg-onset)">{{ b.e.toFixed(3) }}</text>
        <text v-if="b.record || [20, 30].includes(b.N)" :x="sx(b.N) + bw / 2" :y="H - PB + 18" font-size="12" text-anchor="middle"
          :font-weight="b.record ? 700 : 400" :fill="b.record ? 'var(--lg-onset)' : 'var(--vp-c-text-3)'">{{ b.N }}</text>
      </g>
      <text :x="W - PR" :y="H - 2" font-size="12" font-style="italic" text-anchor="end" fill="var(--vp-c-text-2)">N</text>
    </svg>
    <div class="caption">Blue: the grids that beat every smaller one, N = 1, 2, 5, 12, 41, 53. With 12 steps the ratio 3/2
      misses its grid point by 0.020 step only.</div>
  </div>
</template>
