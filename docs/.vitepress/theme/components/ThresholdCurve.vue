<script setup lang="ts">
import { computed, ref } from 'vue'
import grooves from '../data/grooves.json'
import { audio, bjorklund, rotate, toString } from '../lib/grid'

type Mode = 'single' | 'sum' | 'pair' | 'warp'
const props = withDefaults(defineProps<{
  mode?: Mode; n?: number; m?: number; offset?: number; k?: number
  m2?: number; amp2?: number; offset2?: number; kBottom?: number
  r?: number; disp?: number; psi?: number; am?: number; q?: number; chi?: number
  tops?: boolean // decision = detector of tops on three samples (port of latentgrid.generators.window_top_pattern), with a level
  level?: number // if given: fixed threshold level (the number of events follows); else the level is set to keep K events
}>(), { mode: 'single', n: 16, m: 5, offset: 0, m2: 8, amp2: 0.4, offset2: 0, kBottom: 2, r: 2, disp: 0, psi: 0, am: 0, q: 1, chi: 0 })

const n = props.n
const m = ref(props.m)
const offset = ref(props.offset)
const k = ref(props.k ?? props.m)
const m2 = ref(props.m2)
const amp2 = ref(props.amp2)
const offset2 = ref(props.offset2)
const kBottom = ref(props.kBottom)
const fixed = props.level !== undefined
const lam = ref(props.level ?? 0)
const r = ref(props.r)
const disp = ref(props.disp)
const psiDeg = ref((props.psi * 180) / Math.PI)
const am = ref(props.am)
const q = ref(props.q)
const chiDeg = ref((props.chi * 180) / Math.PI)
const amFactor = (x: number) => 1 + am.value * Math.cos((2 * Math.PI * q.value * x) / n - (chiDeg.value * Math.PI) / 180)

// latent signal, continuous in x (steps)
function s(x: number): number {
  const ph = (2 * Math.PI * m.value * (x - offset.value)) / n
  if (props.mode === 'warp') {
    const beta = (disp.value * 2 * Math.PI * m.value) / n // crest displacement (steps) -> phase deviation
    return amFactor(x) * Math.cos(ph - beta * Math.sin((2 * Math.PI * r.value * x) / n - (psiDeg.value * Math.PI) / 180))
  }
  let v = Math.cos(ph)
  if (props.mode === 'sum' || (props.mode === 'pair' && amp2.value > 0))
    v += amp2.value * Math.cos((2 * Math.PI * m2.value * (x - offset2.value)) / n)
  return v
}
const samples = computed(() => Array.from({ length: n }, (_, t) => s(t)))
function topK(vals: number[], kk: number) {
  const idx = vals.map((_, i) => i).sort((a, b) => vals[b] - vals[a] || a - b)
  const p = new Array(n).fill(0)
  idx.slice(0, kk).forEach((i) => (p[i] = 1))
  const sorted = idx.map((i) => vals[i])
  const thr = kk > 0 && kk < n ? (sorted[kk - 1] + sorted[kk]) / 2 : NaN
  return { p, thr, tie: kk > 0 && kk < n && Math.abs(sorted[kk - 1] - sorted[kk]) < 1e-9 }
}
// detector of tops on three samples: step m is an event if v[m-1] <= v[m] > v[m+1] and v[m] reaches the
// level (port of window_top_pattern). dir: sign of the difference v[m] - v[m-1], drawn as an arrow.
const states = computed(() => {
  const v = samples.value
  const dir = v.map((x, m) => Math.sign(x - v[(m - 1 + n) % n]))
  const p = v.map((x, m) => (v[(m - 1 + n) % n] <= x && x > v[(m + 1) % n] && x >= lam.value ? 1 : 0))
  return { dir, p }
})
const top = computed(() => (props.tops
  ? { p: states.value.p, thr: lam.value, tie: false }
  : fixed
  ? { p: samples.value.map((v) => (v >= lam.value ? 1 : 0)), thr: lam.value, tie: false }
  : topK(samples.value, Math.min(k.value, n))))
const count = computed(() => top.value.p.reduce((a: number, b: number) => a + b, 0))
const bottom = computed(() => {
  if (props.mode !== 'pair') return null
  const res = topK(samples.value.map((v) => -v), Math.min(kBottom.value, n))
  return { ...res, thr: -res.thr }
})

// naming
const known: Record<string, string> = {}
;(grooves as any[]).forEach((g) => g.instruments.forEach((i: any) => {
  if (i.pattern.length === n && !(i.pattern in known)) known[i.pattern] = `${g.name} / ${i.name}`
}))
function describe(p: number[]) {
  const kk = p.reduce((a, b) => a + b, 0)
  const e = bjorklund(kk, n)
  let eu = false
  for (let q = 0; q < n; q++) if (toString(rotate(e, q)) === toString(p)) eu = true
  const parts = [eu ? `a rotation of E(${kk},${n})` : `not Euclidean`]
  if (known[toString(p)]) parts.push(`known as ${known[toString(p)]}`)
  return parts.join(' · ')
}

// drawing
const W = 640, H = 200, X0 = 20, PADY = 14
const maxAbs = computed(() => {
  let mx = 0
  for (let i = 0; i <= 400; i++) {
    mx = Math.max(mx, Math.abs(s((i * n) / 400)))
    if (props.mode === 'warp' && am.value > 0) mx = Math.max(mx, Math.abs(amFactor((i * n) / 400)))
  }
  return mx || 1
})
const sx = (x: number) => X0 + (x / n) * (W - 2 * X0)
const sy = (v: number) => H / 2 - (v / maxAbs.value) * (H / 2 - PADY)
const path = computed(() => {
  let d = ''
  for (let i = 0; i <= 400; i++) {
    const x = (i * n) / 400
    d += `${i ? 'L' : 'M'}${sx(x).toFixed(1)},${sy(s(x)).toFixed(1)}`
  }
  return d
})
const carrierPath = computed(() => {
  if (props.mode !== 'warp') return ''
  let d = ''
  for (let i = 0; i <= 400; i++) {
    const x = (i * n) / 400
    const v = Math.cos((2 * Math.PI * m.value * (x - offset.value)) / n)
    d += `${i ? 'L' : 'M'}${sx(x).toFixed(1)},${sy(v).toFixed(1)}`
  }
  return d
})
const envPath = computed(() => {
  let d = ''
  for (let i = 0; i <= 400; i++) {
    const x = (i * n) / 400
    d += `${i ? 'L' : 'M'}${sx(x).toFixed(1)},${sy(amFactor(x)).toFixed(1)}`
  }
  return d
})
const cellW = (W - 2 * X0) / n

// audio
function play() {
  const a = audio()
  const t0 = a.currentTime + 0.05, dt = 0.13
  for (let rep = 0; rep < 2; rep++)
    for (let t = 0; t < n; t++) {
      const time = t0 + (rep * n + t) * dt
      if (top.value.p[t]) beep(time, props.mode === 'pair' ? 'low' : 'click')
      if (bottom.value?.p[t]) beep(time, 'noise')
    }
}
function beep(time: number, kind: 'low' | 'click' | 'noise') {
  const a = audio()
  const g = a.createGain(); g.connect(a.destination)
  if (kind === 'noise') {
    const buf = a.createBuffer(1, Math.ceil(a.sampleRate * 0.12), a.sampleRate)
    const d = buf.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1
    const src = a.createBufferSource(); src.buffer = buf
    const f = a.createBiquadFilter(); f.type = 'bandpass'; f.frequency.value = 1800
    g.gain.setValueAtTime(0.4, time); g.gain.exponentialRampToValueAtTime(0.001, time + 0.12)
    src.connect(f).connect(g); src.start(time); src.stop(time + 0.13)
    return
  }
  const o = a.createOscillator()
  if (kind === 'low') { o.frequency.setValueAtTime(150, time); o.frequency.exponentialRampToValueAtTime(45, time + 0.12) }
  else o.frequency.value = 1500
  g.gain.setValueAtTime(kind === 'low' ? 0.9 : 0.3, time)
  g.gain.exponentialRampToValueAtTime(0.001, time + (kind === 'low' ? 0.25 : 0.05))
  o.connect(g); o.start(time); o.stop(time + 0.3)
}
</script>

<template>
  <div class="lg-widget">
    <div class="controls">
      <label>{{ mode === 'sum' ? 'wave 1: ' : '' }}frequency <i>k</i> <input type="range" min="1" :max="n / 2" v-model.number="m" style="width:70px" /> {{ m }}</label>
      <label>crest at step <input type="range" min="0" :max="n / m" step="0.05" v-model.number="offset" style="width:90px" /> {{ offset.toFixed(2) }}</label>
      <label v-if="fixed">{{ tops ? 'level' : 'threshold' }} <i>λ</i> <input type="range" min="-1.5" max="1.5" step="0.01" v-model.number="lam" style="width:110px" /> {{ lam.toFixed(2) }}</label>
      <label v-else>{{ mode === 'pair' ? 'crests: ' : '' }}threshold set for <i>K</i> = <input type="range" min="0" :max="n" v-model.number="k" style="width:80px" /> {{ k }}<span v-if="mode === 'pair'" class="tr">(kick)</span></label>
      <template v-if="mode === 'sum' || mode === 'pair'">
        <label>{{ mode === 'sum' ? 'wave 2: ' : 'add ' }}frequency <i>k</i>′ <input type="range" min="1" :max="n / 2" v-model.number="m2" style="width:70px" /> {{ m2 }}</label>
        <label>amplitude <input type="range" min="0" max="1.5" step="0.01" v-model.number="amp2" style="width:80px" /> {{ amp2.toFixed(2) }}</label>
        <label>crest at step <input type="range" min="0" :max="n / m2" step="0.05" v-model.number="offset2" style="width:80px" /> {{ offset2.toFixed(2) }}</label>
      </template>
      <label v-if="mode === 'pair'">troughs: threshold set for <i>K</i>′ = <input type="range" min="0" :max="n" v-model.number="kBottom" style="width:80px" /> {{ kBottom }}<span class="tr">(snare)</span></label>
      <template v-if="mode === 'warp'">
        <label>warp: cycles per bar <input type="range" min="1" max="4" v-model.number="r" style="width:60px" /> {{ r }}</label>
        <label>max displacement <input type="range" min="0" max="2" step="0.01" v-model.number="disp" style="width:90px" /> {{ disp.toFixed(2) }} step</label>
        <label>warp phase <input type="range" min="0" max="360" step="1" v-model.number="psiDeg" style="width:90px" /> {{ psiDeg.toFixed(0) }}°</label>
        <label>AM depth <input type="range" min="0" max="3" step="0.05" v-model.number="am" style="width:90px" /> {{ am.toFixed(2) }}</label>
        <label>AM cycles per bar <input type="range" min="1" max="4" v-model.number="q" style="width:60px" /> {{ q }}</label>
        <label>AM phase <input type="range" min="0" max="360" step="1" v-model.number="chiDeg" style="width:90px" /> {{ chiDeg.toFixed(0) }}°</label>
      </template>
      <button @click="play">▶ play</button>
    </div>
    <svg :viewBox="`0 0 ${W} ${H + (bottom || tops ? 70 : 44)}`" :width="W" :height="H + (bottom || tops ? 70 : 44)">
      <line v-for="t in n + 1" :key="'v' + t" :x1="sx(t - 1)" y1="4" :x2="sx(t - 1)" :y2="H - 4"
        stroke="var(--vp-c-divider)" stroke-width="0.5" />
      <line :x1="X0" :y1="H / 2" :x2="W - X0" :y2="H / 2" stroke="var(--lg-grid)" stroke-width="0.6" />
      <path v-if="carrierPath" :d="carrierPath" fill="none" stroke="var(--lg-grid)" stroke-dasharray="3 4" stroke-width="1.2" />
      <path v-if="mode === 'warp' && am > 0" :d="envPath" fill="none" stroke="var(--vp-c-text-3)" stroke-dasharray="1 3" stroke-width="1.5" />
      <path :d="path" fill="none" stroke="var(--lg-latent)" stroke-width="2" />
      <line v-if="!isNaN(top.thr) && !(tops && lam <= -1.5)" :x1="X0" :y1="sy(top.thr)" :x2="W - X0" :y2="sy(top.thr)"
        stroke="var(--lg-onset)" stroke-dasharray="6 4" />
      <text v-if="!isNaN(top.thr) && !(tops && lam <= -1.5)" :x="W - X0" :y="sy(top.thr) - 4" font-size="11" text-anchor="end" fill="var(--lg-onset)">
        {{ tops ? `level λ = ${lam.toFixed(2)}: ${count} tops reach it` : fixed ? `threshold λ = ${lam.toFixed(2)}: ${count} events` : `threshold λ, set to keep K = ${k} events` }}</text>
      <template v-if="bottom && !isNaN(bottom.thr)">
        <line :x1="X0" :y1="sy(bottom.thr)" :x2="W - X0" :y2="sy(bottom.thr)" stroke="var(--vp-c-text-2)" stroke-dasharray="6 4" />
        <text :x="W - X0" :y="sy(bottom.thr) + 13" font-size="11" text-anchor="end" fill="var(--vp-c-text-2)">
          threshold from below, set to keep K′ = {{ kBottom }} events</text>
      </template>
      <g v-for="(v, t) in samples" :key="t">
        <line :x1="sx(t)" :y1="H / 2" :x2="sx(t)" :y2="sy(v)" stroke="var(--vp-c-text-3)" stroke-width="1" />
        <circle :cx="sx(t)" :cy="sy(v)" r="4.5"
          :fill="top.p[t] ? 'var(--lg-onset)' : bottom?.p[t] ? 'var(--vp-c-text-2)' : 'var(--vp-c-bg)'"
          stroke="var(--vp-c-text-2)" />
      </g>
      <g v-for="(b, t) in top.p" :key="'p' + t">
        <rect :x="sx(t) - cellW / 2 + 2" :y="H + 8" :width="cellW - 4" height="16" rx="3"
          :fill="b ? 'var(--lg-onset)' : 'var(--vp-c-bg)'" stroke="var(--vp-c-divider)" />
      </g>
      <g v-if="tops">
        <text :x="X0 - 14" :y="H + 21" font-size="10" fill="var(--vp-c-text-2)">x</text>
        <text v-for="(u, t) in states.dir" :key="'s' + t" :x="sx(t)" :y="H + 48" font-size="14" text-anchor="middle"
          :fill="u > 0 ? 'var(--lg-latent)' : 'var(--vp-c-text-3)'">{{ u > 0 ? '↗' : u < 0 ? '↘' : '→' }}</text>
      </g>
      <g v-if="bottom">
        <rect v-for="(b, t) in bottom.p" :key="'q' + t" :x="sx(t) - cellW / 2 + 2" :y="H + 34" :width="cellW - 4" height="16" rx="3"
          :fill="b ? 'var(--vp-c-text-2)' : 'var(--vp-c-bg)'" stroke="var(--vp-c-divider)" />
      </g>
    </svg>
    <div v-if="tops" class="caption">Arrows: the sample of each step compared with the one before, higher (↗) or lower (↘). An event is
      written at a step that is not below the one before and is above the next one, if its sample reaches the level λ.</div>
    <div class="readout">
      <div>{{ mode === 'pair' ? 'crests ' : 'x[n]    ' }}<span class="pattern">{{ toString(top.p) }}</span>  {{ describe(top.p) }}<template v-if="top.tie"> · (tie at the threshold)</template><span v-if="mode === 'pair'" class="tr">  (kick)</span></div>
      <div v-if="bottom">troughs <span class="pattern">{{ toString(bottom.p) }}</span>  {{ describe(bottom.p) }}<span class="tr">  (snare)</span></div>
    </div>
  </div>
</template>

<style scoped>
.tr { color: var(--vp-c-text-3); font-size: 0.9em; }
</style>
