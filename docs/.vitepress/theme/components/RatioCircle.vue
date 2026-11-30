<script setup lang="ts">
// The ratio 3/2 applied n times, folded into one doubling: position n·log2(3/2) mod 1 turn.
// After 12 applications the point comes back 0.235 step (of a 12-step grid) past the start.
const ALPHA = Math.log2(3 / 2)
const W = 420, H = 380, CX = 210, CY = 190, R = 130
const ang = (turn: number) => 2 * Math.PI * turn - Math.PI / 2
const at = (turn: number, r: number) => ({ x: CX + r * Math.cos(ang(turn)), y: CY + r * Math.sin(ang(turn)) })
const pts = Array.from({ length: 13 }, (_, n) => {
  const turn = (n * ALPHA) % 1
  return { n, turn, p: at(turn, R), lab: at(turn + (n === 12 ? 0.028 : n === 0 ? -0.022 : 0), R - 26) }
})
const ticks = Array.from({ length: 12 }, (_, r) => ({ r, a: at(r / 12, R - 7), b: at(r / 12, R + 7), t: at(r / 12, R + 24) }))
const gap = (12 * ALPHA - 7) * 12
</script>

<template>
  <div class="lg-widget">
    <svg :viewBox="`0 0 ${W} ${H}`" width="100%" style="max-width:460px;display:block;margin:0 auto">
      <circle :cx="CX" :cy="CY" :r="R" fill="none" stroke="var(--lg-grid)" stroke-width="1.5" />
      <g v-for="t in ticks" :key="'t' + t.r">
        <line :x1="t.a.x" :y1="t.a.y" :x2="t.b.x" :y2="t.b.y" stroke="var(--vp-c-text-3)" stroke-width="1.5" />
        <text :x="t.t.x" :y="t.t.y + 4" font-size="12" text-anchor="middle" fill="var(--vp-c-text-3)">{{ t.r }}</text>
      </g>
      <g v-for="p in pts" :key="p.n">
        <circle :cx="p.p.x" :cy="p.p.y" :r="p.n === 12 ? 7 : 5.5" :fill="p.n === 12 ? 'var(--lg-onset)' : 'var(--lg-latent)'" />
        <text :x="p.lab.x" :y="p.lab.y + 5" font-size="14" font-weight="700" text-anchor="middle"
          :fill="p.n === 12 ? 'var(--lg-onset)' : 'var(--lg-latent)'">{{ p.n }}</text>
      </g>
      <text :x="CX" :y="CY - 4" font-size="13" text-anchor="middle" fill="var(--vp-c-text-2)">gap after 12 ratios:</text>
      <text :x="CX" :y="CY + 16" font-size="15" font-weight="700" text-anchor="middle" fill="var(--lg-onset)">{{ gap.toFixed(3) }} step</text>
    </svg>
    <div class="caption">One turn is one doubling of the frequency. Orange point n: the ratio 3/2 applied n times.
      Grey marks: 12 equal steps. The twelve points fall close to the twelve marks, and the 12th application (blue)
      comes back just past the start.</div>
  </div>
</template>
