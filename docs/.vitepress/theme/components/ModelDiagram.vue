<template>
  <div class="lg-widget">
    <svg viewBox="0 0 700 240" width="700" height="240">
      <defs>
        <marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
          <path d="M0,0 L10,5 L0,10 z" fill="var(--vp-c-text-2)" />
        </marker>
      </defs>
      <g font-size="13" text-anchor="middle">
        <!-- parameters -->
        <rect x="10" y="32" width="100" height="56" rx="8" fill="none" stroke="var(--vp-c-text-2)" stroke-width="1.5" />
        <text x="60" y="57" font-weight="700" font-style="italic" fill="var(--vp-c-text-1)">𝛉</text>
        <text x="60" y="76" font-size="11" fill="var(--vp-c-text-2)">parameters</text>
        <!-- latent signal -->
        <rect x="160" y="32" width="140" height="56" rx="8" fill="none" stroke="var(--lg-latent)" stroke-width="2" />
        <text x="230" y="57" font-style="italic" fill="var(--lg-latent)" font-weight="700">s(t; 𝛉)</text>
        <text x="230" y="76" font-size="11" fill="var(--vp-c-text-2)">latent signal</text>
        <!-- projection -->
        <rect x="350" y="32" width="150" height="56" rx="8" fill="none" stroke="var(--lg-onset)" stroke-width="2" />
        <text x="425" y="57" fill="var(--lg-onset)" font-weight="700">P<tspan font-size="10" dy="3">𝒞</tspan></text>
        <text x="425" y="76" font-size="11" fill="var(--vp-c-text-2)">sampling + projection</text>
        <!-- data -->
        <rect x="550" y="32" width="140" height="56" rx="8" fill="var(--lg-onset)" fill-opacity="0.12" stroke="var(--lg-onset)" stroke-width="2" />
        <text x="620" y="57" font-style="italic" font-weight="700" fill="var(--vp-c-text-1)">x[n]</text>
        <text x="620" y="76" font-size="11" fill="var(--vp-c-text-2)">observed data</text>
      </g>
      <line x1="110" y1="60" x2="158" y2="60" stroke="var(--vp-c-text-2)" marker-end="url(#arr)" />
      <line x1="300" y1="60" x2="348" y2="60" stroke="var(--vp-c-text-2)" marker-end="url(#arr)" />
      <line x1="500" y1="60" x2="548" y2="60" stroke="var(--vp-c-text-2)" marker-end="url(#arr)" />
      <!-- residual -->
      <line x1="425" y1="88" x2="425" y2="120" stroke="var(--lg-latent)" stroke-dasharray="3 3" marker-end="url(#arr)" />
      <text x="425" y="137" font-size="12" text-anchor="middle" font-style="italic" fill="var(--lg-latent)">ε[n] = s[n; 𝛉] − x[n]   (residual)</text>
      <!-- estimation -->
      <path d="M620,88 C620,200 60,200 60,92" fill="none" stroke="var(--vp-c-text-3)" stroke-dasharray="6 4" marker-end="url(#arr)" />
      <text x="350" y="222" font-size="12" text-anchor="middle" fill="var(--vp-c-text-2)">estimation:  𝛉̂ = arg min ‖ 𝐱 − P<tspan font-size="9" dy="3">𝒞</tspan><tspan dy="-3">(𝐬(𝛉)) ‖² + λ Ω(𝛉)</tspan></text>
    </svg>
  </div>
</template>
