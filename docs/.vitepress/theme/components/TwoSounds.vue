<script setup lang="ts">
// Two periodic sounds of frequencies f and g = r f, each with H components of amplitude 1/k.
// Spectrum: lines of f upward, lines of g downward. A pair of lines is equal (they add), far apart,
// or close but distinct (they clash). With `curve`: the cost c(r) of latentgrid.sound.sound_cost.
import { computed, onBeforeUnmount, ref, watch } from 'vue'
import { audio } from '../lib/grid'

const props = defineProps<{ curve?: boolean }>()

const F = 220
const H = ref(6) // components per sound
const RMIN = 0.5, RMAX = 2
const presets = [
  { label: '1/2', r: 1 / 2 }, { label: '2/3', r: 2 / 3 }, { label: '1', r: 1 },
  { label: '5/4', r: 5 / 4 }, { label: '4/3', r: 4 / 3 }, { label: '1.414', r: Math.SQRT2 },
  { label: '3/2', r: 3 / 2 }, { label: '5/3', r: 5 / 3 }, { label: '2', r: 2 },
]
const r = ref(1.5)
const g = computed(() => r.value * F)

// Plomp–Levelt cost of two sinusoids, Sethares' fit (same constants as the Python library)
const pairCost = (f1: number, f2: number, a1: number, a2: number) => {
  const x = (0.24 / (0.021 * Math.min(f1, f2) + 19)) * Math.abs(f2 - f1)
  return a1 * a2 * (Math.exp(-3.5 * x) - Math.exp(-5.75 * x))
}
const cost = (ratio: number) => {
  let c = 0
  for (let k = 1; k <= H.value; k++) for (let l = 1; l <= H.value; l++) c += pairCost(k * F, l * ratio * F, 1 / k, 1 / l)
  return c
}
const pairs = computed(() => {
  const out: { k: number; l: number; fa: number; fb: number; same: boolean; c: number }[] = []
  for (let k = 1; k <= H.value; k++) for (let l = 1; l <= H.value; l++) {
    const fa = k * F, fb = l * g.value
    out.push({ k, l, fa, fb, same: Math.abs(fa - fb) < 1.5, c: pairCost(fa, fb, 1 / k, 1 / l) })
  }
  return out
})
const shared = computed(() => pairs.value.filter((p) => p.same))
// a clash: the cost of the pair, without the amplitudes, above half its maximum (0.18)
const clashes = computed(() => pairs.value.filter((p) => !p.same && p.c * p.k * p.l > 0.09))
// nearest fraction p/q with q <= 6, to mark the common period
const frac = computed(() => {
  for (let q = 1; q <= 6; q++) {
    const p = Math.round(r.value * q)
    if (Math.abs(r.value - p / q) < 0.0015) return { p, q }
  }
  return null
})

const W = 640, PL = 16, PR = 16
const FMAX = computed(() => 2 * F * H.value * 1.04)
const fx = (hz: number) => PL + (hz / FMAX.value) * (W - PL - PR)
const hzTicks = computed(() => { const st = H.value <= 6 ? 500 : 1000; return Array.from({ length: Math.floor(FMAX.value / st) + 1 }, (_, m) => m * st) })
const SH = 190, SMID = 92, SAMP = 62
// sum over 40 ms
const DUR = 0.04, TH = 110, TMID = 50, TAMP = 40
const sx = (t: number) => PL + (t / DUR) * (W - PL - PR)
const sum = (t: number) => {
  let v = 0
  for (let k = 1; k <= H.value; k++) v += (Math.sin(2 * Math.PI * k * F * t) + Math.sin(2 * Math.PI * k * g.value * t)) / k
  return v
}
const sumPath = computed(() => {
  let d = ''
  for (let m = 0; m <= 1200; m++) {
    const t = (DUR * m) / 1200
    d += `${m ? 'L' : 'M'}${sx(t).toFixed(1)},${(TMID - (TAMP * sum(t)) / 3.4).toFixed(1)} `
  }
  return d
})
const commonT = computed(() => (frac.value ? frac.value.q / F : 0))
const marks = computed(() => (commonT.value ? Array.from({ length: Math.floor(DUR / commonT.value) + 1 }, (_, m) => m * commonT.value) : []))
// cost curve
const CH = 170, CT = 14, CB = 34, CMAX = 0.28
const rx = (ratio: number) => PL + 14 + ((ratio - RMIN) / (RMAX - RMIN)) * (W - PL - PR - 28)
const cy = (c: number) => CH - CB - (Math.min(c, CMAX) / CMAX) * (CH - CT - CB)
const curvePath = computed(() => {
  let d = ''
  for (let m = 0; m <= 750; m++) {
    const ratio = RMIN + ((RMAX - RMIN) * m) / 750
    d += `${m ? 'L' : 'M'}${rx(ratio).toFixed(1)},${cy(cost(ratio)).toFixed(1)} `
  }
  return d
})
const ticks = [
  { label: '1/2', r: 1 / 2 }, { label: '2/3', r: 2 / 3 }, { label: '3/4', r: 3 / 4 }, { label: '1', r: 1 }, { label: '5/4', r: 5 / 4 }, { label: '4/3', r: 4 / 3 }, { label: '3/2', r: 3 / 2 },
  { label: '5/3', r: 5 / 3 }, { label: '2', r: 2 },
]
function pick(ev: MouseEvent) {
  const box = (ev.currentTarget as SVGElement).getBoundingClientRect()
  const x = ((ev.clientX - box.left) / box.width) * W
  r.value = Math.min(RMAX, Math.max(RMIN, RMIN + ((RMAX - RMIN) * (x - PL - 14)) / (W - PL - PR - 28)))
}

// continuous sound: the two voices keep playing and g follows the ratio
type Voice = { o: OscillatorNode; gn: GainNode }
let voices: { f: Voice; g: Voice } | null = null
const on = ref<null | 'f' | 'g' | 'both'>(null)
function wave(ctx: AudioContext) {
  const imag = new Float32Array(H.value + 1), real = new Float32Array(H.value + 1)
  for (let k = 1; k <= H.value; k++) imag[k] = 1 / k
  return ctx.createPeriodicWave(real, imag)
}
function voice(ctx: AudioContext, hz: number): Voice {
  const o = ctx.createOscillator(), gn = ctx.createGain()
  o.setPeriodicWave(wave(ctx)); o.frequency.value = hz
  gn.gain.value = 0
  o.connect(gn).connect(ctx.destination); o.start()
  return { o, gn }
}
function stop() {
  if (voices) {
    const t = audio().currentTime
    for (const v of [voices.f, voices.g]) { v.gn.gain.setTargetAtTime(0, t, 0.02); v.o.stop(t + 0.2) }
  }
  voices = null; on.value = null
}
function play(which: 'f' | 'g' | 'both') {
  if (on.value === which) return stop()
  const ctx = audio(), t = ctx.currentTime
  if (!voices) voices = { f: voice(ctx, F), g: voice(ctx, g.value) }
  voices.f.gn.gain.setTargetAtTime(which !== 'g' ? 0.14 : 0, t, 0.02)
  voices.g.gn.gain.setTargetAtTime(which !== 'f' ? 0.14 : 0, t, 0.02)
  on.value = which
}
watch(g, (hz) => voices?.g.o.frequency.setTargetAtTime(hz, audio().currentTime, 0.01))
watch(H, () => { if (voices) { const w = wave(audio()); voices.f.o.setPeriodicWave(w); voices.g.o.setPeriodicWave(w) } })
onBeforeUnmount(stop)
</script>

<template>
  <div class="lg-widget">
    <div class="controls">
      <label><i>ρ</i> = <i>g</i> / <i>f</i> <input type="range" :min="RMIN" :max="RMAX" step="0.001" v-model.number="r" style="width:200px" /></label>
      <button v-for="p in presets" :key="p.label" :class="{ active: Math.abs(r - p.r) < 0.0006 }" @click="r = p.r">{{ p.label }}</button>
      <label v-if="curve"><i>H</i> <input type="range" min="1" max="12" step="1" v-model.number="H" style="width:90px" /> {{ H }}</label>
    </div>
    <div class="controls">
      <button :class="{ active: on === 'f' }" @click="play('f')">{{ on === 'f' ? '■' : '▶' }} f</button>
      <button :class="{ active: on === 'g' }" @click="play('g')">{{ on === 'g' ? '■' : '▶' }} g</button>
      <button :class="{ active: on === 'both' }" @click="play('both')">{{ on === 'both' ? '■' : '▶' }} together</button>
      <span class="readout">f = {{ F }} Hz · g = {{ g.toFixed(1) }} Hz · ρ = {{ r.toFixed(3) }} · lines that add: {{ shared.length }} ·
        clash: {{ clashes.length }}<template v-if="curve"> · c(ρ) = {{ cost(r).toFixed(3) }}</template></span>
    </div>
    <svg :viewBox="`0 0 ${W} ${SH}`" width="100%">
      <line :x1="PL" :y1="SMID" :x2="W - PR" :y2="SMID" stroke="var(--lg-grid)" />
      <rect v-for="p in clashes" :key="'c' + p.k + '-' + p.l" :x="fx(Math.min(p.fa, p.fb)) - 3" :y="SMID - SAMP - 4"
        :width="fx(Math.abs(p.fa - p.fb)) - fx(0) + 6" :height="2 * SAMP + 8" fill="var(--vp-c-danger-1)" fill-opacity="0.16" />
      <rect v-for="p in shared" :key="'s' + p.k" :x="fx(p.fa) - 7" :y="SMID - SAMP - 4" width="14" :height="2 * SAMP + 8"
        fill="var(--vp-c-green-1, #2e9d5b)" fill-opacity="0.2" />
      <g v-for="k in H" :key="'a' + k">
        <line :x1="fx(k * F)" :y1="SMID" :x2="fx(k * F)" :y2="SMID - SAMP / k" stroke="var(--lg-onset)" stroke-width="3" />
        <text :x="fx(k * F)" :y="SMID - SAMP / k - 6" font-size="11" text-anchor="middle" fill="var(--lg-onset)">{{ k }}f</text>
      </g>
      <g v-for="k in H" :key="'b' + k">
        <line :x1="fx(k * g)" :y1="SMID" :x2="fx(k * g)" :y2="SMID + SAMP / k" stroke="var(--lg-latent)" stroke-width="3" />
        <text :x="fx(k * g)" :y="SMID + SAMP / k + 14" font-size="11" text-anchor="middle" fill="var(--lg-latent)">{{ k }}g</text>
      </g>
      <g v-for="(hz, m) in hzTicks" :key="hz">
        <text :x="fx(hz)" :y="SH - 4" font-size="12" text-anchor="middle" fill="var(--vp-c-text-3)">{{ hz }}{{ m === hzTicks.length - 1 ? ' Hz' : '' }}</text>
      </g>
    </svg>
    <svg v-if="!curve" :viewBox="`0 0 ${W} ${TH}`" width="100%">
      <rect v-for="(t, m) in marks.slice(0, -1)" :key="'p' + m" v-show="m % 2 === 0" :x="sx(t)" :y="4" :width="sx(commonT) - sx(0)" :height="TH - 26"
        fill="var(--lg-onset)" fill-opacity="0.08" />
      <line v-for="(t, m) in marks" :key="'m' + m" :x1="sx(t)" :y1="4" :x2="sx(t)" :y2="TH - 22" stroke="var(--lg-onset)" stroke-width="1.5" />
      <path :d="sumPath" fill="none" stroke="var(--vp-c-text-1)" stroke-width="1.6" />
      <text :x="PL" :y="TH - 4" font-size="12" fill="var(--vp-c-text-3)">the sum over 40 ms<template v-if="frac"> · it repeats every {{ frac.q }} period{{ frac.q > 1 ? 's' : '' }} of f</template><template v-else> · no short common period</template></text>
    </svg>
    <svg v-else :viewBox="`0 0 ${W} ${CH}`" width="100%" style="cursor:pointer" @click="pick">
      <line :x1="rx(RMIN)" :y1="CH - CB" :x2="rx(RMAX)" :y2="CH - CB" stroke="var(--lg-grid)" />
      <g v-for="tk in ticks" :key="tk.label">
        <line :x1="rx(tk.r)" :y1="CT" :x2="rx(tk.r)" :y2="CH - CB + 5" stroke="var(--vp-c-divider)" />
        <text :x="rx(tk.r)" :y="CH - CB + 19" font-size="12" text-anchor="middle" fill="var(--vp-c-text-2)">{{ tk.label }}</text>
      </g>
      <path :d="curvePath" fill="none" stroke="var(--vp-c-text-1)" stroke-width="2" />
      <line :x1="rx(r)" :y1="CT" :x2="rx(r)" :y2="CH - CB" stroke="var(--lg-latent)" stroke-width="1.5" stroke-dasharray="4 3" />
      <circle :cx="rx(r)" :cy="cy(cost(r))" r="5.5" fill="var(--lg-latent)" />
      <text :x="W - PR" :y="CH - 2" font-size="12" text-anchor="end" fill="var(--vp-c-text-3)">ratio ρ (click to choose)</text>
      <text :x="PL" :y="CT + 2" font-size="12" font-style="italic" fill="var(--vp-c-text-2)">c(ρ)</text>
    </svg>
    <div class="caption" v-if="!curve">Blue, upward: the components of the first sound. Orange, downward: those of the second.
      Green: two lines at the same frequency, they add. Red: two lines close but distinct, they clash. Below: the sum
      of the two sounds, with its common period when there is one.</div>
    <div class="caption" v-else>Top: the two spectra, as before. Bottom: the cost c(ρ) for every ratio between 1/2 and 2.
      It is low where lines coincide and high where they are close but distinct. H is the number of components of each sound.</div>
  </div>
</template>

<style scoped>
button { margin: 0 3px; padding: 2px 10px; border: 1px solid var(--vp-c-divider); border-radius: 6px; font-size: 13px; }
button.active { border-color: var(--lg-onset); color: var(--lg-onset); font-weight: 700; }
</style>
