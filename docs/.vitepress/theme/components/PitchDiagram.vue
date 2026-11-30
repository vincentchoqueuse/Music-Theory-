<template>
  <!-- Block diagram of the chapter: frequency -> transformation -> perceived height -> uniform grid -> step -->
  <div class="lg-widget">
    <svg viewBox="0 0 700 150" width="100%">
      <defs>
        <marker id="parr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
          <path d="M0,0 L10,5 L0,10 z" fill="var(--vp-c-text-2)" />
        </marker>
      </defs>
      <g font-size="13" text-anchor="middle">
        <!-- input: the frequency -->
        <rect x="6" y="22" width="92" height="56" rx="8" fill="none" stroke="var(--lg-latent)" stroke-width="2" />
        <text x="52" y="47" font-weight="700" font-style="italic" fill="var(--lg-latent)">f</text>
        <text x="52" y="66" font-size="11" fill="var(--vp-c-text-2)">frequency (Hz)</text>
        <!-- transformation -->
        <rect x="146" y="22" width="150" height="56" rx="8" fill="none" stroke="var(--vp-c-text-1)" stroke-width="1.5" />
        <text x="221" y="47" font-weight="700" fill="var(--vp-c-text-1)">log₂(f / f₀)</text>
        <text x="221" y="66" font-size="11" fill="var(--vp-c-text-2)">transformation</text>
        <!-- perceived height, on the wire -->
        <text x="345" y="40" font-weight="700" font-style="italic" fill="var(--vp-c-text-1)">v</text>
        <text x="345" y="68" font-size="11" fill="var(--vp-c-text-2)">perceived</text>
        <text x="345" y="82" font-size="11" fill="var(--vp-c-text-2)">height</text>
        <!-- uniform grid -->
        <rect x="394" y="22" width="150" height="56" rx="8" fill="none" stroke="var(--lg-onset)" stroke-width="2" />
        <text x="469" y="47" font-weight="700" fill="var(--lg-onset)">P(N v)</text>
        <text x="469" y="66" font-size="11" fill="var(--vp-c-text-2)">uniform grid, N steps</text>
        <!-- output: the step -->
        <rect x="602" y="22" width="92" height="56" rx="8" fill="var(--lg-onset)" fill-opacity="0.12" stroke="var(--lg-onset)" stroke-width="2" />
        <text x="648" y="47" font-weight="700" font-style="italic" fill="var(--vp-c-text-1)">n</text>
        <text x="648" y="66" font-size="11" fill="var(--vp-c-text-2)">step (note)</text>
      </g>
      <line x1="98" y1="50" x2="144" y2="50" stroke="var(--vp-c-text-2)" marker-end="url(#parr)" />
      <line x1="296" y1="50" x2="392" y2="50" stroke="var(--vp-c-text-2)" marker-end="url(#parr)" />
      <line x1="544" y1="50" x2="600" y2="50" stroke="var(--vp-c-text-2)" marker-end="url(#parr)" />
      <!-- error of the projection -->
      <line x1="469" y1="78" x2="469" y2="112" stroke="var(--lg-latent)" stroke-dasharray="3 3" marker-end="url(#parr)" />
      <text x="469" y="130" font-size="12" text-anchor="middle" font-style="italic" fill="var(--lg-latent)">ε = N v − n   (error)</text>
    </svg>
  </div>
</template>
