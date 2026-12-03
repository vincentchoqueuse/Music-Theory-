<script setup lang="ts">
// Chapter 6, steps 2 and 3: a bank of oscillators has listened to a rhythm; what does it expect at each
// step of the next cycle, and what does the gate at 1/2 let through?
import { computed, ref } from 'vue'
import { audio, click } from '../lib/grid'
import { RHYTHMS, fewest, holds, parse, simulate } from '../lib/oscillators'

const N = 16
const pattern = ref(parse(RHYTHMS[3][1]))
const on = ref([true, false, false, false, false, true, false, false, false])
const ks = computed(() => on.value.flatMap((v, k) => (v ? [k] : [])))
const drive = computed(() => simulate(pattern.value, ks.value, 12, 1).u.slice(11 * N, 12 * N)) // expectation, after a long listening
const played = computed(() => simulate(pattern.value, ks.value, 4, 8).x.slice(-N)) // last cycle alone
const ok = computed(() => holds(pattern.value, ks.value))
const few = computed(() => fewest(pattern.value))
const str = (p: number[]) => p.map((v) => (v ? 'x' : '.')).join('')

const X0 = 60, X1 = 690, BASE = 200, UNIT = 110
const cw = (X1 - X0) / N
const y = (v: number) => BASE - v * UNIT
function setKs(set: number[]) { on.value = on.value.map((_, k) => set.includes(k)) }
function listen(p: number[]) {
  const t0 = audio().currentTime + 0.05
  for (let c = 0; c < 2; c++) for (let q = 0; q < N; q++) {
    if (p[q]) click(t0 + (c * N + q) * 0.125, 1100, 0.3)
    if (q % 4 === 0) click(t0 + (c * N + q) * 0.125, 220, 0.12, 0.08)
  }
}
</script>

<template>
  <div class="lg-widget">
    <div class="controls">
      <button v-for="r in RHYTHMS" :key="r[0]" :class="{ active: str(pattern) === r[1] }" @click="pattern = parse(r[1])">{{ r[0] }}</button>
    </div>
    <div class="controls">
      <span>oscillators k =</span>
      <button v-for="(v, k) in on" :key="k" :class="{ active: v }" @click="on[k] = !on[k]">{{ k }}</button>
      <button @click="setKs([0, 1, 2, 3, 4, 5, 6, 7, 8])">all</button>
      <button @click="few && setKs(few)">fewest</button>
      <button @click="listen(pattern)">▶ rhythm</button>
      <button @click="listen(played)">▶ machine</button>
    </div>
    <svg viewBox="0 0 700 330" width="100%">
      <line :x1="X0" :y1="y(0)" :x2="X1" :y2="y(0)" stroke="var(--lg-grid)" />
      <line :x1="X0" :y1="y(0.5)" :x2="X1" :y2="y(0.5)" stroke="var(--vp-c-text-1)" stroke-dasharray="4 4" />
      <text :x="X0 - 8" :y="y(0.5) + 4" font-size="11" text-anchor="end" fill="var(--vp-c-text-2)">1/2</text>
      <text :x="X0 - 8" :y="y(0) + 4" font-size="11" text-anchor="end" fill="var(--vp-c-text-2)">0</text>
      <text :x="X0 - 8" :y="y(1) + 4" font-size="11" text-anchor="end" fill="var(--vp-c-text-2)">1</text>
      <line :x1="X0" :y1="y(1)" :x2="X1" :y2="y(1)" stroke="var(--lg-grid)" stroke-opacity="0.3" />
      <g v-for="(v, q) in drive" :key="q">
        <rect :x="X0 + q * cw + 5" :y="v >= 0 ? y(Math.min(v, 1.6)) : y(0)" :width="cw - 10" :height="Math.abs(Math.max(Math.min(v, 1.6), -0.6)) * UNIT" rx="3"
          :fill="v >= 0.5 ? 'var(--lg-latent)' : 'var(--lg-grid)'" :fill-opacity="v >= 0.5 ? 0.9 : 0.5" />
        <!-- the rhythm, editable -->
        <rect :x="X0 + q * cw + 3" y="262" :width="cw - 6" height="22" rx="4" style="cursor: pointer"
          :fill="pattern[q] ? 'var(--lg-onset)' : 'var(--vp-c-bg)'" stroke="var(--vp-c-divider)" @click="pattern[q] = pattern[q] ? 0 : 1" />
        <rect :x="X0 + q * cw + 3" y="294" :width="cw - 6" height="22" rx="4"
          :fill="played[q] ? 'var(--lg-latent)' : 'var(--vp-c-bg)'" stroke="var(--vp-c-divider)" />
        <text :x="X0 + (q + 0.5) * cw" y="250" font-size="11" text-anchor="middle" fill="var(--vp-c-text-3)">{{ q }}</text>
      </g>
      <text :x="X0 - 8" y="278" font-size="11" text-anchor="end" fill="var(--vp-c-text-2)">heard</text>
      <text :x="X0 - 8" y="310" font-size="11" text-anchor="end" fill="var(--vp-c-text-2)">plays</text>
      <text :x="X0" y="18" font-size="13" fill="var(--vp-c-text-2)">x̂[n]: what the {{ ks.length }} oscillator{{ ks.length > 1 ? 's' : '' }} expect at each step</text>
    </svg>
    <div class="readout">
      <div>heard <span class="pattern">{{ str(pattern) }}</span></div>
      <div>plays <span class="pattern">{{ str(played) }}</span>  {{ ok ? 'held: the machine plays the rhythm' : 'not held: the machine plays something else' }}</div>
      <div>fewest oscillators for this rhythm: {{ few ? 'k = ' + few.join(', ') : 'none' }}</div>
    </div>
    <div class="caption">Bars: the expectation x̂[n] of the chosen oscillators after they have listened to the rhythm for a
      long time; orange where it reaches the level 1/2. Row "heard": the rhythm (click a step to change it). Row
      "plays": the last cycle of the machine after 8 cycles alone.</div>
  </div>
</template>
