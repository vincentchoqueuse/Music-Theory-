<script setup lang="ts">
// One doubling as one turn, 12 sounds, two constructions from the same first sound (r = 0):
// chain of 3/2, v = n·log2(3/2) mod 1 with r = 7n mod 12, and 12 equal steps, v = r/12.
// Frequencies for q = 4: 440 · 2^(−9/12) · 2^v. Grey spokes: the 12 equal angles.
import { computed, ref } from 'vue'
import { audio } from '../lib/grid'

const props = defineProps<{ names?: boolean }>() // names: the name of the note is the main label (end of chapter 4)
const names = ['C', 'C♯', 'D', 'D♯', 'E', 'F', 'F♯', 'G', 'G♯', 'A', 'A♯', 'B']
const full = ['C', 'C♯ / D♭', 'D', 'D♯ / E♭', 'E', 'F', 'F♯ / G♭', 'G', 'G♯ / A♭', 'A', 'A♯ / B♭', 'B']
const french = ['do', 'do♯ / ré♭', 'ré', 'ré♯ / mi♭', 'mi', 'fa', 'fa♯ / sol♭', 'sol', 'sol♯ / la♭', 'la', 'la♯ / si♭', 'si']
const plain = [0, 2, 4, 5, 7, 9, 11]
const ALPHA = Math.log2(3 / 2)
const F0 = 440 * Math.pow(2, -9 / 12)
const mode = ref<'chain' | 'equal'>(props.names ? 'equal' : 'chain')
const sel = ref(props.names ? 9 : 7)
// position of the sound of remainder r, in doublings
const v = (r: number) => (mode.value === 'equal' ? r / 12 : (((7 * r) % 12) * ALPHA) % 1)
const freq = (r: number) => F0 * Math.pow(2, v(r))
const W = 640, H = 380, CX = 320, CY = 190, R = 118
const ang = (turn: number) => 2 * Math.PI * turn - Math.PI / 2
const at = (turn: number, rad: number) => ({ x: CX + rad * Math.cos(ang(turn)), y: CY + rad * Math.sin(ang(turn)) })
const anchor = (r: number) => (Math.cos(ang(r / 12)) > 0.3 ? 'start' : Math.cos(ang(r / 12)) < -0.3 ? 'end' : 'middle')
const spokes = Array.from({ length: 12 }, (_, r) => at(r / 12, R))
const steps = computed(() => Array.from({ length: 12 }, (_, r) => ({
  r, p: at(v(r), R), n: at(r / 12, anchor(r) === 'middle' ? R + 36 : R + 20), a: anchor(r),
  plain: plain.includes(r), shift: 1000 * (v(r) - r / 12),
})))
// distance from the sound that is exactly 3/2 above the selected one to the nearest sound of the set
const fifth = computed(() => {
  const target = (v(sel.value) + ALPHA) % 1
  let best = 1
  for (let r = 0; r < 12; r++) {
    let d = Math.abs(v(r) - target); d = Math.min(d, 1 - d)
    if (d < best) best = d
  }
  return 1000 * best
})

function tone(f: number, t: number, dur: number) {
  const ctx = audio()
  const o = ctx.createOscillator(), g = ctx.createGain()
  o.type = 'triangle'; o.frequency.value = f
  g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(0.22, t + 0.015)
  g.gain.setValueAtTime(0.22, t + dur - 0.08); g.gain.linearRampToValueAtTime(0, t + dur - 0.02)
  o.connect(g).connect(ctx.destination); o.start(t); o.stop(t + dur)
}
function play(r: number) {
  sel.value = r
  tone(freq(r), audio().currentTime + 0.02, 0.7)
}
// the 12 sounds in increasing order, then the first one a doubling higher (as in ChainCircle)
function listen() {
  const t0 = audio().currentTime + 0.05
  for (let c = 0; c <= 12; c++) {
    tone(F0 * Math.pow(2, c === 12 ? 1 : v(c)), t0 + c * 0.32, 0.32)
    setTimeout(() => (sel.value = c % 12), 50 + c * 320)
  }
}
</script>

<template>
  <div class="lg-widget">
    <div class="controls">
      <button :class="{ active: mode === 'chain' }" @click="mode = 'chain'">chain of 3/2</button>
      <button :class="{ active: mode === 'equal' }" @click="mode = 'equal'">12 equal steps</button>
      <button @click="listen">▶ listen</button>
    </div>
    <svg :viewBox="`0 0 ${W} ${H}`" width="100%">
      <circle :cx="CX" :cy="CY" :r="R" fill="none" stroke="var(--lg-grid)" stroke-width="1.5" />
      <line v-for="(s, r) in spokes" :key="'l' + r" :x1="CX" :y1="CY" :x2="s.x" :y2="s.y" stroke="var(--vp-c-divider)" stroke-width="1" />
      <g v-for="s in steps" :key="s.r" style="cursor:pointer" @click="play(s.r)">
        <g :style="{ transform: `translate(${s.p.x}px, ${s.p.y}px)`, transition: 'transform 0.4s' }">
          <circle r="16" fill="transparent" />
          <circle :r="s.r === sel ? 9 : 6.5" :fill="s.plain ? 'var(--lg-onset)' : 'var(--vp-c-bg)'"
            :stroke="s.r === sel ? 'var(--lg-latent)' : 'var(--lg-onset)'" stroke-width="2.5" />
        </g>
        <template v-if="!props.names">
          <text :x="s.n.x" :y="s.n.y - 2" font-size="13" :text-anchor="s.a" fill="var(--vp-c-text-1)"><tspan font-weight="700">{{ s.r }}</tspan> · {{ freq(s.r).toFixed(1) }} Hz</text>
          <text :x="s.n.x" :y="s.n.y + 13" font-size="11" :text-anchor="s.a" fill="var(--vp-c-text-3)">{{ names[s.r] }}<tspan v-if="mode === 'chain' && s.r > 0">  +{{ s.shift.toFixed(1) }}</tspan></text>
        </template>
        <template v-else>
          <text :x="s.n.x" :y="s.n.y - 2" font-size="14" :text-anchor="s.a" fill="var(--vp-c-text-1)"><tspan font-weight="700">{{ full[s.r] }}</tspan><tspan dx="7" font-size="11" fill="var(--vp-c-text-2)">{{ french[s.r] }}</tspan></text>
          <text :x="s.n.x" :y="s.n.y + 13" font-size="11" :text-anchor="s.a" fill="var(--vp-c-text-3)">r = {{ s.r }} · {{ freq(s.r).toFixed(2) }} Hz</text>
        </template>
      </g>
      <text :x="CX" :y="CY - 22" font-size="13" text-anchor="middle" fill="var(--vp-c-text-2)">{{ props.names ? full[sel] + ' · ' + french[sel] : `r = ${sel}, v = ${(1000 * v(sel)).toFixed(1)}` }}</text>
      <text :x="CX" :y="CY + 2" font-size="16" font-weight="700" text-anchor="middle" fill="var(--lg-latent)">{{ freq(sel).toFixed(2) }} Hz</text>
      <text v-if="!props.names" :x="CX" :y="CY + 24" font-size="12" text-anchor="middle" fill="var(--vp-c-text-2)">its 3/2 is missed by {{ fifth.toFixed(1) }}</text>
      <text v-else :x="CX" :y="CY + 24" font-size="12" text-anchor="middle" fill="var(--vp-c-text-2)">r = {{ sel }}</text>
    </svg>
    <div class="caption" v-if="props.names">The 12 sounds with their names, in English and in French. Filled dots: the seven
      plain names; open dots: the five sounds named after a neighbour, with ♯ or ♭. Under each name, its remainder r and its
      frequency for q = 4, in the scale chosen above: switch between the chain of 3/2 and the 12 equal steps to compare them.
      Click a sound to hear it.</div>
    <div class="caption" v-else>One turn = one doubling, 12 sounds from the same first sound (r = 0). Grey spokes: the 12 equal angles.
      Each sound: its remainder r, its frequency for q = 4, its name in grey; in the chain, its distance to the equal step, in thousandths
      of a doubling. Filled dots: the seven remainders with a name of their own. Click a sound to hear it, or listen to the 12 in order.</div>
  </div>
</template>
