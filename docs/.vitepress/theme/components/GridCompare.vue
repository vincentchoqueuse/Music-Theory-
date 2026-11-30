<script setup lang="ts">
// Three ways to place sounds in one doubling (one turn of the circle), and one test: from each
// sound, is the sound exactly 3/2 (or 5/4) above also in the set? Error = distance from that target
// to the nearest sound of the set, in thousandths of a doubling (latentgrid.sound.ratio_errors).
// Prop `only` locks the widget on one construction.
import { computed, ref, watch } from 'vue'
import { audio } from '../lib/grid'

const props = defineProps<{ only?: 'ratios' | 'chain' | 'equal'; start?: 'ratios' | 'chain' | 'equal' }>()
const FIFTH = Math.log2(3 / 2)
const tested = [{ label: '3/2', value: 3 / 2 }, { label: '5/4', value: 5 / 4 }]
const rho = ref(0)
const ALPHA = computed(() => Math.log2(tested[rho.value].value))
const modes = [
  { key: 'ratios', label: 'simple ratios' },
  { key: 'chain', label: 'chain of 3/2' },
  { key: 'equal', label: 'equal steps' },
] as const
const mode = ref<'ratios' | 'chain' | 'equal'>(props.only ?? props.start ?? 'ratios')
const count = ref(12)
const start = ref(0)
const JUST = [1, 9 / 8, 5 / 4, 4 / 3, 3 / 2, 5 / 3, 15 / 8]
const names = ['1', '9/8', '5/4', '4/3', '3/2', '5/3', '15/8']

const points = computed(() => {
  const raw = mode.value === 'ratios' ? JUST.map(Math.log2)
    : mode.value === 'chain' ? Array.from({ length: count.value }, (_, n) => (n * FIFTH) % 1)
      : Array.from({ length: count.value }, (_, n) => n / count.value)
  return raw.sort((a, b) => a - b)
})
watch(points, (p) => { if (start.value >= p.length) start.value = 0 })
const cyc = (d: number) => d - Math.floor(d + 0.5)
const tests = computed(() => points.value.map((v) => {
  const target = (v + ALPHA.value) % 1
  let best = 0
  points.value.forEach((w, m) => { if (Math.abs(cyc(w - target)) < Math.abs(cyc(points.value[best] - target))) best = m })
  return { v, target, best, err: 1000 * cyc(points.value[best] - target) }
}))
const cur = computed(() => tests.value[Math.min(start.value, tests.value.length - 1)])
const exact = computed(() => tests.value.filter((t) => Math.abs(t.err) < 0.05).length)
const worst = computed(() => Math.max(...tests.value.map((t) => Math.abs(t.err))))

const W = 640, H = 330, CX = 165, CY = 168, R = 112
const ang = (turn: number) => 2 * Math.PI * turn - Math.PI / 2
const at = (turn: number, r: number) => ({ x: CX + r * Math.cos(ang(turn)), y: CY + r * Math.sin(ang(turn)) })
// bars
const BX = 350, BW = W - BX - 14, BT = 40, BB = H - 46, CAP = 160
const bw = computed(() => BW / tests.value.length)
const bh = (e: number) => Math.max(1.5, (Math.min(Math.abs(e), CAP) / CAP) * (BB - BT))

function voice(ctx: AudioContext, hz: number, t: number) {
  const imag = new Float32Array(7), real = new Float32Array(7)
  for (let k = 1; k <= 6; k++) imag[k] = 1 / k
  const o = ctx.createOscillator(), g = ctx.createGain()
  o.setPeriodicWave(ctx.createPeriodicWave(real, imag)); o.frequency.value = hz
  g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(0.14, t + 0.03)
  g.gain.setValueAtTime(0.14, t + 1.9); g.gain.linearRampToValueAtTime(0, t + 2.1)
  o.connect(g).connect(ctx.destination); o.start(t); o.stop(t + 2.15)
}
function play(onSet: boolean) {
  const ctx = audio(), t = ctx.currentTime + 0.02
  const f = 220 * Math.pow(2, cur.value.v)
  voice(ctx, f, t)
  voice(ctx, f * tested[rho.value].value * (onSet ? Math.pow(2, cur.value.err / 1000) : 1), t)
}
</script>

<template>
  <div class="lg-widget">
    <div class="controls">
      <template v-if="!only"><button v-for="m in modes" :key="m.key" :class="{ active: m.key === mode }" @click="mode = m.key">{{ m.label }}</button></template>
      <span>tested ratio <button v-for="(t, c) in tested" :key="t.label" :class="{ active: c === rho }" @click="rho = c">{{ t.label }}</button></span>
      <label v-if="mode !== 'ratios'">number of sounds
        <input type="range" :min="mode === 'chain' ? 2 : 5" :max="mode === 'chain' ? 12 : 24" step="1" v-model.number="count" style="width:120px" /> {{ count }}</label>
    </div>
    <div class="controls">
      <button @click="play(false)">▶ exact {{ tested[rho].label }}</button>
      <button @click="play(true)">▶ nearest sound of the set</button>
      <span class="readout">sounds whose {{ tested[rho].label }} is in the set: {{ exact }} of {{ tests.length }} · largest error: {{ worst.toFixed(1) }}</span>
    </div>
    <svg :viewBox="`0 0 ${W} ${H}`" width="100%">
      <circle :cx="CX" :cy="CY" :r="R" fill="none" stroke="var(--lg-grid)" stroke-width="1.5" />
      <!-- the exact ratio above the chosen sound, and the nearest sound of the set -->
      <line :x1="at(cur.v, R).x" :y1="at(cur.v, R).y" :x2="at(cur.target, R).x" :y2="at(cur.target, R).y" stroke="var(--lg-latent)" stroke-width="1.5" stroke-dasharray="5 4" />
      <line :x1="at(cur.target, R - 16).x" :y1="at(cur.target, R - 16).y" :x2="at(cur.target, R + 16).x" :y2="at(cur.target, R + 16).y" stroke="var(--lg-latent)" stroke-width="3" />
      <g v-for="(t, m) in tests" :key="m" style="cursor:pointer" @click="start = m">
        <circle :cx="at(t.v, R).x" :cy="at(t.v, R).y" r="13" fill="transparent" />
        <circle :cx="at(t.v, R).x" :cy="at(t.v, R).y" :r="m === start ? 8 : 5.5"
          :fill="m === start ? 'var(--vp-c-text-1)' : 'var(--lg-onset)'" :stroke="m === cur.best ? 'var(--lg-latent)' : 'none'" stroke-width="3" />
        <text v-if="mode === 'ratios'" :x="at(t.v, R + 24).x" :y="at(t.v, R + 24).y + 4" font-size="12" text-anchor="middle" fill="var(--vp-c-text-2)">{{ names[m] }}</text>
      </g>
      <text :x="CX" :y="CY - 6" font-size="12" text-anchor="middle" fill="var(--vp-c-text-2)">error from the chosen sound</text>
      <text :x="CX" :y="CY + 16" font-size="17" font-weight="700" text-anchor="middle" :fill="Math.abs(cur.err) < 0.05 ? 'var(--lg-onset)' : 'var(--lg-latent)'">{{ Math.abs(cur.err).toFixed(1) }}</text>
      <text :x="CX" :y="H - 6" font-size="12" text-anchor="middle" fill="var(--vp-c-text-3)">one turn = one doubling · click a sound</text>
      <!-- error of the tested ratio from each sound -->
      <text :x="BX" :y="20" font-size="12" fill="var(--vp-c-text-2)">error of the {{ tested[rho].label }} from each sound</text>
      <line :x1="BX" :y1="BB" :x2="BX + BW" :y2="BB" stroke="var(--lg-grid)" />
      <g v-for="(t, m) in tests" :key="'b' + m" style="cursor:pointer" @click="start = m">
        <rect :x="BX + m * bw" :y="BT" :width="bw" :height="BB - BT" fill="transparent" />
        <rect :x="BX + m * bw + bw * 0.15" :y="BB - bh(t.err)" :width="bw * 0.7" :height="bh(t.err)"
          :fill="Math.abs(t.err) < 0.05 ? 'var(--lg-onset)' : 'var(--lg-latent)'" :opacity="m === start ? 1 : 0.55" />
        <text v-if="tests.length <= 12" :x="BX + (m + 0.5) * bw" :y="BB - bh(t.err) - 5" font-size="11" text-anchor="middle" fill="var(--vp-c-text-2)">{{ Math.abs(t.err).toFixed(1) }}</text>
      </g>
      <text :x="BX + BW" :y="BB + 18" font-size="12" text-anchor="end" fill="var(--vp-c-text-3)">sounds in rising order · thousandths of a doubling</text>
    </svg>
    <div class="caption">Left: the sounds of the set on one doubling. White: the chosen sound. Orange mark: the sound exactly
      {{ tested[rho].label }} above it; orange ring: the nearest sound of the set. Right: the same error from every sound of the set.</div>
  </div>
</template>

<style scoped>
button { margin: 0 3px; padding: 2px 10px; border: 1px solid var(--vp-c-divider); border-radius: 6px; font-size: 13px; }
button.active { border-color: var(--lg-onset); color: var(--lg-onset); font-weight: 700; }
</style>
