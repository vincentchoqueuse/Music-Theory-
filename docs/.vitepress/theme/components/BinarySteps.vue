<script setup lang="ts">
// The 16 steps of a cycle written in base 2. The weight of a step is the number of zeros at the
// end of its binary writing (4 for step 0): latentgrid.pattern.metric_weights(16) + 4.
const N = 16
const steps = Array.from({ length: N }, (_, r) => {
  const bits = r.toString(2).padStart(4, '0')
  const tz = r === 0 ? 4 : bits.length - bits.replace(/0+$/, '').length
  const beat = Math.floor(r / 4) + 1
  const said = ['' + beat, 'e', 'and', 'a'][r % 4]
  return { r, bits: bits.split(''), tz, said }
})
const W = 640, PL = 86, PR = 8
const cw = (W - PL - PR) / N
const cx = (r: number) => PL + (r + 0.5) * cw
const Y0 = 132, LV = 24 // baseline of the bars, height of one level
const YB = 160, YR = 184, YS = 206
</script>

<template>
  <div class="lg-widget">
    <svg :viewBox="`0 0 ${W} 222`" width="100%">
      <!-- the four beats -->
      <rect v-for="b in 4" :key="'b' + b" v-show="b % 2 === 0" :x="PL + (b - 1) * 4 * cw" y="8" :width="4 * cw" height="206"
        fill="var(--vp-c-text-3)" fill-opacity="0.07" />
      <!-- row labels -->
      <text :x="PL - 10" :y="Y0 - 44" font-size="12" text-anchor="end" fill="var(--lg-onset)">weight</text>
      <text :x="PL - 10" :y="YB + 4" font-size="12" text-anchor="end" fill="var(--vp-c-text-2)">r in base 2</text>
      <text :x="PL - 10" :y="YR + 4" font-size="12" text-anchor="end" fill="var(--vp-c-text-2)">r</text>
      <text :x="PL - 10" :y="YS + 4" font-size="12" text-anchor="end" fill="var(--vp-c-text-2)">said</text>
      <line :x1="PL" :y1="Y0" :x2="W - PR" :y2="Y0" stroke="var(--lg-grid)" />
      <g v-for="s in steps" :key="s.r">
        <!-- weight = number of trailing zeros -->
        <rect :x="cx(s.r) - cw / 2 + 5" :y="Y0 - Math.max(0.08, s.tz) * LV" :width="cw - 10" :height="Math.max(0.08, s.tz) * LV" rx="3" fill="var(--lg-onset)" />
        <text :x="cx(s.r)" :y="Y0 - s.tz * LV - 6" font-size="12" font-weight="700" text-anchor="middle" fill="var(--lg-onset)">{{ s.tz }}</text>
        <!-- binary digits: trailing zeros highlighted -->
        <text :x="cx(s.r)" :y="YB + 4" font-size="12" text-anchor="middle" font-family="var(--vp-font-family-mono)">
          <tspan v-for="(d, i) in s.bits" :key="i" :fill="i >= 4 - s.tz ? 'var(--lg-onset)' : 'var(--vp-c-text-3)'"
            :font-weight="i >= 4 - s.tz ? 700 : 400">{{ d }}</tspan>
        </text>
        <text :x="cx(s.r)" :y="YR + 4" font-size="12" text-anchor="middle" fill="var(--vp-c-text-1)">{{ s.r }}</text>
        <text :x="cx(s.r)" :y="YS + 4" font-size="11" text-anchor="middle" fill="var(--vp-c-text-2)">{{ s.said }}</text>
      </g>
    </svg>
    <div class="caption">Each of the 16 steps written with four binary digits. The weight of a step (blue bar) is the
      number of zeros that end its writing. Last row: how musicians say the step when they count.</div>
  </div>
</template>
