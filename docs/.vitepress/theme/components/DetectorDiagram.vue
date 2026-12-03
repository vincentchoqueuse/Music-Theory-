<script setup lang="ts">
// Schematics of the two decisions of chapter 5, drawn as signal-flow graphs.
// part "gate": subtract the level, apply the unit step (with the graph of the step).
// part "tops": the detector of tops on three samples (two delays, two comparisons, a level, an AND),
//              and the same rule run pulse by pulse on the sinusoid with 5 periods on 16 steps.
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
      <svg viewBox="0 0 700 300" width="100%">
        <defs>
          <marker id="det-arr-t" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
            <path d="M0,0 L10,5 L0,10 z" fill="var(--vp-c-text-2)" />
          </marker>
        </defs>
        <g font-size="13" text-anchor="middle">
          <!-- delay line -->
          <text x="34" y="60" font-style="italic" font-weight="700" fill="var(--lg-latent)">s[n]</text>
          <line x1="56" y1="55" x2="148" y2="55" stroke="var(--vp-c-text-2)" marker-end="url(#det-arr-t)" />
          <rect x="150" y="35" width="100" height="40" rx="6" fill="none" stroke="var(--vp-c-text-2)" stroke-width="1.5" />
          <text x="200" y="60" fill="var(--vp-c-text-1)">delay</text>
          <line x1="250" y1="55" x2="328" y2="55" stroke="var(--vp-c-text-2)" marker-end="url(#det-arr-t)" />
          <rect x="330" y="35" width="100" height="40" rx="6" fill="none" stroke="var(--vp-c-text-2)" stroke-width="1.5" />
          <text x="380" y="60" fill="var(--vp-c-text-1)">delay</text>
          <line x1="430" y1="55" x2="470" y2="55" stroke="var(--vp-c-text-2)" />
          <text x="290" y="46" font-size="11" font-style="italic" fill="var(--lg-latent)">s[n−1]</text>
          <text x="476" y="46" font-size="11" font-style="italic" fill="var(--lg-latent)">s[n−2]</text>
          <path d="M150,22 L150,16 L430,16 L430,22" fill="none" stroke="var(--lg-grid)" />
          <text x="290" y="11" font-size="11" fill="var(--vp-c-text-2)">memory: the last two samples</text>
          <!-- taps -->
          <circle cx="100" cy="55" r="3" fill="var(--vp-c-text-2)" />
          <circle cx="290" cy="55" r="3" fill="var(--vp-c-text-2)" />
          <path d="M100,55 L100,140 L148,140" fill="none" stroke="var(--vp-c-text-2)" marker-end="url(#det-arr-t)" />
          <path d="M470,55 L470,140 L432,140" fill="none" stroke="var(--vp-c-text-2)" marker-end="url(#det-arr-t)" />
          <line x1="290" y1="55" x2="290" y2="183" stroke="var(--vp-c-text-2)" marker-end="url(#det-arr-t)" />
          <circle cx="290" cy="140" r="3" fill="var(--vp-c-text-2)" />
          <line x1="290" y1="140" x2="252" y2="140" stroke="var(--vp-c-text-2)" marker-end="url(#det-arr-t)" />
          <line x1="290" y1="140" x2="328" y2="140" stroke="var(--vp-c-text-2)" marker-end="url(#det-arr-t)" />
          <!-- comparisons -->
          <rect x="150" y="120" width="100" height="40" rx="6" fill="none" stroke="var(--lg-onset)" stroke-width="2" />
          <text x="200" y="145" font-size="12" font-style="italic" fill="var(--vp-c-text-1)">s[n−1] &gt; s[n]</text>
          <rect x="330" y="120" width="100" height="40" rx="6" fill="none" stroke="var(--lg-onset)" stroke-width="2" />
          <text x="380" y="145" font-size="12" font-style="italic" fill="var(--vp-c-text-1)">s[n−2] ≤ s[n−1]</text>
          <rect x="240" y="185" width="100" height="36" rx="6" fill="none" stroke="var(--lg-onset)" stroke-width="2" stroke-dasharray="5 3" />
          <text x="290" y="208" font-size="12" font-style="italic" fill="var(--vp-c-text-1)">s[n−1] ≥ λ</text>
          <text x="352" y="200" text-anchor="start" font-size="11" fill="var(--vp-c-text-2)">the level,</text>
          <text x="352" y="214" text-anchor="start" font-size="11" fill="var(--vp-c-text-2)">added in step 3</text>
          <text x="108" y="112" text-anchor="start" font-size="11" fill="var(--vp-c-text-2)">after: lower?</text>
          <text x="462" y="112" text-anchor="end" font-size="11" fill="var(--vp-c-text-2)">before: not higher?</text>
          <!-- AND -->
          <path d="M200,160 L200,268 L238,268" fill="none" stroke="var(--vp-c-text-2)" marker-end="url(#det-arr-t)" />
          <path d="M380,160 L380,236 L460,236 L460,268 L342,268" fill="none" stroke="var(--vp-c-text-2)" marker-end="url(#det-arr-t)" />
          <line x1="290" y1="221" x2="290" y2="248" stroke="var(--vp-c-text-2)" marker-end="url(#det-arr-t)" />
          <rect x="240" y="250" width="100" height="36" rx="18" fill="none" stroke="var(--lg-onset)" stroke-width="2" />
          <text x="290" y="273" font-weight="700" fill="var(--lg-onset)">all true?</text>
          <!-- output -->
          <path d="M290,286 L290,296 L520,296 L520,268 L538,268" fill="none" stroke="var(--vp-c-text-2)" marker-end="url(#det-arr-t)" />
          <rect x="540" y="243" width="145" height="50" rx="8" fill="var(--lg-onset)" fill-opacity="0.12" stroke="var(--lg-onset)" stroke-width="2" />
          <text x="612" y="265" font-style="italic" font-weight="700" fill="var(--vp-c-text-1)">x[n−1]</text>
          <text x="612" y="283" font-size="11" fill="var(--vp-c-text-2)">1: step n−1 is a top</text>
        </g>
      </svg>
      <div class="caption">The detector of tops as a signal-flow graph. Each "delay" keeps a sample for one pulse, so three
        samples in a row are available at once. Two comparisons say whether the middle one is a top; the answer is about step
        <i>n</i> − 1.</div>

      <div class="controls" style="margin-top: 14px">
        <label>pulse <i>n</i> <input type="range" min="0" :max="N - 1" step="1" v-model.number="pulse" style="width:200px" /> {{ pulse }}</label>
        <button @click="toggle">{{ playing ? '❚❚ pause' : '▶ play' }}</button>
      </div>
      <svg viewBox="0 0 700 215" width="100%">
        <!-- window of three samples -->
        <rect v-for="d in [2, 1, 0]" :key="'w' + d" :x="X(mod(pulse - d)) - 18" y="12" width="36" height="104" rx="6"
          :fill="d === 1 ? 'var(--lg-onset)' : 'var(--lg-grid)'" :fill-opacity="d === 1 ? 0.16 : 0.12" />
        <line x1="30" :y1="Y(0)" x2="670" :y2="Y(0)" stroke="var(--lg-grid)" />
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
      <div class="caption">The same rule, pulse by pulse, on the sinusoid with 5 periods on 16 steps. The three shaded samples are
        the ones held at pulse <i>n</i>; the middle one is judged. The row of boxes is the answer written so far: after one
        cycle, <code>x..x..x...x..x..</code> (step 15 is judged at pulse 0 of the next cycle).</div>
    </template>
  </div>
</template>
