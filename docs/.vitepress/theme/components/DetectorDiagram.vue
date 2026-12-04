<script setup lang="ts">
// Schematics of the two decisions of chapter 5, drawn as signal-flow graphs.
// part "gate": subtract the level, apply the unit step (with the graph of the step).
// part "tops": the rule of the detector of tops run pulse by pulse on the sinusoid with 5 periods on 16 steps
//              (the signal-flow graph with two delays was removed at the author's request: too heavy to explain).
import { computed, onUnmounted, ref } from 'vue'

const props = withDefaults(defineProps<{ part?: 'gate' | 'tops' }>(), { part: 'tops' })

const N = 16
const K = 5
const s = Array.from({ length: N }, (_, n) => Math.cos((2 * Math.PI * K * n) / N))
const mod = (a: number) => ((a % N) + N) % N
// x[m] = 1 if s[m-1] <= s[m] and s[m] > s[m+1] (the rule of the chapter, written for the middle step m)
const isTop = (m: number) => s[mod(m - 1)] <= s[m] && s[m] > s[mod(m + 1)]

const pulse = ref(4) // the pulse n being read; the answer is about step n - 1
const a = computed(() => s[mod(pulse.value - 2)])
const b = computed(() => s[mod(pulse.value - 1)])
const c = computed(() => s[mod(pulse.value)])
const t1 = computed(() => a.value <= b.value)
const t2 = computed(() => b.value > c.value)
const X = (n: number) => 50 + n * 40
const Y = (v: number) => 62 - 40 * v
// the continuous latent s(t) = cos(2 pi K t / N), drawn behind its samples
const curve = Array.from({ length: 481 }, (_, m) => {
  const u = -0.4 + (m / 480) * (N - 0.2)
  return `${m ? 'L' : 'M'}${X(u).toFixed(1)},${Y(Math.cos((2 * Math.PI * K * u) / N)).toFixed(1)}`
}).join(' ')
const f = (v: number) => (Math.abs(v) < 0.005 ? '0.00' : v.toFixed(2)).replace('-', '−')

let timer: ReturnType<typeof setInterval> | undefined
const playing = ref(false)
function toggle() {
  if (playing.value) {
    clearInterval(timer)
    playing.value = false
    return
  }
  playing.value = true
  timer = setInterval(() => {
    pulse.value = (pulse.value + 1) % N
  }, 700)
}
onUnmounted(() => clearInterval(timer))
</script>

<template>
  <div class="lg-widget">
    <!-- ------------------------------------------------------------------ the gate -->
    <template v-if="part === 'gate'">
      <svg viewBox="0 0 700 170" width="100%">
        <defs>
          <marker id="det-arr-g" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
            <path d="M0,0 L10,5 L0,10 z" fill="var(--vp-c-text-2)" />
          </marker>
        </defs>
        <g font-size="13" text-anchor="middle">
          <text x="40" y="70" font-style="italic" font-weight="700" fill="var(--lg-latent)">s[n]</text>
          <line x1="62" y1="65" x2="118" y2="65" stroke="var(--vp-c-text-2)" marker-end="url(#det-arr-g)" />
          <!-- subtraction -->
          <circle cx="135" cy="65" r="15" fill="none" stroke="var(--vp-c-text-2)" stroke-width="1.5" />
          <text x="135" y="70" font-size="16" fill="var(--vp-c-text-1)">+</text>
          <text x="135" y="132" font-style="italic" font-weight="700" fill="var(--vp-c-text-1)">λ</text>
          <line x1="135" y1="116" x2="135" y2="82" stroke="var(--vp-c-text-2)" marker-end="url(#det-arr-g)" />
          <text x="147" y="100" font-size="13" fill="var(--vp-c-text-2)">−</text>
          <text x="135" y="150" font-size="11" fill="var(--vp-c-text-2)">level</text>
          <line x1="150" y1="65" x2="238" y2="65" stroke="var(--vp-c-text-2)" marker-end="url(#det-arr-g)" />
          <text x="195" y="56" font-size="11" fill="var(--vp-c-text-2)">s[n] − λ</text>
          <!-- step box, with the graph of the step -->
          <rect x="240" y="20" width="190" height="110" rx="8" fill="none" stroke="var(--lg-onset)" stroke-width="2" />
          <line x1="262" y1="100" x2="408" y2="100" stroke="var(--lg-grid)" />
          <line x1="335" y1="36" x2="335" y2="112" stroke="var(--lg-grid)" />
          <line x1="262" y1="100" x2="335" y2="100" stroke="var(--lg-onset)" stroke-width="3" />
          <line x1="335" y1="50" x2="408" y2="50" stroke="var(--lg-onset)" stroke-width="3" />
          <line x1="335" y1="100" x2="335" y2="50" stroke="var(--lg-onset)" stroke-width="1" stroke-dasharray="3 3" />
          <circle cx="335" cy="100" r="4" fill="var(--vp-c-bg)" stroke="var(--lg-onset)" stroke-width="2" />
          <circle cx="335" cy="50" r="4" fill="var(--lg-onset)" />
          <text x="322" y="54" font-size="11" fill="var(--vp-c-text-2)">1</text>
          <text x="322" y="114" font-size="11" fill="var(--vp-c-text-2)">0</text>
          <text x="404" y="116" font-size="11" font-style="italic" fill="var(--vp-c-text-2)">v</text>
          <text x="335" y="150" font-weight="700" fill="var(--lg-onset)">step(v)</text>
          <line x1="430" y1="65" x2="528" y2="65" stroke="var(--vp-c-text-2)" marker-end="url(#det-arr-g)" />
          <rect x="530" y="40" width="150" height="50" rx="8" fill="var(--lg-onset)" fill-opacity="0.12" stroke="var(--lg-onset)" stroke-width="2" />
          <text x="605" y="62" font-style="italic" font-weight="700" fill="var(--vp-c-text-1)">x[n]</text>
          <text x="605" y="80" font-size="11" fill="var(--vp-c-text-2)">1: event, 0: none</text>
        </g>
      </svg>
      <div class="caption">The gate as a signal-flow graph: subtract the level, apply the unit step. No box keeps anything from one
        pulse to the next: the gate has no memory. The full dot says which value the step takes at <i>v</i> = 0.</div>
    </template>

    <!-- ------------------------------------------------------------------ the detector of tops -->
    <template v-else>
      <div class="controls">
        <label>pulse <i>n</i> <input type="range" min="0" :max="N - 1" step="1" v-model.number="pulse" style="width:200px" /> {{ pulse }}</label>
        <button @click="toggle">{{ playing ? '❚❚ pause' : '▶ play' }}</button>
      </div>
      <svg viewBox="0 0 700 215" width="100%">
        <!-- window of three samples -->
        <rect v-for="d in [2, 1, 0]" :key="'w' + d" :x="X(mod(pulse - d)) - 18" y="12" width="36" height="104" rx="6"
          :fill="d === 1 ? 'var(--lg-onset)' : 'var(--lg-grid)'" :fill-opacity="d === 1 ? 0.16 : 0.12" />
        <line x1="30" :y1="Y(0)" x2="670" :y2="Y(0)" stroke="var(--lg-grid)" />
        <path :d="curve" fill="none" stroke="var(--lg-latent)" stroke-width="1.5" stroke-opacity="0.55" />
        <text x="672" :y="Y(1) + 4" font-size="12" font-style="italic" text-anchor="end" fill="var(--lg-latent)">s(t)</text>
        <g v-for="n in N" :key="'s' + n">
          <line :x1="X(n - 1)" :y1="Y(0)" :x2="X(n - 1)" :y2="Y(s[n - 1])" stroke="var(--lg-latent)" stroke-width="2" />
          <circle :cx="X(n - 1)" :cy="Y(s[n - 1])" r="4.5" fill="var(--lg-latent)" />
          <text :x="X(n - 1)" y="132" font-size="11" text-anchor="middle" fill="var(--vp-c-text-2)">{{ n - 1 }}</text>
        </g>
        <text v-for="d in [2, 1, 0]" :key="'l' + d" :x="X(mod(pulse - d))" y="9" font-size="10" text-anchor="middle" font-style="italic"
          fill="var(--vp-c-text-2)">{{ d === 0 ? 's[n]' : `s[n−${d}]` }}</text>
        <!-- answers given so far, for the steps before the pulse -->
        <g v-for="n in N" :key="'x' + n">
          <rect :x="X(n - 1) - 15" y="142" width="30" height="16" rx="4"
            :fill="n - 1 < pulse && isTop(n - 1) ? 'var(--lg-onset)' : 'none'"
            :stroke="n - 1 === mod(pulse - 1) ? 'var(--lg-onset)' : 'var(--lg-grid)'" :stroke-width="n - 1 === mod(pulse - 1) ? 2.5 : 1"
            :opacity="n - 1 < pulse || n - 1 === mod(pulse - 1) ? 1 : 0.35" />
        </g>
        <g font-size="13">
          <text x="34" y="184" fill="var(--vp-c-text-1)">
            <tspan font-style="italic">s[n−2]</tspan> = {{ f(a) }} ≤ <tspan font-style="italic">s[n−1]</tspan> = {{ f(b) }} ?
            <tspan font-weight="700" :fill="t1 ? 'var(--lg-onset)' : 'var(--vp-c-text-2)'">{{ t1 ? 'yes' : 'no' }}</tspan>
          </text>
          <text x="34" y="205" fill="var(--vp-c-text-1)">
            <tspan font-style="italic">s[n−1]</tspan> = {{ f(b) }} &gt; <tspan font-style="italic">s[n]</tspan> = {{ f(c) }} ?
            <tspan font-weight="700" :fill="t2 ? 'var(--lg-onset)' : 'var(--vp-c-text-2)'">{{ t2 ? 'yes' : 'no' }}</tspan>
          </text>
          <text x="400" y="195" font-size="14" fill="var(--vp-c-text-1)">
            so <tspan font-style="italic">x</tspan>[{{ mod(pulse - 1) }}] =
            <tspan font-weight="700" fill="var(--lg-onset)">{{ t1 && t2 ? 1 : 0 }}</tspan>
            <tspan font-size="12" fill="var(--vp-c-text-2)">{{ t1 && t2 ? ' : a top, an event' : ' : not a top' }}</tspan>
          </text>
        </g>
      </svg>
      <div class="caption">The rule, pulse by pulse. Thin curve: the latent, a sinusoid with 5 periods on 16 steps; dots: its
        samples, the only values the detector reads. The three shaded samples are the ones held at pulse <i>n</i>; the middle
        one is judged. The row of boxes is the answer written so far: after one
        cycle, <code>x..x..x...x..x..</code> (step 15 is judged at pulse 0 of the next cycle).</div>
    </template>
  </div>
</template>
