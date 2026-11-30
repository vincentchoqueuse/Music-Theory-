<script setup lang="ts">
// A periodic sound s(t) = Σ a[k] sin(2π k f t), k = 1..H. Top: the signal over 20 ms, one period
// shaded. With `spectrum`: the lines a[k] at the frequencies k f, each one can be heard alone.
import { computed, onBeforeUnmount, ref, watch } from 'vue'
import { audio } from '../lib/grid'

const props = defineProps<{ spectrum?: boolean }>()

const shapes = [
  { label: 'sawtooth', amp: (k: number) => 1 / k },
  { label: 'square', amp: (k: number) => (k % 2 ? 1 / k : 0) },
  { label: 'sinusoid', amp: (k: number) => (k === 1 ? 1 : 0) },
]
const HMAX = 10
const sel = ref(0)
const pos = ref(1) // f = 110 · 2^pos
const H = ref(props.spectrum ? 6 : HMAX)
const f = computed(() => 110 * Math.pow(2, pos.value))
const a = computed(() => Array.from({ length: HMAX }, (_, m) => (m < H.value ? shapes[sel.value].amp(m + 1) : 0)))

const DUR = 0.02
const W = 640, PL = 16, PR = 16, TH = 150, MID = 74, AMP = 50
const SH = 150 // spectrum panel
const FMAX = 4600
const sx = (t: number) => PL + (t / DUR) * (W - PL - PR)
const fx = (hz: number) => PL + (hz / FMAX) * (W - PL - PR)
const s = (t: number) => a.value.reduce((acc, ak, m) => acc + ak * Math.sin(2 * Math.PI * (m + 1) * f.value * t), 0)
const peak = computed(() => {
  let p = 0
  for (let m = 0; m < 400; m++) p = Math.max(p, Math.abs(s(m / 400 / f.value)))
  return p || 1
})
const path = computed(() => {
  let d = ''
  for (let m = 0; m <= 900; m++) {
    const t = (DUR * m) / 900
    d += `${m ? 'L' : 'M'}${sx(t).toFixed(1)},${(MID - (AMP * s(t)) / peak.value).toFixed(1)} `
  }
  return d
})
const lines = computed(() => a.value.map((ak, m) => ({ k: m + 1, hz: (m + 1) * f.value, ak })).filter((l) => l.k <= H.value))
const heard = ref(0) // harmonic being played alone, 0 = none

function envelope(g: GainNode, t: number, level: number, dur: number) {
  g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(level, t + 0.02)
  g.gain.setValueAtTime(level, t + dur - 0.1); g.gain.linearRampToValueAtTime(0, t + dur)
}
// continuous sound: it follows f, H and the shape while it plays
let osc: OscillatorNode | null = null, gain: GainNode | null = null
const playing = ref(false)
function wave(ctx: AudioContext) {
  const imag = new Float32Array(HMAX + 1), real = new Float32Array(HMAX + 1)
  a.value.forEach((ak, m) => (imag[m + 1] = ak))
  return ctx.createPeriodicWave(real, imag)
}
function stop() {
  if (osc && gain) {
    const t = audio().currentTime
    gain.gain.cancelScheduledValues(t); gain.gain.setTargetAtTime(0, t, 0.02); osc.stop(t + 0.2)
  }
  osc = null; gain = null; playing.value = false
}
function play() {
  if (playing.value) return stop()
  const ctx = audio(), t = ctx.currentTime
  osc = ctx.createOscillator(); gain = ctx.createGain()
  osc.setPeriodicWave(wave(ctx)); osc.frequency.value = f.value
  gain.gain.setValueAtTime(0, t); gain.gain.setTargetAtTime(0.2, t, 0.02)
  osc.connect(gain).connect(ctx.destination); osc.start(t)
  playing.value = true
}
watch(f, (hz) => osc?.frequency.setTargetAtTime(hz, audio().currentTime, 0.01))
watch(a, () => osc?.setPeriodicWave(wave(audio())))
onBeforeUnmount(stop)
function playOne(k: number) {
  const ctx = audio(), t = ctx.currentTime + 0.02
  const o = ctx.createOscillator(), g = ctx.createGain()
  o.type = 'sine'; o.frequency.value = k * f.value
  envelope(g, t, 0.2 * Math.max(a.value[k - 1], 0.15), 0.8)
  o.connect(g).connect(ctx.destination); o.start(t); o.stop(t + 0.85)
  heard.value = k
  setTimeout(() => { if (heard.value === k) heard.value = 0 }, 850)
}
</script>

<template>
  <div class="lg-widget">
    <div class="controls">
      <span>shape</span>
      <button v-for="(sh, m) in shapes" :key="sh.label" :class="{ active: m === sel }" @click="sel = m">{{ sh.label }}</button>
      <label><i>f</i> <input type="range" min="0" max="2" step="0.005" v-model.number="pos" style="width:170px" /></label>
      <label v-if="spectrum"><i>H</i> <input type="range" min="1" :max="HMAX" step="1" v-model.number="H" style="width:90px" /> {{ H }}</label>
      <button :class="{ active: playing }" @click="play">{{ playing ? '■ stop' : '▶ listen' }}</button>
    </div>
    <div class="readout">f = {{ f.toFixed(1) }} Hz   ·   T = 1 / f = {{ (1000 / f).toFixed(2) }} ms</div>
    <svg :viewBox="`0 0 ${W} ${TH}`" width="100%">
      <line :x1="PL" :y1="MID" :x2="W - PR" :y2="MID" stroke="var(--vp-c-divider)" />
      <rect :x="sx(0)" :y="MID - AMP - 6" :width="sx(1 / f) - sx(0)" :height="2 * AMP + 12" fill="var(--lg-onset)" fill-opacity="0.1" />
      <text :x="(sx(0) + sx(1 / f)) / 2" :y="MID - AMP - 10" font-size="13" font-style="italic" text-anchor="middle" fill="var(--lg-onset)">T</text>
      <path :d="path" fill="none" stroke="var(--lg-latent)" stroke-width="2" />
      <g v-for="ms in [0, 5, 10, 15, 20]" :key="ms">
        <line :x1="sx(ms / 1000)" :y1="TH - 22" :x2="sx(ms / 1000)" :y2="TH - 17" stroke="var(--vp-c-text-3)" />
        <text :x="sx(ms / 1000)" :y="TH - 4" font-size="12" text-anchor="middle" fill="var(--vp-c-text-3)">{{ ms }} ms</text>
      </g>
    </svg>
    <svg v-if="spectrum" :viewBox="`0 0 ${W} ${SH}`" width="100%">
      <line :x1="PL" :y1="SH - 34" :x2="W - PR" :y2="SH - 34" stroke="var(--lg-grid)" />
      <g v-for="hz in [0, 1000, 2000, 3000, 4000]" :key="hz">
        <line :x1="fx(hz)" :y1="SH - 34" :x2="fx(hz)" :y2="SH - 29" stroke="var(--vp-c-text-3)" />
        <text :x="fx(hz)" :y="SH - 16" font-size="12" text-anchor="middle" fill="var(--vp-c-text-3)">{{ hz }}</text>
      </g>
      <text :x="W - PR" :y="SH - 2" font-size="12" text-anchor="end" fill="var(--vp-c-text-3)">frequency (Hz)</text>
      <g v-for="l in lines" :key="l.k" style="cursor:pointer" @click="playOne(l.k)">
        <rect :x="fx(l.hz) - 9" :y="6" width="18" :height="SH - 40" fill="transparent" />
        <line :x1="fx(l.hz)" :y1="SH - 34" :x2="fx(l.hz)" :y2="SH - 34 - 92 * l.ak" :stroke="heard === l.k ? 'var(--lg-latent)' : 'var(--lg-onset)'" stroke-width="3" />
        <circle :cx="fx(l.hz)" :cy="SH - 34 - 92 * l.ak" :r="l.ak ? 4 : 2.5" :fill="heard === l.k ? 'var(--lg-latent)' : 'var(--lg-onset)'" />
        <text :x="fx(l.hz)" :y="SH - 34 - 92 * l.ak - 9" font-size="11" text-anchor="middle" fill="var(--vp-c-text-2)">{{ l.k }}f</text>
      </g>
    </svg>
    <div class="caption" v-if="!spectrum">A periodic sound over 20 milliseconds. Shaded: one period T. A higher frequency
      gives a shorter period and a higher sound.</div>
    <div class="caption" v-else>Top: the signal. Bottom: its components, one line of height a[k] at each frequency
      k f. Click a line to hear that component alone. H is the number of components kept.</div>
  </div>
</template>

<style scoped>
button { margin: 0 3px; padding: 2px 10px; border: 1px solid var(--vp-c-divider); border-radius: 6px; font-size: 13px; }
button.active { border-color: var(--lg-onset); color: var(--lg-onset); font-weight: 700; }
.readout { margin: 4px 0; }
</style>
