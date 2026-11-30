<script setup lang="ts">
// One real value u on a line, the nearest integer P(u), and the error ε = u − P(u).
import { ref } from 'vue'

const u = ref(1.3)
const P = (v: number) => Math.floor(v + 0.5)
const X0 = -2, X1 = 4
const W = 620, H = 130, PL = 24, PR = 24, Y = 78
const sx = (v: number) => PL + ((v - X0) / (X1 - X0)) * (W - PL - PR)
const ints = Array.from({ length: X1 - X0 + 1 }, (_, n) => X0 + n)
const fmt = (v: number) => (v >= 0 ? '+' : '−') + Math.abs(v).toFixed(2)
</script>

<template>
  <div class="lg-widget">
    <div class="controls">
      <label><i>u</i> <input type="range" :min="X0" :max="X1" step="0.01" v-model.number="u" style="width:260px" /> {{ u.toFixed(2) }}</label>
      <span class="readout">P(u) = {{ P(u) }}   ·   ε = u − P(u) = {{ fmt(u - P(u)) }}</span>
    </div>
    <svg :viewBox="`0 0 ${W} ${H}`" width="100%">
      <!-- the lattice -->
      <line :x1="sx(X0) - 12" :y1="Y" :x2="sx(X1) + 12" :y2="Y" stroke="var(--lg-grid)" stroke-width="1.5" />
      <g v-for="z in ints" :key="z">
        <line :x1="sx(z)" :y1="Y - 7" :x2="sx(z)" :y2="Y + 7" stroke="var(--vp-c-text-2)" stroke-width="1.5" />
        <text :x="sx(z)" :y="Y + 28" font-size="15" text-anchor="middle"
          :fill="z === P(u) ? 'var(--lg-onset)' : 'var(--vp-c-text-2)'" :font-weight="z === P(u) ? 700 : 400">{{ z }}</text>
      </g>
      <!-- the error: segment between u and P(u) -->
      <line :x1="sx(u)" :y1="Y" :x2="sx(P(u))" :y2="Y" stroke="var(--lg-latent)" stroke-width="5" stroke-opacity="0.55" />
      <text v-if="Math.abs(u - P(u)) > 0.04" :x="(sx(u) + sx(P(u))) / 2" :y="Y - 12" font-size="15" font-style="italic"
        text-anchor="middle" fill="var(--lg-latent)">ε</text>
      <!-- the nearest integer and the value -->
      <circle :cx="sx(P(u))" :cy="Y" r="8" fill="var(--lg-onset)" />
      <circle :cx="sx(u)" :cy="Y" r="5.5" fill="var(--lg-latent)" />
      <text :x="sx(u)" :y="Y - 34" font-size="15" font-style="italic" text-anchor="middle" fill="var(--lg-latent)">u</text>
      <line :x1="sx(u)" :y1="Y - 28" :x2="sx(u)" :y2="Y - 8" stroke="var(--lg-latent)" stroke-width="1" />
    </svg>
    <div class="caption">Orange: the value u. Blue: the nearest integer P(u). The thick segment between them is the
      error ε.</div>
  </div>
</template>
