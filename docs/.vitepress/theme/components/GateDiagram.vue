<script setup lang="ts">
// Block diagram of chapter 5: the grid is a clock, one pulse per step; at each pulse the decision
// reads the latent s[n], updates its state, and lets a pulse pass (x[n] = 1) or not. The pulse trains
// drawn under the boxes are the 16 pulses of the clock and the set M_5 = {0, 3, 6, 10, 13}.
const N = 16
const OUT = [0, 3, 6, 10, 13]
const wave = Array.from({ length: 81 }, (_, c) => {
  const u = c / 80
  return `${c ? 'L' : 'M'}${290 + 120 * u},${40 - 14 * Math.cos(2 * Math.PI * 2.5 * u)}`
}).join(' ')
</script>

<template>
  <div class="lg-widget">
    <svg viewBox="0 0 700 250" width="100%">
      <defs>
        <marker id="gate-arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
          <path d="M0,0 L10,5 L0,10 z" fill="var(--vp-c-text-2)" />
        </marker>
      </defs>
      <g font-size="13" text-anchor="middle">
        <!-- latent -->
        <rect x="270" y="10" width="160" height="60" rx="8" fill="none" stroke="var(--lg-latent)" stroke-width="2" />
        <path :d="wave" fill="none" stroke="var(--lg-latent)" stroke-width="2" />
        <text x="470" y="34" text-anchor="start" font-style="italic" font-weight="700" fill="var(--lg-latent)">s(t)</text>
        <text x="470" y="52" text-anchor="start" font-size="11" fill="var(--vp-c-text-2)">latent, state s[n] = A s[n−1]</text>
        <!-- clock -->
        <rect x="20" y="120" width="150" height="60" rx="8" fill="none" stroke="var(--vp-c-text-2)" stroke-width="1.5" />
        <text x="95" y="146" font-weight="700" fill="var(--vp-c-text-1)">clock</text>
        <text x="95" y="165" font-size="11" fill="var(--vp-c-text-2)">one pulse per step n</text>
        <!-- decision -->
        <rect x="270" y="120" width="160" height="60" rx="8" fill="none" stroke="var(--lg-onset)" stroke-width="2" />
        <text x="350" y="146" font-weight="700" fill="var(--lg-onset)">decision</text>
        <text x="350" y="165" font-size="11" fill="var(--vp-c-text-2)">keeps a memory z[n]</text>
        <!-- output -->
        <rect x="530" y="120" width="150" height="60" rx="8" fill="var(--lg-onset)" fill-opacity="0.12" stroke="var(--lg-onset)" stroke-width="2" />
        <text x="605" y="146" font-style="italic" font-weight="700" fill="var(--vp-c-text-1)">x[n]</text>
        <text x="605" y="165" font-size="11" fill="var(--vp-c-text-2)">1: passes, 0: blocked</text>
        <text x="362" y="100" text-anchor="start" font-size="11" fill="var(--vp-c-text-2)">read at the pulse: s[n]</text>
      </g>
      <line x1="350" y1="70" x2="350" y2="118" stroke="var(--vp-c-text-2)" marker-end="url(#gate-arr)" />
      <line x1="170" y1="150" x2="268" y2="150" stroke="var(--vp-c-text-2)" marker-end="url(#gate-arr)" />
      <line x1="430" y1="150" x2="528" y2="150" stroke="var(--vp-c-text-2)" marker-end="url(#gate-arr)" />
      <!-- pulse trains -->
      <g v-for="n in N" :key="'c' + n">
        <line :x1="27 + (n - 1) * 9" y1="232" :x2="27 + (n - 1) * 9" y2="204" stroke="var(--vp-c-text-2)" stroke-width="2" />
        <line :x1="537 + (n - 1) * 9" :y1="232" :x2="537 + (n - 1) * 9" :y2="OUT.includes(n - 1) ? 204 : 229"
          :stroke="OUT.includes(n - 1) ? 'var(--lg-onset)' : 'var(--lg-grid)'" :stroke-width="OUT.includes(n - 1) ? 2.5 : 1.5" />
      </g>
      <line x1="22" y1="232" x2="168" y2="232" stroke="var(--lg-grid)" />
      <line x1="532" y1="232" x2="678" y2="232" stroke="var(--lg-grid)" />
    </svg>
    <div class="caption">The grid is a clock. At each pulse the decision reads the latent, updates its memory, and lets a pulse pass or
      blocks it. Below: the 16 pulses of one cycle, and the 5 that pass in the example of step 2.</div>
  </div>
</template>
