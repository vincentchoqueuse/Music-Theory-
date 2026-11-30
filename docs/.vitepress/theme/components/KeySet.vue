<script setup lang="ts">
// A set of steps of Z_12 on a playable keyboard, heard one step after the other or all together.
// `steps` are counted from `root` (a remainder r); they may exceed 11 (next turn of the circle).
import { computed, ref } from 'vue'
import { audio, tone } from '../lib/grid'
import PatternStrip from './PatternStrip.vue'

const props = withDefaults(defineProps<{ steps: number[]; root?: number; base?: number; label?: string }>(), { root: 0, base: 60, label: '' })
const pattern = computed(() => Array.from({ length: 12 }, (_, r) => (props.steps.some((s) => (props.root + s) % 12 === r) ? 1 : 0)))
const active = ref(-1)
const midi = (s: number) => props.base + props.root + s // base 60: q = 4; base 48: q = 3
function inTurn() {
  const t0 = audio().currentTime + 0.05
  props.steps.forEach((s, m) => {
    tone(t0 + m * 0.4, midi(s), 0.45, 0.2)
    setTimeout(() => (active.value = (props.root + s) % 12), 50 + m * 400)
  })
  setTimeout(() => (active.value = -1), 50 + props.steps.length * 400)
}
function together() {
  const t0 = audio().currentTime + 0.05
  props.steps.forEach((s) => tone(t0, midi(s), 1.4, 0.16))
}
</script>

<template>
  <div class="lg-widget">
    <div class="controls">
      <span v-if="label" class="readout">{{ label }}</span>
      <button @click="inTurn">▶ one after the other</button>
      <button v-if="steps.length <= 5" @click="together">▶ together</button>
    </div>
    <PatternStrip :pattern="pattern" kind="keyboard" :active="active" />
  </div>
</template>
