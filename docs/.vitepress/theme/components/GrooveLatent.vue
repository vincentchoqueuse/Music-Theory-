<script setup lang="ts">
import { computed, onBeforeUnmount, ref, watch } from 'vue'
import grooves from '../data/grooves.json'
import { audio } from '../lib/grid'
import { correlation, crossSpectrum, disjointBound, latent, parse, topK, type Osc } from '../lib/groove'

const props = withDefaults(defineProps<{ preset?: string; showOrtho?: boolean }>(), {
  preset: 'rock beat', showOrtho: true,
})

interface Inst { name: string; k: number; gains: number[]; target: number[] }
const n = ref(16)
const bpm = ref(110)
const bank = ref<Osc[]>([])
const insts = ref<Inst[]>([])
const name = ref(props.preset)
const pairA = ref(0)
const pairB = ref(1)

function load(nm: string) {
  const g = (grooves as any[]).find((x) => x.name === nm)
  if (!g) return
  n.value = g.n
  bpm.value = g.bpm
  bank.value = g.bank.map((o: any) => ({ m: o.m, phi: o.phi }))
  insts.value = g.instruments.map((i: any) => {
    const mx = Math.max(1e-9, ...i.gains.map((x: number) => Math.abs(x)))
    return { name: i.name, k: i.k, gains: i.gains.map((x: number) => +(x / mx).toFixed(2)), target: parse(i.pattern) }
  })
  pairA.value = 0
  pairB.value = Math.min(1, insts.value.length - 1)
}
load(props.preset)
watch(name, load)

// grooves grouped by their oscillator bank (number of oscillators, grid size), sorted by harmonics;
// the traditional name only follows, as a translation
// h₅ denotes the oscillator at DFT frequency k = 5 (display only)
const sub = (k: number) => String(k).split('').map((d) => '₀₁₂₃₄₅₆₇₈₉'[+d]).join('')
const bankLabel = (g: any) => (g.bank as any[]).map((o) => 'h' + sub(o.m)).join(',')
const families = computed(() => {
  const list = [...(grooves as any[])].sort((a, b) =>
    b.n - a.n || a.bank.length - b.bank.length || bankLabel(a).localeCompare(bankLabel(b), undefined, { numeric: true }))
  const f: Record<string, { name: string; label: string }[]> = {}
  list.forEach((g) => {
    const key = `${g.bank.length} oscillator${g.bank.length > 1 ? 's' : ''}, N = ${g.n}`
    ;(f[key] ??= []).push({ name: g.name, label: `${bankLabel(g)} — ${g.name}` })
  })
  return f
})

// crest offset (steps) <-> phase
const offset = (o: Osc) => (o.phi * n.value) / (2 * Math.PI * o.m)
function setOffset(o: Osc, v: number) { o.phi = (2 * Math.PI * o.m * v) / n.value }
function addOsc() {
  bank.value.push({ m: 5, phi: 0 })
  insts.value.forEach((i) => i.gains.push(0))
}
function removeOsc(j: number) {
  bank.value.splice(j, 1)
  insts.value.forEach((i) => i.gains.splice(j, 1))
}

const signals = computed(() => insts.value.map((i) =>
  i.k === n.value ? new Array(n.value).fill(1) : latent(bank.value, i.gains, n.value)))
const patterns = computed(() => insts.value.map((i, v) =>
  i.k >= n.value ? new Array(n.value).fill(1) : topK(signals.value[v], i.k)))
const diffs = computed(() => patterns.value.map((p, v) =>
  p.reduce((a, b, t) => a + (b !== insts.value[v].target[t] ? 1 : 0), 0)))

// ---------------------------------------------------------------- drawing
const W = 360, H = 54, PAD = 4
const bx = (t: number) => PAD + (t * (W - 2 * PAD)) / n.value
const bw = computed(() => (W - 2 * PAD) / n.value - 2)
function scale(s: number[]) { return Math.max(1e-9, ...s.map(Math.abs)) }

// ---------------------------------------------------------------- orthogonality
const pa = computed(() => patterns.value[pairA.value] ?? [])
const pb = computed(() => patterns.value[pairB.value] ?? [])
const cs = computed(() => (pa.value.length && pb.value.length ? crossSpectrum(pa.value, pb.value) : []))
const rho = computed(() => (pa.value.length ? correlation(pa.value, pb.value) : 0))
const bound = computed(() => disjointBound(pa.value.reduce((a, b) => a + b, 0), pb.value.reduce((a, b) => a + b, 0), n.value))
const regime = computed(() => {
  if (Math.abs(rho.value) < 0.05) return 'orthogonal'
  if (!isNaN(bound.value) && Math.abs(rho.value - bound.value) < 1e-9) return 'complementary (disjoint, minimum correlation)'
  return rho.value < 0 ? 'partly complementary' : 'reinforcing'
})
const CW = 360, CH = 120
const csMax = computed(() => Math.max(0.25, ...cs.value.map(Math.abs)))

// ---------------------------------------------------------------- audio
const playing = ref(false)
const pos = ref(-1)
let timer: ReturnType<typeof setInterval> | undefined
let next = 0, step = 0
function hit(nameI: string, t: number) {
  const a = audio()
  const nm = nameI.toLowerCase()
  const g = a.createGain()
  g.connect(a.destination)
  if (nm.includes('kick') || nm === 'bass') {
    const o = a.createOscillator()
    o.frequency.setValueAtTime(nm === 'bass' ? 110 : 150, t)
    o.frequency.exponentialRampToValueAtTime(nm === 'bass' ? 55 : 45, t + 0.12)
    g.gain.setValueAtTime(0.9, t); g.gain.exponentialRampToValueAtTime(0.001, t + 0.3)
    o.connect(g); o.start(t); o.stop(t + 0.32)
    return
  }
  const tonal: Record<string, number> = { bell: 900, clave: 2500, rim: 1700, tambourine: 6000 }
  const key = Object.keys(tonal).find((k) => nm.includes(k))
  if (key) {
    const o = a.createOscillator(); o.type = 'square'; o.frequency.value = tonal[key]
    g.gain.setValueAtTime(0.12, t); g.gain.exponentialRampToValueAtTime(0.001, t + 0.06)
    o.connect(g); o.start(t); o.stop(t + 0.08)
    return
  }
  // noise-based: snare, clap, hats, ride
  const len = nm.includes('open') || nm.includes('ride') ? 0.25 : nm.includes('hat') ? 0.04 : 0.15
  const buf = a.createBuffer(1, Math.ceil(a.sampleRate * len), a.sampleRate)
  const d = buf.getChannelData(0)
  for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1
  const src = a.createBufferSource(); src.buffer = buf
  const f = a.createBiquadFilter()
  f.type = nm.includes('hat') || nm.includes('ride') ? 'highpass' : 'bandpass'
  f.frequency.value = nm.includes('hat') || nm.includes('ride') ? 7000 : 1800
  const lvl = nm.includes('hat') || nm.includes('ride') ? 0.15 : 0.45
  g.gain.setValueAtTime(lvl, t); g.gain.exponentialRampToValueAtTime(0.001, t + len)
  src.connect(f).connect(g); src.start(t); src.stop(t + len)
}
function tick() {
  const a = audio()
  const dt = 60 / bpm.value / (n.value === 16 ? 4 : 3)
  while (next < a.currentTime + 0.1) {
    const s = step % n.value
    insts.value.forEach((i, v) => patterns.value[v][s] && hit(i.name, next))
    const when = (next - a.currentTime) * 1000
    setTimeout(() => (pos.value = s), Math.max(0, when))
    next += dt
    step++
  }
}
function toggle() {
  if (playing.value) { clearInterval(timer); playing.value = false; pos.value = -1; return }
  next = audio().currentTime + 0.05; step = 0
  timer = setInterval(tick, 25)
  playing.value = true
}
onBeforeUnmount(() => clearInterval(timer))
</script>

<template>
  <div class="lg-widget groove">
    <div class="controls">
      <label>oscillator bank
        <select v-model="name">
          <optgroup v-for="(items, fam) in families" :key="fam" :label="fam">
            <option v-for="g in items" :key="g.name" :value="g.name">{{ g.label }}</option>
          </optgroup>
        </select>
      </label>
      <button @click="load(name)">↺ reset</button>
      <button @click="toggle">{{ playing ? '■ stop' : '▶ play' }}</button>
      <label>tempo <input type="range" min="60" max="180" v-model.number="bpm" /> {{ bpm }}</label>
    </div>

    <div class="section-title">Latent oscillators (shared by all instruments)</div>
    <div class="bank">
      <div v-for="(o, j) in bank" :key="j" class="osc">
        <label>h<sub>k</sub>, frequency <i>k</i> <select v-model.number="o.m"><option v-for="m in n / 2" :key="m" :value="m">{{ m }}</option></select></label>
        <label>crest at step <input type="range" min="0" :max="n / o.m" step="0.05" :value="offset(o)"
          @input="setOffset(o, +($event.target as HTMLInputElement).value)" /> {{ offset(o).toFixed(2) }}</label>
        <button title="remove" @click="removeOsc(j)">×</button>
      </div>
      <button @click="addOsc">+ oscillator</button>
    </div>

    <div class="section-title">Instruments: gains θ → latent signal s[n] → threshold</div>
    <div v-for="(i, v) in insts" :key="i.name" class="inst">
      <div class="inst-head">
        <b>{{ i.name }}</b>
        <label><i>K</i> <input type="range" min="0" :max="n" v-model.number="i.k" style="width:70px" /> {{ i.k }}</label>
        <span v-if="i.k < n" class="gains">
          <label v-for="(o, j) in bank" :key="j">h{{ sub(o.m) }}
            <input type="range" min="-1" max="1" step="0.01" v-model.number="i.gains[j]" style="width:70px" />
            {{ i.gains[j] >= 0 ? '+' : '' }}{{ i.gains[j].toFixed(2) }}</label>
        </span>
        <span :class="diffs[v] ? 'bad' : 'ok'">{{ diffs[v] ? `differs from the original on ${diffs[v]} step${diffs[v] > 1 ? 's' : ''}` : '= original' }}</span>
      </div>
      <svg :viewBox="`0 0 ${W} ${H + 14}`" :width="W" :height="H + 14">
        <line :x1="PAD" :y1="H / 2" :x2="W - PAD" :y2="H / 2" stroke="var(--lg-grid)" stroke-width="0.5" />
        <g v-for="(val, t) in signals[v]" :key="t">
          <rect :x="bx(t) + 1" :width="bw"
            :y="val >= 0 ? H / 2 - (val / scale(signals[v])) * (H / 2 - 2) : H / 2"
            :height="Math.abs(val / scale(signals[v])) * (H / 2 - 2)"
            :fill="patterns[v][t] ? 'var(--lg-onset)' : 'var(--lg-grid)'" :fill-opacity="patterns[v][t] ? 1 : 0.35" />
          <circle :cx="bx(t) + 1 + bw / 2" :cy="H + 8" r="3"
            :fill="i.target[t] ? 'var(--lg-latent)' : 'none'" :stroke="i.target[t] ? 'var(--lg-latent)' : 'var(--vp-c-divider)'" />
          <rect v-if="t === pos" :x="bx(t)" y="0" :width="bw + 2" :height="H + 14" fill="var(--lg-latent)" fill-opacity="0.15" />
        </g>
      </svg>
    </div>
    <div class="caption">h<sub>k</sub>: the oscillator at DFT frequency k. Bars: the instrument's latent signal s[n] (its gains applied
      to the oscillators); blue bars are the samples above the threshold (set to keep K events), i.e. the data x[n] (where it plays). Orange dots: the original
      x[n]. Gains are normalised per instrument (scaling a signal and its threshold together does not change the events).</div>

    <template v-if="showOrtho && insts.length > 1">
      <div class="section-title">Complementarity as orthogonality</div>
      <div class="controls">
        <select v-model.number="pairA"><option v-for="(i, v) in insts" :key="v" :value="v">{{ i.name }}</option></select>
        <span>vs</span>
        <select v-model.number="pairB"><option v-for="(i, v) in insts" :key="v" :value="v">{{ i.name }}</option></select>
        <span class="readout">ρ = {{ rho.toFixed(3) }} · {{ regime }}</span>
      </div>
      <svg :viewBox="`0 0 ${CW} ${CH}`" :width="CW" :height="CH">
        <line x1="20" :y1="CH / 2 - 8" :x2="CW - 5" :y2="CH / 2 - 8" stroke="var(--lg-grid)" />
        <g v-for="(c, i) in cs" :key="i">
          <rect :x="24 + i * ((CW - 30) / cs.length) + 4" :width="(CW - 30) / cs.length - 8"
            :y="c >= 0 ? CH / 2 - 8 - (c / csMax) * (CH / 2 - 14) : CH / 2 - 8"
            :height="Math.abs(c / csMax) * (CH / 2 - 14)"
            :fill="c < 0 ? 'var(--lg-latent)' : 'var(--lg-onset)'" />
          <text :x="24 + (i + 0.5) * ((CW - 30) / cs.length)" :y="CH - 2" font-size="11" text-anchor="middle"
            fill="var(--vp-c-text-2)">{{ i + 1 }}</text>
        </g>
      </svg>
      <div class="caption">Horizontal axis: frequency index k. Contribution of each frequency k to the centred inner product of the two patterns
        (they add up to coincidences − chance). Orange: opposition at that frequency; blue: agreement; none:
        orthogonal there.</div>
    </template>
  </div>
</template>

<style scoped>
.section-title { font-size: 13px; font-weight: 600; margin: 14px 0 6px; color: var(--vp-c-text-2); }
.bank { display: flex; flex-direction: column; gap: 6px; font-size: 14px; }
.osc { display: flex; gap: 14px; align-items: center; flex-wrap: wrap; }
.inst { margin: 6px 0 2px; font-size: 13px; }
.inst-head { display: flex; gap: 12px; align-items: center; flex-wrap: wrap; }
.gains { display: flex; gap: 10px; flex-wrap: wrap; }
.gains label { display: flex; gap: 4px; align-items: center; font-family: var(--vp-font-family-mono); font-size: 12px; }
.ok { color: var(--vp-c-green-1, #2a9d4b); font-size: 12px; }
.bad { color: var(--lg-latent); font-size: 12px; }
</style>
