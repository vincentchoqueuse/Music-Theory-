<script setup lang="ts">
// Charts of the McGill Billboard study (data computed by scripts/billboard_study.py).
import { computed } from 'vue'
import data from '../data/billboard.json'

const props = withDefaults(defineProps<{ chart: 'steps' | 'decades' | 'outer' }>(), { chart: 'steps' })
const d = data as any
const STEPS = ['-3', '-2', '-1', '1', '2', '3']
// first line: the mathematical step; second line: its traditional reading (root motion)
const LABEL: Record<string, string> = {
  '-3': 'Δc = −3|root: second down', '-2': 'Δc = −2|root: fifth up', '-1': 'Δc = −1|root: third up',
  '1': 'Δc = +1|root: third down', '2': 'Δc = +2|root: fifth down', '3': 'Δc = +3|root: second up',
}
const total = computed(() => STEPS.reduce((a, k) => a + (d.steps_all[k] ?? 0), 0))
const share = (k: string) => (d.steps_all[k] ?? 0) / total.value

const decades = computed(() => Object.keys(d.steps_by_decade))
function famShare(dec: string, fam: number) {
  const c = d.steps_by_decade[dec]
  const tot = STEPS.reduce((a, k) => a + (c[k] ?? 0), 0)
  return ((c[String(fam)] ?? 0) + (c[String(-fam)] ?? 0)) / tot
}
function sideShare(dec: string, side: 'flat' | 'sharp') {
  const c = d.shift_by_decade[dec]
  const tot = Object.values(c).reduce((a: number, b: any) => a + b, 0) as number
  const keys = side === 'flat' ? ['-1', '-2', '-3'] : ['1', '2', '3']
  return keys.reduce((a, k) => a + (c[k] ?? 0), 0) / tot
}

const W = 560, H = 240, PL = 50, PR = 16, PT = 34, PB = 40
const COL = { 1: '#3aa776', 2: 'var(--lg-onset)', 3: 'var(--lg-latent)' } as Record<number, string>
const FAMNAME = { 1: '|Δc| = 1', 2: '|Δc| = 2', 3: '|Δc| = 3' } as Record<number, string>
const xDec = (i: number) => PL + (i / Math.max(1, decades.value.length - 1)) * (W - PL - PR)
const yShare = (v: number, max = 0.7) => PT + (1 - v / max) * (H - PT - PB)
function line(fn: (dec: string) => number, max: number) {
  return decades.value.map((dec, i) => `${i ? 'L' : 'M'}${xDec(i)},${yShare(fn(dec), max)}`).join('')
}
</script>

<template>
  <div class="lg-widget">
    <!-- 1. step distribution -->
    <svg v-if="chart === 'steps'" :viewBox="`0 0 ${W} ${H}`" :width="W" :height="H">
      <text :x="W / 2" y="12" font-size="12" text-anchor="middle" fill="var(--vp-c-text-2)">
        {{ total.toLocaleString('en') }} chord changes on the latent circle ({{ d.songs }} songs, 1958–1991)</text>
      <g v-for="(k, i) in STEPS" :key="k">
        <rect :x="PL + i * ((W - PL - PR) / 6) + 8" :width="(W - PL - PR) / 6 - 16" :y="yShare(share(k), 0.35)"
          :height="H - PB - yShare(share(k), 0.35)" :fill="COL[Math.abs(+k)]" :fill-opacity="+k > 0 ? 1 : 0.55" />
        <text :x="PL + (i + 0.5) * ((W - PL - PR) / 6)" :y="yShare(share(k), 0.35) - 4" font-size="11" text-anchor="middle"
          fill="var(--vp-c-text-1)">{{ (100 * share(k)).toFixed(1) }} %</text>
        <text :x="PL + (i + 0.5) * ((W - PL - PR) / 6)" :y="H - PB + 15" font-size="11" text-anchor="middle" fill="var(--vp-c-text-2)">{{ LABEL[k].split('|')[0] }}</text>
        <text :x="PL + (i + 0.5) * ((W - PL - PR) / 6)" :y="H - PB + 29" font-size="10" text-anchor="middle" fill="var(--vp-c-text-3)">{{ LABEL[k].split('|')[1] }}</text>
      </g>
      <line :x1="PL" :y1="H - PB" :x2="W - PR" :y2="H - PB" stroke="var(--lg-grid)" />
    </svg>

    <!-- 2. families by decade -->
    <svg v-else-if="chart === 'decades'" :viewBox="`0 0 ${W} ${H}`" :width="W" :height="H">
      <text :x="W / 2" y="12" font-size="12" text-anchor="middle" fill="var(--vp-c-text-2)">share of each step size |Δc|, by decade</text>
      <g v-for="v in [0, 0.2, 0.4, 0.6]" :key="v">
        <line :x1="PL" :y1="yShare(v, 0.9)" :x2="W - PR" :y2="yShare(v, 0.9)" stroke="var(--vp-c-divider)" stroke-width="0.6" />
        <text :x="PL - 6" :y="yShare(v, 0.9) + 4" font-size="10" text-anchor="end" fill="var(--vp-c-text-3)">{{ v * 100 }} %</text>
      </g>
      <g v-for="fam in [2, 3, 1]" :key="fam">
        <path :d="line((dec) => famShare(dec, fam), 0.9)" fill="none" :stroke="COL[fam]" stroke-width="2.5" />
        <circle v-for="(dec, i) in decades" :key="dec" :cx="xDec(i)" :cy="yShare(famShare(dec, fam), 0.9)" r="3.5" :fill="COL[fam]" />
        <text :x="W - PR" :y="yShare(famShare(decades[decades.length - 1], fam), 0.9) + (fam === 2 ? -9 : 18)" font-size="11" text-anchor="end" :fill="COL[fam]">{{ FAMNAME[fam] }}</text>
      </g>
      <text v-for="(dec, i) in decades" :key="'x' + dec" :x="xDec(i)" :y="H - PB + 16" font-size="11" text-anchor="middle" fill="var(--vp-c-text-2)">{{ dec }}</text>
    </svg>

    <!-- 3. outer latent: flat vs sharp side -->
    <svg v-else :viewBox="`0 0 ${W} ${H}`" :width="W" :height="H">
      <text :x="W / 2" y="12" font-size="12" text-anchor="middle" fill="var(--vp-c-text-2)">chords with s ≠ 0 (collection shifted by s fifths), by sign of s</text>
      <g v-for="v in [0, 0.04, 0.08, 0.12]" :key="v">
        <line :x1="PL" :y1="yShare(v, 0.14)" :x2="W - PR" :y2="yShare(v, 0.14)" stroke="var(--vp-c-divider)" stroke-width="0.6" />
        <text :x="PL - 6" :y="yShare(v, 0.14) + 4" font-size="10" text-anchor="end" fill="var(--vp-c-text-3)">{{ Math.round(v * 100) }} %</text>
      </g>
      <path :d="line((dec) => sideShare(dec, 'flat'), 0.14)" fill="none" stroke="var(--lg-latent)" stroke-width="2.5" />
      <path :d="line((dec) => sideShare(dec, 'sharp'), 0.14)" fill="none" stroke="var(--lg-onset)" stroke-width="2.5" />
      <circle v-for="(dec, i) in decades" :key="'f' + dec" :cx="xDec(i)" :cy="yShare(sideShare(dec, 'flat'), 0.14)" r="3.5" fill="var(--lg-latent)" />
      <circle v-for="(dec, i) in decades" :key="'s' + dec" :cx="xDec(i)" :cy="yShare(sideShare(dec, 'sharp'), 0.14)" r="3.5" fill="var(--lg-onset)" />
      <text :x="W - PR" :y="yShare(sideShare(decades[decades.length - 1], 'flat'), 0.14) - 8" font-size="11" text-anchor="end" fill="var(--lg-latent)">s &lt; 0  (♭VII, ♭III, ♭VI, iv)</text>
      <text :x="W - PR" :y="H - PB - 8" font-size="11" text-anchor="end" fill="var(--lg-onset)">s &gt; 0  (II, VI, III major)</text>
      <text v-for="(dec, i) in decades" :key="'x' + dec" :x="xDec(i)" :y="H - PB + 16" font-size="11" text-anchor="middle" fill="var(--vp-c-text-2)">{{ dec }}</text>
    </svg>
  </div>
</template>
