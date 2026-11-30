<script setup lang="ts">
// The written score as a grid: each line or space of the staff is one element of M_7
// (the seven plain names), from C (q = 4) to the next C. Press a note to hear it.
import { ref } from 'vue'
import { audio, tone } from '../lib/grid'

const names = ['C', 'D', 'E', 'F', 'G', 'A', 'B', 'C']
const steps = [0, 2, 4, 5, 7, 9, 11, 12]
const W = 640, H = 190, PL = 70, GAP = 14, YE = 112 // YE: bottom line of the staff (E, r = 4)
const x = (m: number) => PL + 40 + m * 64
const y = (m: number) => YE - (m - 2) * (GAP / 2) // one name = half a gap
const lines = [0, 1, 2, 3, 4].map((l) => YE - l * GAP)
const on = ref(-1)
function play(m: number) {
  on.value = m
  tone(audio().currentTime + 0.01, 60 + steps[m], 0.7, 0.2)
  setTimeout(() => (on.value = -1), 400)
}
</script>

<template>
  <div class="lg-widget">
    <svg :viewBox="`0 0 ${W} ${H}`" width="100%">
      <line v-for="yl in lines" :key="yl" :x1="PL" :y1="yl" :x2="W - 20" :y2="yl" stroke="var(--vp-c-text-2)" stroke-width="1.2" />
      <text :x="PL - 10" :y="YE - 2 * GAP + 4" font-size="12" text-anchor="end" fill="var(--vp-c-text-2)">staff</text>
      <g v-for="(nm, m) in names" :key="m" style="cursor:pointer" @click="play(m)">
        <line v-if="m === 0" :x1="x(m) - 16" :y1="y(m)" :x2="x(m) + 16" :y2="y(m)" stroke="var(--vp-c-text-2)" stroke-width="1.2" />
        <ellipse :cx="x(m)" :cy="y(m)" rx="9" ry="6.5" :transform="`rotate(-20 ${x(m)} ${y(m)})`"
          :fill="on === m ? 'var(--lg-latent)' : 'var(--lg-onset)'" />
        <text :x="x(m)" :y="H - 34" font-size="14" font-weight="700" text-anchor="middle" fill="var(--vp-c-text-1)">{{ steps[m] }}</text>
        <text :x="x(m)" :y="H - 14" font-size="12" text-anchor="middle" fill="var(--vp-c-text-2)">{{ nm }}</text>
        <rect :x="x(m) - 28" y="20" width="56" :height="H - 24" fill="transparent" />
      </g>
      <text :x="PL - 10" :y="H - 34" font-size="12" text-anchor="end" fill="var(--vp-c-text-2)">step r</text>
      <text :x="PL - 10" :y="H - 14" font-size="12" text-anchor="end" fill="var(--vp-c-text-2)">name</text>
    </svg>
    <div class="caption">The written score. Going up by one line or one space is going to the next plain name, not to
      the next step: the steps 4 → 5 and 11 → 12 look like the others. Press a note to hear it.</div>
  </div>
</template>
