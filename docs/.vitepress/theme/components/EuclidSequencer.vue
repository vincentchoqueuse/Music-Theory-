<script setup lang="ts">
import { onBeforeUnmount, ref } from 'vue'
import { audio, bjorklund, rotate, toString } from '../lib/grid'

// rows are voices v1…v4; `name` is only the sound they are given (shown as a grey translation)
interface Row { name: string; k: number; r: number; freq: number; dur: number; gain: number }
const n = ref(16)
const bpm = ref(110)
const rows = ref<Row[]>([
  { name: 'kick', k: 4, r: 0, freq: 60, dur: 0.25, gain: 0.9 },
  { name: 'snare', k: 2, r: 4, freq: 220, dur: 0.12, gain: 0.35 },
  { name: 'clave', k: 5, r: 0, freq: 2400, dur: 0.05, gain: 0.25 },
  { name: 'hat', k: 7, r: 0, freq: 8000, dur: 0.03, gain: 0.12 },
])
const pat = (row: Row) => rotate(bjorklund(Math.min(row.k, n.value), n.value), row.r)

const playing = ref(false)
const pos = ref(-1)
let timer: ReturnType<typeof setInterval> | undefined
let next = 0, step = 0

function hit(row: Row, t: number) {
  const a = audio()
  const o = a.createOscillator(), g = a.createGain()
  o.type = row.name === 'kick' ? 'sine' : 'square'
  o.frequency.setValueAtTime(row.freq * (row.name === 'kick' ? 2.5 : 1), t)
  o.frequency.exponentialRampToValueAtTime(row.freq, t + 0.05)
  g.gain.setValueAtTime(row.gain, t)
  g.gain.exponentialRampToValueAtTime(0.001, t + row.dur)
  o.connect(g).connect(a.destination)
  o.start(t); o.stop(t + row.dur + 0.02)
}
function tick() {
  const a = audio()
  const dt = 60 / bpm.value / 4
  while (next < a.currentTime + 0.1) {
    const s = step % n.value
    rows.value.forEach((row) => pat(row)[s] && hit(row, next))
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
  <div class="lg-widget">
    <div class="controls">
      <button @click="toggle">{{ playing ? '■ stop' : '▶ play' }}</button>
      <label><i>N</i> <input type="range" min="4" max="24" v-model.number="n" /> {{ n }}</label>
      <label>tempo <input type="range" min="60" max="180" v-model.number="bpm" /> {{ bpm }} bpm</label>
    </div>
    <div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;display:table;margin:0">
      <tr v-for="(row, v) in rows" :key="row.name">
        <td style="width:90px;white-space:nowrap">v{{ v + 1 }} <span class="tr">({{ row.name }})</span></td>
        <td style="white-space:nowrap"><i>K</i> <input type="range" min="0" :max="n" v-model.number="row.k" style="width:64px" /> {{ Math.min(row.k, n) }}</td>
        <td style="white-space:nowrap">rotation <input type="range" min="0" :max="n - 1" v-model.number="row.r" style="width:64px" /> {{ row.r }}</td>
        <td>
          <div style="display:flex;gap:2px">
            <span v-for="(b, t) in pat(row)" :key="t" :style="{
              width: '10px', height: '18px', flex: 'none', borderRadius: '3px',
              background: b ? 'var(--lg-onset)' : 'var(--vp-c-bg)',
              border: '1px solid ' + (t === pos ? 'var(--lg-latent)' : 'var(--vp-c-divider)'),
              outline: t === pos ? '2px solid var(--lg-latent)' : 'none' }" />
          </div>
        </td>
      </tr>
    </table></div>
    <div class="caption">Each row v is the Euclidean pattern x[n] = E(K, N), rotated by "rotation" steps. Try v1 with K = 6, i.e. E(6,16) = E(3,8)×2; v3 = E(5,16) rotated by 10; v4 with K = 9… <span class="tr">(E(3,8): tresillo; E(5,16) rotated by 10: bossa nova)</span></div>
  </div>
</template>

<style scoped>
.tr { color: var(--vp-c-text-3); font-size: 0.85em; }
</style>
