<script setup lang="ts">
// Chapter 6: the chain of chapter 5 and the same chain with one arrow more (the events go back to the latent).
// mode "compare": the two chains, one above the other. mode "switch": the closed loop, with its two phases.
defineProps<{ mode?: 'compare' | 'switch' }>()
const wave = (x0: number, y0: number) => Array.from({ length: 41 }, (_, c) =>
  `${c ? 'L' : 'M'}${x0 + c * 2.2},${y0 - 9 * Math.cos((2 * Math.PI * 2 * c) / 40)}`).join(' ')
</script>

<template>
  <div class="lg-widget">
    <svg v-if="mode !== 'switch'" viewBox="0 0 700 300" width="100%">
      <defs>
        <marker id="loop-arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
          <path d="M0,0 L10,5 L0,10 z" fill="var(--vp-c-text-2)" />
        </marker>
        <marker id="loop-arr2" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
          <path d="M0,0 L10,5 L0,10 z" fill="var(--lg-onset)" />
        </marker>
      </defs>
      <g font-size="13" text-anchor="middle">
        <!-- chapter 5 -->
        <text x="20" y="30" text-anchor="start" font-weight="700" fill="var(--vp-c-text-1)">chapter 5: the latent is given</text>
        <rect x="60" y="48" width="170" height="56" rx="8" fill="none" stroke="var(--lg-latent)" stroke-width="2" />
        <path :d="wave(100, 70)" fill="none" stroke="var(--lg-latent)" stroke-width="2" />
        <text x="145" y="96" font-size="11" fill="var(--vp-c-text-2)">a sinusoid that turns alone</text>
        <rect x="330" y="48" width="130" height="56" rx="8" fill="none" stroke="var(--lg-onset)" stroke-width="2" />
        <text x="395" y="72" font-weight="700" fill="var(--lg-onset)">decision</text>
        <text x="395" y="91" font-size="11" fill="var(--vp-c-text-2)">gate at the level λ</text>
        <text x="610" y="72" font-style="italic" font-weight="700" fill="var(--vp-c-text-1)">x[n]</text>
        <text x="610" y="91" font-size="11" fill="var(--vp-c-text-2)">the events</text>
        <text x="280" y="68" font-size="11" fill="var(--vp-c-text-2)">s[n]</text>
        <!-- chapter 6 -->
        <text x="20" y="165" text-anchor="start" font-weight="700" fill="var(--vp-c-text-1)">chapter 6: the events come back</text>
        <rect x="60" y="183" width="170" height="56" rx="8" fill="none" stroke="var(--lg-latent)" stroke-width="2" />
        <circle v-for="c in 4" :key="c" :cx="84 + (c - 1) * 30" cy="203" r="9" fill="none" stroke="var(--lg-latent)" stroke-width="1.5" />
        <line v-for="c in 4" :key="'l' + c" :x1="84 + (c - 1) * 30" y1="203" :x2="84 + (c - 1) * 30 + 9 * Math.cos(c * 1.3)" :y2="203 - 9 * Math.sin(c * 1.3)" stroke="var(--lg-latent)" stroke-width="1.5" />
        <text x="205" y="208" font-size="14" fill="var(--lg-latent)">…</text>
        <text x="145" y="231" font-size="11" fill="var(--vp-c-text-2)">oscillators that listen</text>
        <rect x="330" y="183" width="130" height="56" rx="8" fill="none" stroke="var(--lg-onset)" stroke-width="2" />
        <text x="395" y="207" font-weight="700" fill="var(--lg-onset)">decision</text>
        <text x="395" y="226" font-size="11" fill="var(--vp-c-text-2)">gate at the level 1/2</text>
        <text x="610" y="207" font-style="italic" font-weight="700" fill="var(--vp-c-text-1)">x[n]</text>
        <text x="610" y="226" font-size="11" fill="var(--vp-c-text-2)">the events</text>
        <text x="280" y="203" font-size="11" fill="var(--vp-c-text-2)">x̂[n]</text>
        <text x="350" y="284" font-size="12" font-weight="700" fill="var(--lg-onset)">the one arrow more: each event pushes the oscillators</text>
      </g>
      <line x1="230" y1="76" x2="328" y2="76" stroke="var(--vp-c-text-2)" marker-end="url(#loop-arr)" />
      <line x1="460" y1="76" x2="578" y2="76" stroke="var(--vp-c-text-2)" marker-end="url(#loop-arr)" />
      <line x1="230" y1="211" x2="328" y2="211" stroke="var(--vp-c-text-2)" marker-end="url(#loop-arr)" />
      <line x1="460" y1="211" x2="578" y2="211" stroke="var(--vp-c-text-2)" marker-end="url(#loop-arr)" />
      <path d="M520,211 L520,262 L145,262 L145,241" fill="none" stroke="var(--lg-onset)" stroke-width="2" marker-end="url(#loop-arr2)" />
      <circle cx="520" cy="211" r="3.5" fill="var(--lg-onset)" />
    </svg>
    <svg v-else viewBox="0 0 700 250" width="100%">
      <defs>
        <marker id="sw-arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
          <path d="M0,0 L10,5 L0,10 z" fill="var(--vp-c-text-2)" />
        </marker>
      </defs>
      <g font-size="13" text-anchor="middle">
        <text x="70" y="62" font-weight="700" fill="var(--vp-c-text-1)">a rhythm</text>
        <text x="70" y="80" font-size="11" fill="var(--vp-c-text-2)">played to the machine</text>
        <text x="182" y="52" font-size="11" font-weight="700" fill="var(--lg-grid)">1. listen</text>
        <text x="212" y="176" font-size="11" font-weight="700" fill="var(--lg-onset)">2. alone</text>
        <rect x="270" y="80" width="150" height="70" rx="8" fill="none" stroke="var(--lg-latent)" stroke-width="2" />
        <text x="345" y="110" font-weight="700" fill="var(--lg-latent)">oscillators</text>
        <text x="345" y="130" font-size="11" fill="var(--vp-c-text-2)">pushed by each event</text>
        <rect x="500" y="80" width="130" height="70" rx="8" fill="none" stroke="var(--lg-onset)" stroke-width="2" />
        <text x="565" y="110" font-weight="700" fill="var(--lg-onset)">gate</text>
        <text x="565" y="130" font-size="11" fill="var(--vp-c-text-2)">event if x̂[n] ≥ 1/2</text>
        <text x="460" y="106" font-size="11" fill="var(--vp-c-text-2)">x̂[n]</text>
        <text x="672" y="110" font-style="italic" font-weight="700" fill="var(--vp-c-text-1)">x[n]</text>
        <text x="410" y="226" font-size="11" fill="var(--vp-c-text-2)">its own events come back</text>
      </g>
      <!-- the switch -->
      <circle cx="215" cy="115" r="5" fill="var(--vp-c-text-2)" />
      <circle cx="160" cy="70" r="5" fill="none" stroke="var(--lg-grid)" stroke-width="2" />
      <circle cx="160" cy="165" r="5" fill="none" stroke="var(--lg-onset)" stroke-width="2" />
      <line x1="215" y1="115" x2="164" y2="73" stroke="var(--vp-c-text-1)" stroke-width="2.5" />
      <line x1="215" y1="115" x2="164" y2="162" stroke="var(--lg-onset)" stroke-width="1.5" stroke-dasharray="4 4" />
      <line x1="112" y1="70" x2="153" y2="70" stroke="var(--vp-c-text-2)" marker-end="url(#sw-arr)" />
      <line x1="220" y1="115" x2="268" y2="115" stroke="var(--vp-c-text-2)" marker-end="url(#sw-arr)" />
      <line x1="420" y1="115" x2="498" y2="115" stroke="var(--vp-c-text-2)" marker-end="url(#sw-arr)" />
      <line x1="630" y1="115" x2="655" y2="115" stroke="var(--vp-c-text-2)" />
      <path d="M645,115 L645,205 L160,205 L160,172" fill="none" stroke="var(--lg-onset)" stroke-width="2" marker-end="url(#sw-arr)" />
      <circle cx="645" cy="115" r="3.5" fill="var(--lg-onset)" />
    </svg>
    <div v-if="mode !== 'switch'" class="caption">Above, the chain of chapter 5: a latent that turns alone, a decision, the events.
      Below, the same chain with one arrow more: the events push the oscillators, which say what they expect next.</div>
    <div v-else class="caption">The machine has two phases. While it listens, the switch is up: the oscillators are pushed by the
      rhythm played to it, and the gate is not used. When it plays alone, the switch is down: the oscillators are
      pushed by the events of the machine itself.</div>
  </div>
</template>
