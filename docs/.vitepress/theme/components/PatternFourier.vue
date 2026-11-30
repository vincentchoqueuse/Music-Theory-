<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import PatternStrip from './PatternStrip.vue'
import { audio, click, dftMag, evenLatent, evenness, nameScale, project, toString, tone } from '../lib/grid'

const props = withDefaults(defineProps<{ n?: number; init?: string }>(), { n: 12, init: 'x.x.xx.x.x.x' })

const parse = (s: string, n: number) => Array.from({ length: n }, (_, i) => ('xX1'.includes(s[i] ?? '.') ? 1 : 0))
const p = ref<number[]>(parse(props.init, props.n))
const n = computed(() => p.value.length)
const k = computed(() => p.value.reduce((a, b) => a + b, 0))
const mags = computed(() => dftMag(p.value))
const half = computed(() => Math.floor(n.value / 2))
const name = computed(() => nameScale(p.value))
// |F(k)| = |F(n-k)|: show the evenness coefficient in the displayed half of the spectrum
// best evenly spaced latent (least squares, as latentgrid.fit_even)
const fitted = computed(() => {
  const on = p.value.flatMap((b, t) => (b ? [t] : []))
  const kk = on.length
  if (kk < 2) return []
  const phase = on.reduce((a, t, j) => a + t - (j * n.value) / kk, 0) / kk
  return on.map((_, j) => phase + (j * n.value) / kk)
})
const kShown = computed(() => (k.value > n.value / 2 ? n.value - k.value : k.value))

// presets labelled by the object; the traditional name is only a translation (grey, tooltip).
// ME(k,n): the maximally even set, up to rotation; E(k,n)+r: Bjorklund's pattern rotated by r steps
const presets = computed<{ label: string; known: string; s: string }[]>(() => (n.value === 12
  ? [
      { label: 'E(7,12)', known: 'major scale', s: 'x.x.xx.x.x.x' },
      { label: 'E(5,12)', known: 'pentatonic', s: 'x.x.x..x.x..' },
      { label: 'E(6,12)', known: 'whole tone', s: 'x.x.x.x.x.x.' },
      { label: 'E(8,12)', known: 'octatonic', s: 'xx.xx.xx.xx.' },
      { label: 'E(4,12)', known: 'diminished 7th', s: 'x..x..x..x..' },
      { label: '{0,4,7}', known: 'major triad', s: 'x...x..x....' },
      { label: 'cluster K=7', known: 'chromatic', s: 'xxxxxxx.....' },
    ]
  : [
      { label: 'E(4,16)', known: 'four on the floor', s: 'x...x...x...x...' },
      { label: 'E(3,8)×2', known: 'tresillo ×2', s: 'x..x..x.x..x..x.' },
      { label: 'E(5,16)+10', known: 'bossa nova', s: 'x..x..x...x..x..' },
      { label: 'E(2,16)+4', known: 'backbeat', s: '....x.......x...' },
      { label: '{0,3,6,10,12}', known: 'son clave', s: 'x..x..x...x.x...' },
      { label: 'cluster K=5', known: '', s: 'xxxxx...........' },
    ]))

function toggle(t: number) { p.value = p.value.map((b, i) => (i === t ? 1 - b : b)) }
function load(s: string) { p.value = parse(s, n.value) }
// listening: a pattern on 12 steps is heard as notes going up, any other as a rhythm (two cycles,
// one step every 0.125 s, with a soft tick every 4 steps)
const pos = ref(-1)
function listen() {
  const a = audio(), t0 = a.currentTime + 0.05
  if (n.value === 12) {
    const on = p.value.flatMap((b, t) => (b ? [t] : []))
    on.concat(on.length ? [on[0] + 12] : []).forEach((s, c) => {
      tone(t0 + c * 0.3, 60 + s, 0.45, 0.2)
      setTimeout(() => (pos.value = s % 12), 50 + c * 300)
    })
    setTimeout(() => (pos.value = -1), 50 + (on.length + 1) * 300)
    return
  }
  const dt = 0.125, total = 2 * n.value
  for (let t = 0; t < total; t++) {
    if (p.value[t % n.value]) click(t0 + t * dt, 1000, 0.3)
    if (t % 4 === 0) click(t0 + t * dt, 300, 0.08)
    setTimeout(() => (pos.value = t % n.value), 50 + t * dt * 1000)
  }
  setTimeout(() => (pos.value = -1), 50 + total * dt * 1000)
}
function makeEven() { p.value = project(evenLatent(Math.max(1, k.value), n.value), n.value).pattern }

const S = 240, C = S / 2, R = 92
const pt = (t: number, r = R) => ({ x: C + r * Math.cos((2 * Math.PI * t) / n.value - Math.PI / 2),
  y: C + r * Math.sin((2 * Math.PI * t) / n.value - Math.PI / 2) })
const BW = 320, BH = 200
const bx = (i: number) => 30 + (i * (BW - 40)) / (half.value + 1)
const by = (v: number) => BH - 30 - (v / Math.max(1, ...mags.value.slice(1, half.value + 1), k.value)) * (BH - 50)
watch(() => props.n, () => (p.value = parse(props.init, props.n)))
</script>

<template>
  <div class="lg-widget">
    <div class="controls">
      <span>presets:</span>
      <button v-for="ps in presets" :key="ps.label" :title="ps.known ? 'known as ' + ps.known : undefined" @click="load(ps.s)">{{ ps.label }}<span
        v-if="ps.known" class="tr"> {{ ps.known }}</span></button>
      <button @click="makeEven">→ make it even</button>
      <button @click="listen">▶ listen</button>
    </div>
    <div style="display:flex;flex-wrap:wrap;gap:16px;justify-content:center;align-items:center">
      <svg :viewBox="`0 0 ${S} ${S}`" :width="S" :height="S">
        <circle :cx="C" :cy="C" :r="R" fill="none" stroke="var(--lg-grid)" />
        <polygon v-if="k > 1" :points="fitted.map((x) => `${pt(x, R - 16).x},${pt(x, R - 16).y}`).join(' ')"
          fill="var(--lg-latent)" fill-opacity="0.10" stroke="var(--lg-latent)" stroke-width="1.5" />
        <circle v-for="(x, j) in fitted" :key="'f' + j" :cx="pt(x, R - 16).x" :cy="pt(x, R - 16).y" r="3" fill="var(--lg-latent)" />
        <polygon v-if="k > 1" :points="p.flatMap((b, t) => (b ? [`${pt(t).x},${pt(t).y}`] : [])).join(' ')"
          fill="var(--lg-onset)" fill-opacity="0.12" stroke="var(--lg-onset)" />
        <circle v-for="(b, t) in p" :key="t" :cx="pt(t).x" :cy="pt(t).y" r="9" style="cursor:pointer"
          :fill="b ? 'var(--lg-onset)' : 'var(--vp-c-bg)'" :stroke="t === pos ? 'var(--lg-latent)' : 'var(--lg-grid)'" :stroke-width="t === pos ? 3 : 1" @click="toggle(t)" />
        <text :x="C" :y="C + 4" text-anchor="middle" font-size="12" fill="var(--vp-c-text-2)">click the dots</text>
      </svg>
      <svg :viewBox="`0 0 ${BW} ${BH}`" :width="BW" :height="BH">
        <line x1="25" :y1="BH - 30" :x2="BW - 5" :y2="BH - 30" stroke="var(--lg-grid)" />
        <g v-for="i in half + 1" :key="i">
          <rect :x="bx(i - 1) - 8" :y="by(mags[i - 1])" width="16" :height="BH - 30 - by(mags[i - 1])"
            :fill="i - 1 === kShown && k !== 0 && k !== n ? 'var(--lg-latent)' : 'var(--lg-onset)'" :fill-opacity="i - 1 === 0 ? 0.35 : 1" />
          <text :x="bx(i - 1)" :y="BH - 14" text-anchor="middle" font-size="11" fill="var(--vp-c-text-2)">{{ i - 1 }}</text>
        </g>
        <text :x="BW / 2" :y="BH - 1" text-anchor="middle" font-size="11" fill="var(--vp-c-text-2)">frequency index k:  |X[k]|</text>
      </svg>
    </div>
    <PatternStrip :pattern="p" :editable="true" @toggle="toggle" />
    <div class="readout">
      <div>x[n]      <span class="pattern">{{ toString(p) }}</span>   (K = {{ k }} onsets)</div>
      <div>|X[k]|    {{ mags.slice(0, half + 1).map((m) => m.toFixed(2)).join('  ') }}</div>
      <div>evenness  |X[K]| / max = |X[{{ k }}]| / max = {{ evenness(p).toFixed(3) }}</div>
      <div v-if="name" class="tr">known as  {{ name }}</div>
    </div>
    <div class="caption">Orange polygon: the regular polygon that best fits the pattern (the latent before
      projection); blue: the data x[n] themselves. The orange bar is |X[K]|, K being the number of onsets (drawn at N − K when K > N/2, since
      |X[K]| = |X[N − K]|). It reaches its maximum exactly when the pattern is maximally even.</div>
  </div>
</template>

<style scoped>
.tr { color: var(--vp-c-text-3); font-size: 0.85em; }
</style>
