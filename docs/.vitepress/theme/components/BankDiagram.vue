<script setup lang="ts">
// Chapter 6, step 2: the bank. The events push every oscillator; each one says where it will be at the
// next step (its first entry after one more turn); the weighted sum is the expectation.
const ROWS = [0, 1, 2, 8]
const y = (c: number) => 48 + c * 52
</script>

<template>
  <div class="lg-widget">
    <svg viewBox="0 0 700 290" width="100%">
      <defs>
        <marker id="bk-arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
          <path d="M0,0 L10,5 L0,10 z" fill="var(--vp-c-text-2)" />
        </marker>
      </defs>
      <g font-size="13" text-anchor="middle">
        <text x="56" y="140" font-style="italic" font-weight="700" fill="var(--vp-c-text-1)">x[n − 1]</text>
        <text x="56" y="158" font-size="11" fill="var(--vp-c-text-2)">the last event</text>
        <g v-for="(k, c) in ROWS" :key="k">
          <rect x="170" :y="y(c) - 20" width="150" height="40" rx="8" fill="none" stroke="var(--lg-latent)" stroke-width="2" />
          <circle cx="194" :cy="y(c)" r="11" fill="none" stroke="var(--lg-latent)" stroke-width="1.5" />
          <line x1="194" :y1="y(c)" :x2="194 + 11 * Math.cos(0.9 + c)" :y2="y(c) - 11 * Math.sin(0.9 + c)" stroke="var(--lg-latent)" stroke-width="1.5" />
          <text x="262" :y="y(c) + 5" fill="var(--lg-latent)">{{ k === 8 ? 'k = N/2' : 'k = ' + k }}</text>
          <line x1="112" y1="136" x2="168" :y2="y(c)" stroke="var(--vp-c-text-2)" marker-end="url(#bk-arr)" />
          <line x1="320" :y1="y(c)" x2="386" :y2="y(c)" stroke="var(--vp-c-text-2)" marker-end="url(#bk-arr)" />
          <rect x="388" :y="y(c) - 14" width="42" height="28" rx="6" fill="none" stroke="var(--vp-c-text-2)" />
          <text x="409" :y="y(c) + 5" font-size="12" fill="var(--vp-c-text-1)">× {{ k === 0 || k === 8 ? 1 : 2 }}</text>
          <line x1="430" :y1="y(c)" x2="507" y2="136" stroke="var(--vp-c-text-2)" marker-end="url(#bk-arr)" />
        </g>
        <text x="245" :y="y(2) + 31" font-size="16" fill="var(--lg-latent)">⋮</text>
        <text x="353" y="20" font-size="11" fill="var(--vp-c-text-2)">where it will be</text>
        <text x="353" y="33" font-size="11" fill="var(--vp-c-text-2)">at the next step</text>
        <circle cx="525" cy="136" r="17" fill="none" stroke="var(--vp-c-text-1)" stroke-width="1.5" />
        <text x="525" y="142" font-size="18" fill="var(--vp-c-text-1)">Σ</text>
        <line x1="542" y1="136" x2="596" y2="136" stroke="var(--vp-c-text-2)" marker-end="url(#bk-arr)" />
        <text x="640" y="134" font-style="italic" font-weight="700" fill="var(--vp-c-text-1)">x̂[n]</text>
        <text x="640" y="152" font-size="11" fill="var(--vp-c-text-2)">expectation</text>
        <text x="245" y="278" font-size="11" fill="var(--vp-c-text-2)">one oscillator per frequency, k = 0 … N/2</text>
      </g>
    </svg>
    <div class="caption">The bank. Every event pushes all the oscillators. Before the next pulse, each one says where it will be
      (its horizontal position after one more turn). These forecasts are added, those of k = 1 … N/2 − 1 counted twice.</div>
  </div>
</template>
