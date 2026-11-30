<script setup lang="ts">
// Chord progressions as continuous trajectories of a latent phase theta on the
// circle of diatonic chords; the chord heard is the projection of theta.
import { computed, nextTick, onBeforeUnmount, ref, watch } from 'vue'
import PatternStrip from './PatternStrip.vue'
import { audio, evenLatent, mod, project, tone } from '../lib/grid'

const props = withDefaults(defineProps<{ preset?: string }>(), { preset: '0 1 2 5 0' })
const N = 7
const MAJ = [0, 2, 4, 5, 7, 9, 11]
const PC = ['C', 'D♭', 'D', 'E♭', 'E', 'F', 'F♯', 'G', 'A♭', 'A', 'B♭', 'B']
const ROMAN = ['I', 'ii', 'iii', 'IV', 'V', 'vi', 'vii°']
const NAME3 = ['C', 'Dm', 'Em', 'F', 'G', 'Am', 'B°']
const NAME4 = ['Cmaj7', 'Dm7', 'Em7', 'Fmaj7', 'G7', 'Am7', 'Bø7']
const FUNC: Record<number, 'A' | 'B' | 'C'> = { 0: 'A', 2: 'A', 5: 'A', 1: 'B', 3: 'B', 4: 'C', 6: 'C' } // by root degree
const FCOL = { A: 'var(--lg-onset)', B: '#3aa776', C: 'var(--lg-latent)' }

// presets: stored in the traditional notation (root degrees), displayed as cells c
const PRESETS: [string, string][] = [
  ['I vi IV V I', "'50s"], ['I IV V I', 'authentic cadence'], ['ii V I', 'ii–V–I'],
  ['I IV vii° iii vi ii V I', 'circle of fifths'], ['I V vi iii IV I IV V I', 'Pachelbel'],
  ['IV V iii vi IV', 'royal road'], ['I V vi IV I', 'pop axis'], ['I IV I', 'plagal'], ['I V IV I', 'rock cadence'],
  ['I IV I V IV I', 'blues skeleton'], ['vi V IV iii', 'Andalusian (natural)'],
  ['I vi IV ii vii° V iii I', 'descending thirds'],
]
const presetIdx = ref(0)
const text = ref(props.preset)
const k = ref(3)

// ---------------------------------------------------------------- latent circle (exact)
const period = computed(() => N / k.value)
const events = computed(() => {
  const s = new Set<number>()
  for (let j = 0; j < k.value; j++) for (let m = 0; m < N; m++) s.add(+mod(m + 0.5 - (j * N) / k.value, period.value).toFixed(9))
  return [...s].sort((a, b) => a - b)
})
const centres = computed(() => events.value.map((a, i) => (a + (events.value[i + 1] ?? events.value[0] + period.value)) / 2))
const degreesAt = (th: number) => project(evenLatent(k.value, N, th), N).grid
function rootOf(ds: number[]): number | null {
  const set = new Set(ds)
  for (const r of set) {
    let ok = true
    for (let j = 0; j < set.size; j++) if (!set.has(mod(r + 2 * j, N))) ok = false
    if (ok) return r
  }
  return null
}
// cycle: circle position -> root degree, and its theta centre
const cycle = computed(() => centres.value.map((c) => ({ c, root: rootOf(degreesAt(c)) as number })))
const posOfRoot = computed(() => Object.fromEntries(cycle.value.map((x, i) => [x.root, i])))
const L = computed(() => cycle.value.length)
// cell index c: position on the circle counted from the chord {0, 2, 4, ...} (c = 0)
const i0 = computed(() => cycle.value.findIndex((x) => x.root === 0))
const cellIdx = (i: number) => mod(i - i0.value, L.value)
const idxOfCell = (c: number) => mod(c + i0.value, L.value)
const ARC3: Record<number, 'A' | 'B' | 'C'> = { 6: 'A', 0: 'A', 1: 'A', 2: 'B', 3: 'B', 4: 'C', 5: 'C' }
const arcOf = (i: number) => (k.value === 3 ? ARC3[cellIdx(i)] : FUNC[cycle.value[mod(i, L.value)].root])
const romanToRoot = (t: string) => ROMAN.findIndex((r) => r.replace('°', '').toLowerCase() === t.replace('°', '').toLowerCase())
const cellsText = (roots: number[]) => roots.map((r) => cellIdx(posOfRoot.value[r])).join(' ')

// ---------------------------------------------------------------- the progression
// input: cells (0..6) or, as a translation, Roman numerals
const roots = computed(() => text.value.trim().split(/[\s,–]+/).map((t) => {
  if (/^-?\d+$/.test(t)) return cycle.value[idxOfCell(mod(+t, L.value))].root
  return romanToRoot(t)
}).filter((i) => i >= 0))
const steps = computed(() => {
  const P = roots.value.map((r) => posOfRoot.value[r])
  return P.slice(1).map((b, i) => { const d = mod(b - P[i], L.value); return d > L.value / 2 ? d - L.value : d })
})
const winding = computed(() => steps.value.reduce((a, b) => a + b, 0) / L.value)
const unwrapped = computed(() => {
  const out = [posOfRoot.value[roots.value[0]] ?? 0]
  steps.value.forEach((s) => out.push(out[out.length - 1] + s))
  return out
})
// theta of circle position p (unwrapped): centre of its cell
const stepTheta = computed(() => period.value / L.value)
const thetaOf = (u: number) => cycle.value[mod(u, L.value)].c + Math.floor(u / L.value) * period.value

// time: each chord lasts 1 unit; theta glides to the next chord during the last GLIDE of the unit
const GLIDE = 0.45
function thetaAt(t: number): number {
  const u = unwrapped.value
  if (!u.length) return 0
  const i = Math.min(Math.floor(t), u.length - 1)
  const f = t - i
  if (i >= u.length - 1 || f < 1 - GLIDE) return thetaOf(u[i])
  const g = (f - (1 - GLIDE)) / GLIDE
  const e = g * g * (3 - 2 * g) // smooth
  return thetaOf(u[i]) + e * (thetaOf(u[i + 1]) - thetaOf(u[i]))
}
const time = ref(0)
const theta = computed(() => thetaAt(time.value))
const current = computed(() => degreesAt(theta.value))
const currentRoot = computed(() => rootOf(current.value))
const pattern = computed(() => { const p = new Array(12).fill(0); current.value.forEach((d) => (p[MAJ[d]] = 1)); return p })

// ---------------------------------------------------------------- drawing: circle
const S = 300, C = S / 2, R = 112
const angOfPos = (p: number) => (2 * Math.PI * p) / L.value - Math.PI / 2
const pt = (a: number, r: number) => ({ x: C + r * Math.cos(a), y: C + r * Math.sin(a) })
// position on the circle of a continuous theta: interpolate between cell centres
function angOfTheta(th: number) {
  const per = period.value
  const t0 = mod(th, per)
  const cs = cycle.value.map((x) => x.c)
  for (let i = 0; i < cs.length; i++) {
    const a = cs[i], b = i + 1 < cs.length ? cs[i + 1] : cs[0] + per
    let tt = t0
    if (tt < a) tt += per
    if (tt >= a && tt < b) return angOfPos(i + (tt - a) / (b - a))
  }
  return angOfPos(0)
}
function cellPath(i: number) {
  const a0 = angOfPos(i - 0.5) + 0.02, a1 = angOfPos(i + 0.5) - 0.02
  const o0 = pt(a0, R + 22), o1 = pt(a1, R + 22), i1 = pt(a1, R - 22), i0 = pt(a0, R - 22)
  return `M${o0.x},${o0.y} A${R + 22},${R + 22} 0 0 1 ${o1.x},${o1.y} L${i1.x},${i1.y} A${R - 22},${R - 22} 0 0 0 ${i0.x},${i0.y} Z`
}
const names = computed(() => (k.value === 3 ? NAME3 : NAME4))
const currentIdx = computed(() => (currentRoot.value === null ? -1 : posOfRoot.value[currentRoot.value]))

// ---------------------------------------------------------------- drawing: unwrapped theta(t)
const W = 420, H = 230, PL = 60, PR = 10, PT = 10, PB = 26
const T = computed(() => Math.max(1, roots.value.length))
const uMin = computed(() => Math.min(...unwrapped.value) - 1)
const uMax = computed(() => Math.max(...unwrapped.value) + 1)
const tx = (t: number) => PL + (t / T.value) * (W - PL - PR)
const uy = (u: number) => PT + ((uMax.value - u) / Math.max(1, uMax.value - uMin.value)) * (H - PT - PB)
// continuous latent in "position units": theta / stepTheta relative to unwrapped[0]
function uOfTheta(th: number) { return unwrapped.value[0] + (th - thetaOf(unwrapped.value[0])) / stepTheta.value }
const latentPath = computed(() => {
  let d = ''
  const n = 300
  for (let i = 0; i <= n; i++) {
    const t = (i / n) * (T.value - 1e-6)
    d += `${i ? 'L' : 'M'}${tx(t).toFixed(1)},${uy(uOfTheta(thetaAt(t))).toFixed(1)}`
  }
  return d
})
const yTicks = computed(() => { const out = []; for (let u = Math.ceil(uMin.value); u <= Math.floor(uMax.value); u++) out.push(u); return out })

// ---------------------------------------------------------------- playback
let raf = 0, t0 = 0
const playing = ref(false)
const BEAT = 1.1
function play() {
  if (playing.value) { stop(); return }
  const a = audio()
  const start = a.currentTime + 0.05
  roots.value.forEach((r, i) => {
    const at = start + i * BEAT
    for (let j = 0; j < k.value; j++) {
      const pc = MAJ[mod(r + 2 * j, N)]
      tone(at, 60 + MAJ[r] + mod(pc - MAJ[r], 12) - (MAJ[r] > 5 ? 12 : 0), BEAT * 0.95, 0.1) // close position above the root
    }
    tone(at, 36 + MAJ[r], BEAT * 0.95, 0.14) // bass
  })
  playing.value = true
  t0 = performance.now() + 50
  const tick = () => {
    const t = (performance.now() - t0) / 1000 / BEAT
    time.value = Math.max(0, Math.min(t, T.value - 1e-6))
    if (t < T.value) raf = requestAnimationFrame(tick)
    else stop()
  }
  raf = requestAnimationFrame(tick)
}
function stop() { cancelAnimationFrame(raf); playing.value = false }
onBeforeUnmount(stop)
// the chords themselves (root degrees), independent of the cell numbering of the current k
const source = ref<number[]>([])
function loadPreset() { source.value = PRESETS[presetIdx.value][0].split(' ').map(romanToRoot); text.value = cellsText(source.value); time.value = 0 }
function onType() { source.value = roots.value }
// changing k renumbers the cells: keep the same chords, rewrite their cells
watch(k, async () => { await nextTick(); text.value = cellsText(source.value) })
watch(roots, (r) => { if (!source.value.length) source.value = r }, { immediate: true })
</script>

<template>
  <div class="lg-widget">
    <div class="controls">
      <label>path c₀ c₁ …
        <select v-model.number="presetIdx" @change="loadPreset">
          <option v-for="([rom, nm], i) in PRESETS" :key="i" :value="i">{{ cellsText(rom.split(' ').map(romanToRoot)) }}   ({{ nm }})</option>
        </select>
      </label>
      <label>or type cells <input v-model="text" @input="onType" style="width:150px;border:1px solid var(--vp-c-divider);border-radius:6px;padding:2px 6px;background:var(--vp-c-bg)" /></label>
      <label><i>K</i> = <select v-model.number="k"><option :value="3">3</option><option :value="4">4</option></select> notes in <i>N</i> = 7</label>
      <button @click="play">{{ playing ? '■ stop' : '▶ play' }}</button>
    </div>
    <div class="controls">
      <label>time <input type="range" min="0" :max="T - 0.001" step="0.001" v-model.number="time" style="width:260px" /></label>
      <span class="readout">θ = {{ theta.toFixed(2) }} · cell <b>c = {{ currentIdx >= 0 ? cellIdx(currentIdx) : '—' }}</b>, ℳ₃ = {{ '{' + current.join(', ') + '}' }}
        <span style="color:var(--vp-c-text-3)">({{ currentRoot !== null ? ROMAN[currentRoot] + ' · ' + names[currentRoot] : '' }})</span></span>
    </div>
    <div style="display:flex;flex-wrap:wrap;gap:12px;justify-content:center;align-items:center">
      <svg :viewBox="`0 0 ${S} ${S}`" :width="S" :height="S">
        <g v-for="(cell, i) in cycle" :key="i">
          <path :d="cellPath(i)" :fill="FCOL[arcOf(i)]" :fill-opacity="currentRoot === cell.root ? 0.55 : 0.14"
            :stroke="FCOL[arcOf(i)]" />
          <text :x="pt(angOfPos(i), R).x" :y="pt(angOfPos(i), R).y + 1" font-size="15" font-weight="700" text-anchor="middle"
            fill="var(--vp-c-text-1)">{{ cellIdx(i) }}</text>
          <text :x="pt(angOfPos(i), R).x" :y="pt(angOfPos(i), R).y + 14" font-size="8.5" text-anchor="middle"
            fill="var(--vp-c-text-3)">{{ ROMAN[cell.root] }} · {{ names[cell.root] }}</text>
        </g>
        <circle :cx="pt(angOfTheta(theta), R - 36).x" :cy="pt(angOfTheta(theta), R - 36).y" r="7" fill="var(--lg-latent)" />
        <line :x1="C" :y1="C" :x2="pt(angOfTheta(theta), R - 36).x" :y2="pt(angOfTheta(theta), R - 36).y" stroke="var(--lg-latent)" />
        <text :x="C" :y="C - 6" font-size="11" text-anchor="middle" fill="var(--vp-c-text-2)">winding</text>
        <text :x="C" :y="C + 12" font-size="18" font-weight="700" text-anchor="middle" fill="var(--vp-c-text-1)">{{ winding >= 0 ? '+' : '' }}{{ Number.isInteger(winding) ? winding : winding.toFixed(2) }}</text>
        <text :x="C" :y="C + 28" font-size="10" text-anchor="middle" fill="var(--vp-c-text-3)">turns</text>
      </svg>
      <svg :viewBox="`0 0 ${W} ${H}`" :width="W" :height="H">
        <g v-for="u in yTicks" :key="'y' + u">
          <line :x1="PL" :y1="uy(u)" :x2="W - PR" :y2="uy(u)" stroke="var(--vp-c-divider)" stroke-width="0.6" />
          <text :x="PL - 6" :y="uy(u) + 4" font-size="11" text-anchor="end" :fill="FCOL[arcOf(u)]">c̃ = {{ u - i0 }}</text>
        </g>
        <g v-for="(u, i) in unwrapped" :key="'s' + i">
          <line :x1="tx(i)" :y1="uy(u)" :x2="tx(i + 1)" :y2="uy(u)" stroke="var(--lg-onset)" stroke-width="5" stroke-opacity="0.45" />
          <text :x="tx(i + 0.5)" :y="H - 8" font-size="11" text-anchor="middle" fill="var(--vp-c-text-2)">{{ cellIdx(u) }}</text>
        </g>
        <path :d="latentPath" fill="none" stroke="var(--lg-latent)" stroke-width="2" />
        <line :x1="tx(time)" :y1="PT" :x2="tx(time)" :y2="H - PB" stroke="var(--vp-c-text-3)" stroke-dasharray="3 3" />
        <circle :cx="tx(time)" :cy="uy(uOfTheta(theta))" r="5" fill="var(--lg-latent)" />
      </svg>
    </div>
    <PatternStrip :pattern="pattern" kind="keyboard" />
    <div class="readout">
      <div>cells c      {{ unwrapped.map((u) => cellIdx(u)).join('  ') }}</div>
      <div>steps Δc     {{ steps.map((s) => (s > 0 ? '+' : '') + s).join('  ') }}      w = {{ Number.isInteger(winding) ? winding : winding.toFixed(2) }}</div>
      <div>arcs         {{ unwrapped.map((u) => arcOf(u)).join(' → ') }}</div>
      <div style="color:var(--vp-c-text-3)">traditional  {{ roots.map((r) => ROMAN[r]).join(' ') }}</div>
    </div>
    <div class="caption">Left: the latent circle θ ∈ ℝ/(7/{{ k }})ℤ cut into {{ L }} cells c (arcs A blue, B green,
      C orange); the orange point is θ. Right: the lift c̃(t) of θ over time (orange, continuous) and its projection, the
      cell c (blue bars). During each glide θ crosses the cells in between, and one element of ℳ₃ moves by one degree at
      each crossing. Small grey labels: the traditional names (Roman numeral · chord in C major).</div>
  </div>
</template>
