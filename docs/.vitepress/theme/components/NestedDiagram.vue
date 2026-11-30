<template>
  <div class="lg-widget">
    <svg viewBox="0 0 850 330" width="100%" style="max-width: 850px">
      <defs>
        <marker id="arr-nested" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
          <path d="M0,0 L10,5 L0,10 z" fill="var(--vp-c-text-2)" />
        </marker>
      </defs>

      <g font-size="18" text-anchor="middle">
        <!-- stage titles -->
        <text x="10" y="22" text-anchor="start" font-size="16" font-weight="700" fill="var(--vp-c-text-2)">1 · outer projection: N = 12, K = 7</text>
        <text x="10" y="184" text-anchor="start" font-size="16" font-weight="700" fill="var(--vp-c-text-2)">2 · inner projection: N = 7 indices, K = 3</text>

        <!-- row 1 -->
        <rect x="10" y="34" width="70" height="78" rx="8" fill="none" stroke="var(--vp-c-text-2)" stroke-width="1.5" />
        <text x="45" y="68" font-style="italic" font-weight="700" fill="var(--vp-c-text-1)">φ<tspan font-size="13" dy="4">1</tspan></text>
        <text x="45" y="92" font-size="14" fill="var(--vp-c-text-2)">offset</text>

        <rect x="115" y="34" width="190" height="78" rx="8" fill="none" stroke="var(--lg-latent)" stroke-width="2" />
        <text x="210" y="60" font-style="italic" font-weight="700" fill="var(--lg-latent)">s<tspan font-size="13" dy="4">1</tspan><tspan dy="-4">[n] = 12n/7 + φ</tspan><tspan font-size="13" dy="4">1</tspan></text>
        <text x="210" y="82" font-size="14" fill="var(--vp-c-text-2)">7 even points</text>
        <text x="210" y="101" font-size="14" fill="var(--vp-c-text-3)">0.22, 1.93, …, 10.51</text>

        <rect x="340" y="34" width="130" height="78" rx="8" fill="none" stroke="var(--lg-onset)" stroke-width="2" />
        <text x="405" y="66" font-weight="700" fill="var(--lg-onset)">P<tspan font-size="13" dy="4">ℤ₁₂</tspan></text>
        <text x="405" y="90" font-size="14" fill="var(--vp-c-text-2)">nearest of 12</text>

        <rect x="550" y="34" width="180" height="78" rx="8" fill="var(--lg-onset)" fill-opacity="0.12" stroke="var(--lg-onset)" stroke-width="2" />
        <text x="640" y="60" font-style="italic" font-weight="700" fill="var(--vp-c-text-1)">ℳ₇ ⊂ ℤ₁₂</text>
        <text x="640" y="82" font-size="14" fill="var(--vp-c-text-2)">m[0], …, m[6]</text>
        <text x="640" y="101" font-size="14" fill="var(--vp-c-text-3)">{0, 2, 4, 5, 7, 9, 11}</text>

        <!-- row 2 -->
        <rect x="10" y="196" width="70" height="78" rx="8" fill="none" stroke="var(--vp-c-text-2)" stroke-width="1.5" />
        <text x="45" y="230" font-style="italic" font-weight="700" fill="var(--vp-c-text-1)">φ<tspan font-size="13" dy="4">2</tspan></text>
        <text x="45" y="254" font-size="14" fill="var(--vp-c-text-2)">offset</text>

        <rect x="115" y="196" width="190" height="78" rx="8" fill="none" stroke="var(--lg-latent)" stroke-width="2" />
        <text x="210" y="222" font-style="italic" font-weight="700" fill="var(--lg-latent)">s<tspan font-size="13" dy="4">2</tspan><tspan dy="-4">[n] = 7n/3 + φ</tspan><tspan font-size="13" dy="4">2</tspan></text>
        <text x="210" y="244" font-size="14" fill="var(--vp-c-text-2)">3 even points</text>
        <text x="210" y="263" font-size="14" fill="var(--vp-c-text-3)">−0.3, 2.03, 4.37</text>

        <rect x="340" y="196" width="130" height="78" rx="8" fill="none" stroke="var(--lg-onset)" stroke-width="2" />
        <text x="405" y="228" font-weight="700" fill="var(--lg-onset)">P<tspan font-size="13" dy="4">ℤ₇</tspan></text>
        <text x="405" y="252" font-size="14" fill="var(--vp-c-text-2)">nearest of 7</text>

        <rect x="550" y="196" width="180" height="78" rx="8" fill="none" stroke="var(--vp-c-text-2)" stroke-width="1.5" />
        <text x="640" y="228" font-style="italic" font-weight="700" fill="var(--vp-c-text-1)">m[ℳ₃]</text>
        <text x="640" y="252" font-size="14" fill="var(--vp-c-text-2)">read the indices in m</text>

        <rect x="760" y="196" width="85" height="78" rx="8" fill="var(--lg-onset)" fill-opacity="0.12" stroke="var(--lg-onset)" stroke-width="2" />
        <text x="802" y="222" font-style="italic" font-weight="700" fill="var(--vp-c-text-1)">⊂ ℤ₁₂</text>
        <text x="802" y="252" font-size="14" fill="var(--vp-c-text-3)">{0, 4, 7}</text>

        <!-- label on d arrow -->
        <text x="510" y="226" font-size="15" font-style="italic" font-weight="700" fill="var(--vp-c-text-1)">ℳ₃ ⊂ ℤ₇</text>
        <text x="510" y="262" font-size="14" fill="var(--vp-c-text-3)">{0, 2, 4}</text>

        <!-- footer -->
        <text x="425" y="318" font-size="16" fill="var(--vp-c-text-2)">same rule twice:  ℳ<tspan font-size="12" dy="4">K</tspan><tspan dy="-4"> = { P</tspan><tspan font-size="12" dy="4">ℤN</tspan><tspan dy="-4">(φ + nN/K) },  n = 0, …, K−1,   |ℳ</tspan><tspan font-size="12" dy="4">K</tspan><tspan dy="-4">| = K</tspan></text>
      </g>

      <!-- arrows row 1 -->
      <line x1="80" y1="73" x2="113" y2="73" stroke="var(--vp-c-text-2)" marker-end="url(#arr-nested)" />
      <line x1="305" y1="73" x2="338" y2="73" stroke="var(--vp-c-text-2)" marker-end="url(#arr-nested)" />
      <line x1="470" y1="73" x2="548" y2="73" stroke="var(--vp-c-text-2)" marker-end="url(#arr-nested)" />
      <!-- arrows row 2 -->
      <line x1="80" y1="235" x2="113" y2="235" stroke="var(--vp-c-text-2)" marker-end="url(#arr-nested)" />
      <line x1="305" y1="235" x2="338" y2="235" stroke="var(--vp-c-text-2)" marker-end="url(#arr-nested)" />
      <line x1="470" y1="235" x2="548" y2="235" stroke="var(--vp-c-text-2)" marker-end="url(#arr-nested)" />
      <line x1="730" y1="235" x2="758" y2="235" stroke="var(--vp-c-text-2)" marker-end="url(#arr-nested)" />
      <!-- outer set feeds the lookup -->
      <line x1="640" y1="112" x2="640" y2="194" stroke="var(--lg-onset)" stroke-width="1.5" stroke-dasharray="5 4" marker-end="url(#arr-nested)" />
    </svg>
  </div>
</template>
