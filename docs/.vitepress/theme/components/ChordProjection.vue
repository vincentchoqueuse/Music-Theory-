<script setup lang="ts">
// Chords as projections of projections:
//   k_c even latent points on the circle of scale degrees (Z_ks)  --Q-->  degrees
//   degrees  --scale-->  pitch classes on Z_12, the scale itself being the
//   projection of ks even points onto Z_12.
import { computed, ref, watch } from 'vue'
import PatternStrip from './PatternStrip.vue'
import { audio, evenLatent, mod, project, tone } from '../lib/grid'

const props = withDefaults(defineProps<{ ks?: number; kc?: number; scalePhase?: number; root?: number }>(), {
  ks: 7, kc: 3, scalePhase: 0.22, root: 0,
})
const ks = ref(props.ks)
const kc = ref(props.kc)
const scalePhase = ref(props.scalePhase)

const NAMES = ['C', 'D♭', 'D', 'E♭', 'E', 'F', 'F♯', 'G', 'A♭', 'A', 'B♭', 'B']

// ---------------------------------------------------------------- the scale (stage 2)
const scaleSet = computed(() => [...new Set(project(evenLatent(ks.value, 12, scalePhase.value), 12).grid)].sort((a, b) => a - b))
const TEMPLATES: Record<number, number[]> = { 7: [0, 2, 4, 5, 7, 9, 11], 5: [0, 2, 4, 7, 9] }
const tonic = computed(() => {
  const tpl = TEMPLATES[scaleSet.value.length]
  if (tpl) for (const r of scaleSet.value) {
    const rel = scaleSet.value.map((p) => mod(p - r, 12)).sort((a, b) => a - b)
    if (rel.join() === tpl.join()) return r
  }
  return scaleSet.value[0]
})
// scale degrees in order from the tonic: degree i -> pitch class
const scale = computed(() => {
  const s = scaleSet.value
  const i0 = s.indexOf(tonic.value)
  return s.map((_, i) => s[(i0 + i) % s.length])
})
const nDeg = computed(() => scale.value.length)

// ---------------------------------------------------------------- the chord (stage 1)
/** Phase whose projection gives stacked thirds (degrees root, root+2, root+4, ...). */
function thirdsPhase(k: number, n: number, root: number): number {
  for (let f = -0.5; f < 0.5; f += 0.01) {
    const g = project(evenLatent(k, n, root + f), n).grid
    if (g.every((d, j) => d === mod(root + 2 * j, n))) return mod(root + f, n)
  }
  return root
}
const chordPhase = ref(thirdsPhase(props.kc, props.ks, props.root))
watch([kc, nDeg], () => (chordPhase.value = thirdsPhase(kc.value, nDeg.value, Math.round(chordPhase.value) % nDeg.value)))
const chordProj = computed(() => project(evenLatent(kc.value, nDeg.value, chordPhase.value), nDeg.value))
const degrees = computed(() => chordProj.value.grid) // in latent order (root first)
const pcs = computed(() => degrees.value.map((d) => scale.value[d]))
const chordPattern = computed(() => {
  const p = new Array(12).fill(0)
  pcs.value.forEach((x) => (p[x] = 1))
  return p
})

// ---------------------------------------------------------------- naming
const QUAL: [string, number[], string][] = [
  ['', [0, 4, 7], 'major'], ['m', [0, 3, 7], 'minor'], ['°', [0, 3, 6], 'diminished'], ['+', [0, 4, 8], 'augmented'],
  ['maj7', [0, 4, 7, 11], 'major seventh'], ['7', [0, 4, 7, 10], 'dominant seventh'], ['m7', [0, 3, 7, 10], 'minor seventh'],
  ['ø7', [0, 3, 6, 10], 'half-diminished'], ['°7', [0, 3, 6, 9], 'diminished seventh'], ['m(maj7)', [0, 3, 7, 11], 'minor-major seventh'],
  ['sus4', [0, 5, 7], 'suspended fourth'], ['sus2', [0, 2, 7], 'suspended second'], ['5', [0, 7], 'power chord (fifth)'],
  ['', [0, 4], 'major third'], ['m', [0, 3], 'minor third'],
]
const chord = computed(() => {
  // try every note as the root, so that inversions are named (Am/C)
  const set = [...new Set(pcs.value)]
  const bass = pcs.value[0]
  for (const [suffix, iv, quality] of QUAL) {
    for (const root of [bass, ...set.filter((x) => x !== bass)]) {
      const rel = set.map((p) => mod(p - root, 12)).sort((a, b) => a - b).join()
      if (rel === iv.join()) {
        const name = NAMES[root] + suffix + (root !== bass ? '/' + NAMES[bass] : '')
        return { name, quality, suffix, root }
      }
    }
  }
  return { name: set.map((p) => NAMES[p]).join('-'), quality: '', suffix: '', root: bass }
})
const ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII']
const LOWER = new Set(['minor', 'diminished', 'half-diminished', 'minor seventh', 'diminished seventh', 'minor-major seventh', 'minor third'])
const ROMAN_SUFFIX: Record<string, string> = {
  major: '', minor: '', diminished: '°', augmented: '+', 'major seventh': 'maj7', 'dominant seventh': '7',
  'minor seventh': '7', 'half-diminished': 'ø7', 'diminished seventh': '°7', 'minor-major seventh': 'maj7',
  'suspended fourth': 'sus4', 'suspended second': 'sus2', 'power chord (fifth)': '5', 'major third': '', 'minor third': '',
}
const roman = computed(() => {
  const d = scale.value.indexOf(chord.value.root)
  const base = ROMAN[d] ?? String(d + 1)
  const q = chord.value.quality
  return (LOWER.has(q) ? base.toLowerCase() : base) + (ROMAN_SUFFIX[q] ?? '')
})
const gapsDeg = computed(() => {
  const d = [...degrees.value].sort((a, b) => a - b)
  return d.map((x, i) => (i + 1 < d.length ? d[i + 1] : d[0] + nDeg.value) - x)
})
// the chord as a subset of Z12, listed cyclically from its first latent point
const pcsCyclic = computed(() => {
  const b = pcs.value[0]
  return [...new Set(pcs.value)].sort((x, y) => mod(x - b, 12) - mod(y - b, 12))
})
const setStr = (xs: number[]) => '{' + xs.join(',') + '}'
const gapsPc = computed(() => {
  const root = pcs.value[0]
  const rel = [...new Set(pcs.value.map((p) => mod(p - root, 12)))].sort((a, b) => a - b)
  return rel.map((x, i) => (i + 1 < rel.length ? rel[i + 1] : 12) - x)
})

// ---------------------------------------------------------------- geometry
const S = 400, C = S / 2, RO = 165, RI = 92, PADV = 18
const ang12 = (x: number) => (2 * Math.PI * x) / 12 - Math.PI / 2
const angD = (x: number) => (2 * Math.PI * x) / nDeg.value - Math.PI / 2
const p12 = (x: number, r = RO) => ({ x: C + r * Math.cos(ang12(x)), y: C + r * Math.sin(ang12(x)) })
// inner circle: the degrees evenly spaced (Z_ks is a circle of its own), degree I facing the tonic
const angI = (x: number) => ang12(tonic.value) + (2 * Math.PI * x) / nDeg.value
const pI = (x: number, r = RI) => ({ x: C + r * Math.cos(angI(x)), y: C + r * Math.sin(angI(x)) })
function arc(x0: number, x1: number) {
  const pts: string[] = []
  const steps = 20
  for (let s = 0; s <= steps; s++) {
    const x = x0 + ((x1 - x0) * s) / steps
    const p = pI(x)
    pts.push(`${s ? 'L' : 'M'}${p.x.toFixed(1)},${p.y.toFixed(1)}`)
  }
  return pts.join('')
}

// ---------------------------------------------------------------- audio
const active = ref(-1)
function voiced(list: number[]) {
  const root = list[0]
  return list.map((p) => 60 + root + mod(p - root, 12) - (root > 6 ? 12 : 0))
}
function playChord() {
  const a = audio(), t = a.currentTime + 0.05
  voiced(pcs.value).forEach((m) => tone(t, m, 1.2, 0.12))
}
function arpeggio() {
  const a = audio(), t0 = a.currentTime + 0.05
  voiced(pcs.value).forEach((m, i) => {
    tone(t0 + i * 0.25, m, 0.6, 0.14)
    setTimeout(() => (active.value = mod(m, 12)), i * 250 + 50)
  })
  setTimeout(() => (active.value = -1), pcs.value.length * 250 + 300)
}
function walk() {
  const a = audio(), t0 = a.currentTime + 0.05
  const start = chordPhase.value
  for (let i = 0; i <= nDeg.value; i++) {
    setTimeout(() => (chordPhase.value = mod(start + i, nDeg.value)), i * 700)
    const proj = project(evenLatent(kc.value, nDeg.value, start + i), nDeg.value)
    voiced(proj.grid.map((d) => scale.value[d])).forEach((m) => tone(t0 + i * 0.7, m, 0.65, 0.11))
  }
}
function nextDegree(step: number) { chordPhase.value = mod(chordPhase.value + step, nDeg.value) }
</script>

<template>
  <div class="lg-widget">
    <div class="controls">
      <label>scale: <i>N</i><sub>s</sub> = {{ ks }} notes in <i>N</i> = 12 <input type="range" min="5" max="8" v-model.number="ks" style="width:70px" /></label>
      <label>scale phase φ <span class="tr">(key)</span> <input type="range" min="0" :max="12 / ks" step="0.01" v-model.number="scalePhase" style="width:100px" /> {{ scalePhase.toFixed(2) }}</label>
      <label>chord: <i>K</i><sub>c</sub> = {{ kc }} notes in <i>N</i><sub>s</sub> = {{ nDeg }} <input type="range" min="2" max="5" v-model.number="kc" style="width:70px" /></label>
      <label>chord phase θ <span class="tr">(root)</span> <input type="range" min="0" :max="nDeg" step="0.01" v-model.number="chordPhase" style="width:120px" /> {{ chordPhase.toFixed(2) }}</label>
    </div>
    <div class="controls">
      <button @click="nextDegree(-1)">◀ degree</button>
      <button @click="nextDegree(1)">degree ▶</button>
      <button @click="playChord">▶ chord</button>
      <button @click="arpeggio">▶ arpeggio</button>
      <button @click="walk">▶ walk through all degrees</button>
    </div>
    <svg :viewBox="`${-PADV} ${-PADV} ${S + 2 * PADV} ${S + 2 * PADV}`" :width="S + 2 * PADV" :height="S + 2 * PADV">
      <!-- stage 2: Z12 and the scale -->
      <circle :cx="C" :cy="C" :r="RO" fill="none" stroke="var(--lg-grid)" />
      <g v-for="t in 12" :key="'o' + t">
        <circle :cx="p12(t - 1).x" :cy="p12(t - 1).y" :r="chordPattern[t - 1] ? 11 : 8"
          :fill="chordPattern[t - 1] ? 'var(--lg-onset)' : scaleSet.includes(t - 1) ? 'var(--vp-c-bg-soft)' : 'var(--vp-c-bg)'"
          :stroke="scaleSet.includes(t - 1) ? 'var(--lg-onset)' : 'var(--vp-c-divider)'" :stroke-width="scaleSet.includes(t - 1) ? 2 : 1" />
        <text :x="p12(t - 1, RO + 23).x" :y="p12(t - 1, RO + 23).y" font-size="12" text-anchor="middle" dominant-baseline="middle"
          :fill="scaleSet.includes(t - 1) ? 'var(--vp-c-text-1)' : 'var(--vp-c-text-3)'" :font-weight="t - 1 === tonic ? 700 : 400">{{ t - 1 }}</text>
        <text :x="p12(t - 1, RO + 38).x" :y="p12(t - 1, RO + 38).y" font-size="8.5" text-anchor="middle" dominant-baseline="middle"
          fill="var(--vp-c-text-3)">{{ NAMES[t - 1] }}</text>
      </g>
      <!-- stage 1: degrees of the scale -->
      <path :d="arc(0, nDeg)" fill="none" stroke="var(--lg-latent)" stroke-dasharray="2 4" />
      <g v-for="(pc, d) in scale" :key="'d' + d">
        <line :x1="pI(d).x" :y1="pI(d).y" :x2="p12(pc, RO - 10).x" :y2="p12(pc, RO - 10).y"
          :stroke="degrees.includes(d) ? 'var(--lg-onset)' : 'var(--vp-c-divider)'" :stroke-width="degrees.includes(d) ? 2.5 : 1" />
        <circle :cx="pI(d).x" :cy="pI(d).y" r="13" :fill="degrees.includes(d) ? 'var(--lg-onset)' : 'var(--vp-c-bg)'" stroke="var(--lg-onset)" />
        <text :x="pI(d).x" :y="pI(d).y + 1" font-size="10" text-anchor="middle" dominant-baseline="middle"
          :fill="degrees.includes(d) ? '#fff' : 'var(--vp-c-text-1)'">{{ d }}</text>
      </g>
      <!-- latent chord points and their residuals -->
      <g v-for="(x, j) in chordProj.latent" :key="'l' + j">
        <path :d="arc(x - chordProj.residual[j], x)" fill="none" stroke="var(--lg-latent)" stroke-width="4" />
        <circle :cx="pI(x, RI - 22).x" :cy="pI(x, RI - 22).y" r="5" fill="var(--lg-latent)" />
        <line :x1="pI(x, RI - 22).x" :y1="pI(x, RI - 22).y" :x2="pI(x, RI - 13).x" :y2="pI(x, RI - 13).y" stroke="var(--lg-latent)" />
      </g>
      <!-- before projection: regular polygon of the latent chord -->
      <polygon :points="chordProj.latent.map((x) => `${pI(x, RI - 22).x},${pI(x, RI - 22).y}`).join(' ')"
        fill="var(--lg-latent)" fill-opacity="0.12" stroke="var(--lg-latent)" stroke-width="1.5" />
      <text :x="C" :y="C - 10" font-size="15" text-anchor="middle" font-weight="700" fill="var(--vp-c-text-1)">{{ setStr(pcsCyclic) }}</text>
      <text :x="C" :y="C + 8" font-size="12" text-anchor="middle" fill="var(--vp-c-text-2)">gaps {{ gapsPc.join('-') }}</text>
      <text :x="C" :y="C + 24" font-size="10" text-anchor="middle" fill="var(--vp-c-text-3)">{{ chord.name }} · {{ roman }}</text>
    </svg>
    <PatternStrip :pattern="chordPattern" kind="keyboard" :active="active" />
    <div class="readout">
      <div>scale    {{ setStr(scale) }} ⊂ ℤ₁₂   (degree 0 ↦ {{ tonic }})</div>
      <div>degrees  {{ setStr(degrees) }} ⊂ ℤ<sub>{{ nDeg }}</sub>   gaps in ℤ<sub>{{ nDeg }}</sub>: {{ gapsDeg.join('-') }}</div>
      <div>pitches  {{ setStr(pcsCyclic) }} ⊂ ℤ₁₂   gaps in ℤ₁₂: {{ gapsPc.join('-') }}</div>
      <div class="tr">known as: scale {{ scale.map((p) => NAMES[p]).join(' ') }} (tonic {{ NAMES[tonic] }}) · chord {{ chord.name }}{{ chord.quality ? ' (' + chord.quality + ')' : '' }} · {{ roman }}</div>
    </div>
    <div class="caption">Inner circle: ℤ<sub>N<sub>s</sub></sub>, the N<sub>s</sub> = {{ nDeg }} degrees of the scale, evenly spaced; orange: the K<sub>c</sub> = {{ kc }} latent points
      τ[n] = θ + n·N<sub>s</sub>/K<sub>c</sub> and their <b>regular</b> polygon, before any projection (thick arcs: residuals ε).
      The scale is itself the projection of N<sub>s</sub> latent points (offset φ) onto ℤ₁₂. Blue: the degrees they project onto,
      then the lines sending each degree to its note on Z₁₂.
      Lines: each degree sent to its pitch class on the outer circle Z₁₂, where the scale is itself a projection.
      The chord is even inside the scale, not in Z₁₂: its gaps in Z₁₂ (4-3-5, 3-4-5 or 3-3-6, known as major,
      minor and diminished) are decided by where the second projection falls. Small grey labels: the traditional names.</div>
  </div>
</template>

<style scoped>
.tr { color: var(--vp-c-text-3); font-size: 0.9em; }
</style>
