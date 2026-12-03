<script setup lang="ts">
// Classic rhythms on the circle of N steps, after Toussaint (2005, 2013). Each one is compared with
// the nearest even set M_K (rings). Patterns, nearest sets and numbers of moved events come from
// the library: latentgrid.pattern.nearest_maximally_even.
import { computed, ref } from 'vue'
import { audio, click } from '../lib/grid'

// name, rhythm, nearest even set, number of one-step moves between them
const RHYTHMS: [string, string, string, number][] = [
  ['bossa nova', 'x..x..x...x..x..', 'x..x..x...x..x..', 0],
  ['son clave', 'x..x..x...x.x...', 'x..x..x...x..x..', 1],
  ['rumba clave', 'x..x...x..x.x...', 'x..x...x..x..x..', 1],
  ['gahu', 'x..x..x...x...x.', 'x..x..x...x..x..', 1],
  ['shiko', 'x...x.x...x.x...', 'x..x..x...x..x..', 2],
  ['soukous', 'x..x..x...xx....', 'x..x..x...x..x..', 2],
  ['tresillo', 'x..x..x.', 'x..x..x.', 0],
  ['cinquillo', 'x.xx.xx.', 'x.xx.xx.', 0],
  ['bembé', 'x.x.xx.x.x.x', 'x.x.xx.x.x.x', 0],
]
const sel = ref(0)
const now = ref(-1) // step being played
const cur = computed(() => {
  const [name, pat, even, moves] = RHYTHMS[sel.value]
  return { name, pat, even, moves, N: pat.length, K: [...pat].filter((c) => c === 'x').length }
})
const W = 640, H = 380, CX = 320, CY = 190, R = 118
const at = (r: number, rad: number) => {
  const a = (2 * Math.PI * r) / cur.value.N - Math.PI / 2
  return { x: CX + rad * Math.cos(a), y: CY + rad * Math.sin(a) }
}
const steps = computed(() => [...cur.value.pat].map((c, r) => ({
  r, on: c === 'x', even: cur.value.even[r] === 'x', p: at(r, R), l: at(r, R + 22),
})))
const polygon = computed(() => steps.value.filter((s) => s.on).map((s) => `${s.p.x},${s.p.y}`).join(' '))

let timers: number[] = []
function listen() {
  timers.forEach(clearTimeout); timers = []
  const { N, pat } = cur.value
  const dt = 2 / N // one cycle lasts 2 seconds
  const t0 = audio().currentTime + 0.05
  for (let c = 0; c < 2; c++) for (let r = 0; r < N; r++) {
    const t = t0 + (c * N + r) * dt
    if (pat[r] === 'x') click(t, 1100, 0.3)
    if (r % (N / 4) === 0) click(t, 220, 0.12, 0.08) // the four beats (N = 12: every 3 steps)
    timers.push(window.setTimeout(() => (now.value = r), 50 + (c * N + r) * dt * 1000))
  }
  timers.push(window.setTimeout(() => (now.value = -1), 50 + 2 * N * dt * 1000))
}
</script>

<template>
  <div class="lg-widget">
    <div class="controls">
      <button v-for="(rh, c) in RHYTHMS" :key="rh[0]" :class="{ active: sel === c }" @click="sel = c">{{ rh[0] }}</button>
      <button @click="listen">▶ listen</button>
    </div>
    <svg :viewBox="`0 0 ${W} ${H}`" width="100%">
      <circle :cx="CX" :cy="CY" :r="R" fill="none" stroke="var(--lg-grid)" stroke-width="1.5" />
      <polygon :points="polygon" fill="var(--lg-onset)" fill-opacity="0.08" stroke="var(--lg-onset)" stroke-width="1.5" />
      <g v-for="s in steps" :key="s.r">
        <circle v-if="s.even" :cx="s.p.x" :cy="s.p.y" r="12" fill="none" stroke="var(--lg-latent)" stroke-width="2" />
        <circle :cx="s.p.x" :cy="s.p.y" :r="s.on ? (s.r === now ? 9 : 6.5) : 3" :fill="s.on ? 'var(--lg-onset)' : 'var(--lg-grid)'" />
        <text :x="s.l.x" :y="s.l.y + 4" font-size="12" text-anchor="middle"
          :font-weight="s.on ? 700 : 400" :fill="s.on ? 'var(--vp-c-text-1)' : 'var(--vp-c-text-3)'">{{ s.r }}</text>
      </g>
      <text :x="CX" :y="CY - 14" font-size="13" text-anchor="middle" fill="var(--vp-c-text-2)">K = {{ cur.K }}, N = {{ cur.N }}</text>
      <text :x="CX" :y="CY + 10" font-size="16" font-weight="700" text-anchor="middle"
        :fill="cur.moves ? 'var(--lg-onset)' : 'var(--lg-latent)'">{{ cur.moves ? cur.moves + (cur.moves > 1 ? ' steps moved' : ' step moved') : 'even set' }}</text>
    </svg>
    <div class="readout">{{ cur.pat }}</div>
    <div class="caption">Blue dots: the events of the rhythm. Orange rings: the nearest even set of K points among N (chapter 2).
      When every dot sits in a ring, the rhythm is an even set; otherwise the centre counts the steps needed to bring the
      events back into the rings. Two cycles are played; the low tick marks the four beats.</div>
  </div>
</template>
