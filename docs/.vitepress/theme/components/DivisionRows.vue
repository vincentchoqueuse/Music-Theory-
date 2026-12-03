<script setup lang="ts">
// Division with remainder, n = qN + r: the positions 0..63 are laid in rows of N. The row of n is
// its quotient q (number of full periods before it), its column is its remainder r.
import { computed, ref } from 'vue'

const N = ref(16)
const n = ref(37)
const MAX = 63
const q = computed(() => Math.floor(n.value / N.value))
const r = computed(() => n.value - q.value * N.value)
const rows = computed(() => Math.ceil((MAX + 1) / N.value))
const W = 640, PL = 64, PR = 8, PT = 30, RH = 30
const cw = computed(() => (W - PL - PR) / N.value)
const H = computed(() => PT + rows.value * RH + 8)
const cells = computed(() => Array.from({ length: MAX + 1 }, (_, m) => {
  const qq = Math.floor(m / N.value), rr = m % N.value
  return { m, x: PL + rr * cw.value, y: PT + qq * RH, state: m === n.value ? 'here' : qq < q.value ? 'full' : m < n.value ? 'rest' : 'none' }
}))
const FILL = { here: 'var(--lg-latent)', full: 'var(--lg-onset)', rest: 'var(--lg-onset)', none: 'transparent' }
const OPAC = { here: 1, full: 0.22, rest: 0.5, none: 1 }
</script>

<template>
  <div class="lg-widget">
    <div class="controls">
      <label><i>n</i> <input type="range" min="0" :max="MAX" step="1" v-model.number="n" style="width:200px" /> {{ n }}</label>
      <button v-for="k in [12, 16]" :key="k" :class="{ active: N === k }" @click="N = k"><i>N</i> = {{ k }}</button>
    </div>
    <svg :viewBox="`0 0 ${W} ${H}`" width="100%">
      <text :x="PL - 10" :y="PT - 10" font-size="12" text-anchor="end" fill="var(--vp-c-text-2)">r =</text>
      <text v-for="c in N" :key="'c' + c" :x="PL + (c - 0.5) * cw" :y="PT - 10" font-size="12" text-anchor="middle"
        :font-weight="c - 1 === r ? 700 : 400" :fill="c - 1 === r ? 'var(--lg-latent)' : 'var(--vp-c-text-2)'">{{ c - 1 }}</text>
      <text v-for="l in rows" :key="'r' + l" :x="PL - 10" :y="PT + (l - 0.5) * RH + 4" font-size="12" text-anchor="end"
        :font-weight="l - 1 === q ? 700 : 400" :fill="l - 1 === q ? 'var(--lg-latent)' : 'var(--vp-c-text-2)'">q = {{ l - 1 }}</text>
      <g v-for="c in cells" :key="c.m" style="cursor:pointer" @click="n = c.m">
        <rect :x="c.x + 2" :y="c.y + 2" :width="cw - 4" :height="RH - 4" rx="4" :fill="FILL[c.state]" :fill-opacity="OPAC[c.state]"
          stroke="var(--lg-grid)" />
        <text :x="c.x + cw / 2" :y="c.y + RH / 2 + 4" font-size="11" text-anchor="middle"
          :fill="c.state === 'here' ? '#fff' : 'var(--vp-c-text-2)'" :font-weight="c.state === 'here' ? 700 : 400">{{ c.m }}</text>
      </g>
    </svg>
    <div class="readout">{{ n }} = {{ q }} × {{ N }} + {{ r }} &nbsp;·&nbsp; q = {{ q }}, r = {{ r }}</div>
    <div class="caption">The positions written in rows of N. The row of n is its quotient q, the number of full rows before it;
      its column is its remainder r. Move n or click a position.</div>
  </div>
</template>
