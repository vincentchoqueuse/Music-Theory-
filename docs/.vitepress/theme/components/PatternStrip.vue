<script setup lang="ts">
// The concrete face of a pattern on Z_n: a piano keyboard (one octave) for pitch
// classes, a step sequencer for rhythms. Optional playhead and click-to-toggle.
import { computed, ref } from 'vue'
import { audio, tone } from '../lib/grid'

const props = withDefaults(defineProps<{
  pattern: number[]
  kind?: 'auto' | 'keyboard' | 'sequencer'
  active?: number // index currently sounding (-1: none)
  editable?: boolean
}>(), { kind: 'auto', active: -1, editable: false })
const emit = defineEmits<{ toggle: [t: number] }>()

const n = computed(() => props.pattern.length)
const kind = computed(() => (props.kind === 'auto' ? (n.value === 12 ? 'keyboard' : 'sequencer') : props.kind))

// ---------------------------------------------------------------- keyboard
const NAMES = ['C', 'D♭', 'D', 'E♭', 'E', 'F', 'F♯', 'G', 'A♭', 'A', 'B♭', 'B']
const WHITE = [0, 2, 4, 5, 7, 9, 11]
const BLACK: Record<number, number> = { 1: 0, 3: 1, 6: 3, 8: 4, 10: 5 } // pc -> white key on its left
const KW = 40, KH = 120, BW = 24, BH = 74
const kbWidth = WHITE.length * KW

// ---------------------------------------------------------------- sequencer
const group = computed(() => (n.value % 4 === 0 ? n.value / 4 : n.value % 3 === 0 ? 3 : n.value))
const CELL = computed(() => Math.min(34, Math.floor(600 / n.value) - 4))
const seqWidth = computed(() => n.value * (CELL.value + 4) + Math.floor((n.value - 1) / group.value) * 6)
const cellX = (t: number) => t * (CELL.value + 4) + Math.floor(t / group.value) * 6

const sub = (k: number) => String(k).split('').map((d) => '₀₁₂₃₄₅₆₇₈₉'[+d]).join('')
function click(t: number) { if (props.editable) emit('toggle', t) }
// a key of the keyboard always sounds when pressed (remainder r, octave q = 4)
const pressed = ref(-1)
function key(pc: number) {
  tone(audio().currentTime + 0.01, 60 + pc, 0.7, 0.2)
  pressed.value = pc
  setTimeout(() => { if (pressed.value === pc) pressed.value = -1 }, 250)
  click(pc)
}
</script>

<template>
  <div class="strip">
    <svg v-if="kind === 'keyboard'" :viewBox="`0 0 ${kbWidth + 2} ${KH + 22}`" :width="kbWidth + 2" :height="KH + 22">
      <g v-for="(pc, i) in WHITE" :key="'w' + pc" style="cursor:pointer" @click="key(pc)">
        <rect :x="1 + i * KW" y="1" :width="KW - 1" :height="KH" rx="3"
          :fill="pattern[pc] ? 'var(--lg-onset)' : '#f7f7f5'" :stroke="pressed === pc ? 'var(--lg-latent)' : 'var(--lg-grid)'"
          :stroke-width="active === pc || pressed === pc ? 3 : 1" :class="{ playing: active === pc }" />
        <text :x="1 + i * KW + KW / 2" :y="KH - 22" font-size="13" font-weight="600" text-anchor="middle"
          :fill="pattern[pc] ? '#fff' : '#333'">{{ pc }}</text>
        <text :x="1 + i * KW + KW / 2" :y="KH - 8" font-size="9" text-anchor="middle"
          :fill="pattern[pc] ? '#e6e6ff' : '#888'">{{ NAMES[pc] }}</text>
      </g>
      <g v-for="(left, pc) in BLACK" :key="'b' + pc" style="cursor:pointer" @click="key(+pc)">
        <rect :x="1 + (left + 1) * KW - BW / 2" y="1" :width="BW" :height="BH" rx="2"
          :fill="pattern[+pc] ? 'var(--lg-onset)' : '#222'" :stroke="active === +pc || pressed === +pc ? 'var(--lg-latent)' : '#111'"
          :stroke-width="active === +pc || pressed === +pc ? 3 : 1" />
        <text :x="1 + (left + 1) * KW" :y="BH - 18" font-size="11" font-weight="600" text-anchor="middle" fill="#eee">{{ pc }}</text>
        <text :x="1 + (left + 1) * KW" :y="BH - 6" font-size="8" text-anchor="middle" fill="#aaa">{{ NAMES[+pc] }}</text>
      </g>
      <text :x="kbWidth / 2" :y="KH + 17" font-size="11" text-anchor="middle" fill="var(--vp-c-text-2)">
        ℤ₁₂ as a keyboard: press a key to hear it</text>
    </svg>

    <svg v-else :viewBox="`0 0 ${seqWidth + 2} ${CELL + 30}`" :width="seqWidth + 2" :height="CELL + 30">
      <g v-for="(b, t) in pattern" :key="t" :style="{ cursor: editable ? 'pointer' : 'default' }" @click="click(t)">
        <rect :x="1 + cellX(t)" y="1" :width="CELL" :height="CELL" rx="5"
          :fill="b ? 'var(--lg-onset)' : 'var(--vp-c-bg)'"
          :stroke="active === t ? 'var(--lg-latent)' : t % group === 0 ? 'var(--vp-c-text-3)' : 'var(--vp-c-divider)'"
          :stroke-width="active === t ? 3 : t % group === 0 ? 1.5 : 1" />
        <text :x="1 + cellX(t) + CELL / 2" :y="CELL + 14" font-size="10" text-anchor="middle"
          fill="var(--vp-c-text-2)">{{ t % group === 0 ? t / group + 1 : '' }}</text>
      </g>
      <text :x="seqWidth / 2" :y="CELL + 28" font-size="11" text-anchor="middle" fill="var(--vp-c-text-2)">
        ℤ{{ sub(n) }} as a step sequencer, N = {{ n }}: {{ n / group }} {{ n / group > 1 ? 'beats' : 'beat' }} of {{ group }} steps</text>
    </svg>
  </div>
</template>

<style scoped>
.strip { display: flex; justify-content: center; margin: 10px 0 4px; overflow-x: auto; }
</style>
