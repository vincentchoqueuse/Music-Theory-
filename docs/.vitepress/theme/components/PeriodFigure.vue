<script setup lang="ts">
// Flat figure of chapter 4, step 1: three periodic signals with the same period T (f = 220 Hz) and
// three different shapes, over 20 ms. No control: the widget of step 2 plays them.
const F = 220
const DUR = 0.02
const W = 640, PL = 86, PR = 16, ROW = 62, TOP = 26, AMP = 22
const shapes = [
  { label: 'sawtooth', amp: (k: number) => 1 / k },
  { label: 'square', amp: (k: number) => (k % 2 ? 1 / k : 0) },
  { label: 'sinusoid', amp: (k: number) => (k === 1 ? 1 : 0) },
]
const sx = (t: number) => PL + (t / DUR) * (W - PL - PR)
const mid = (row: number) => TOP + ROW / 2 + row * ROW
function path(row: number) {
  const amp = shapes[row].amp
  const s = (t: number) => {
    let v = 0
    for (let k = 1; k <= 10; k++) v += amp(k) * Math.sin(2 * Math.PI * k * F * t)
    return v
  }
  let peak = 0
  for (let m = 0; m < 400; m++) peak = Math.max(peak, Math.abs(s(m / 400 / F)))
  let d = ''
  for (let m = 0; m <= 900; m++) {
    const t = (DUR * m) / 900
    d += `${m ? 'L' : 'M'}${sx(t).toFixed(1)},${(mid(row) - (AMP * s(t)) / peak).toFixed(1)} `
  }
  return d
}
const paths = shapes.map((_, row) => path(row))
const H = TOP + 3 * ROW + 30
const periods = Array.from({ length: Math.floor(DUR * F) + 1 }, (_, m) => m / F)
</script>

<template>
  <div class="lg-widget">
    <svg :viewBox="`0 0 ${W} ${H}`" width="100%">
      <rect :x="sx(0)" :y="TOP" :width="sx(1 / F) - sx(0)" :height="3 * ROW" fill="var(--lg-onset)" fill-opacity="0.1" />
      <line v-for="t in periods" :key="t" :x1="sx(t)" :y1="TOP" :x2="sx(t)" :y2="TOP + 3 * ROW" stroke="var(--lg-onset)" stroke-opacity="0.45" stroke-dasharray="3 3" />
      <path :d="`M${sx(0)},16 L${sx(1 / F)},16`" stroke="var(--lg-onset)" stroke-width="1.5" />
      <path :d="`M${sx(0)},11 L${sx(0)},21 M${sx(1 / F)},11 L${sx(1 / F)},21`" stroke="var(--lg-onset)" stroke-width="1.5" />
      <text :x="(sx(0) + sx(1 / F)) / 2" y="11" font-size="13" font-style="italic" text-anchor="middle" fill="var(--lg-onset)">T</text>
      <g v-for="(sh, row) in shapes" :key="sh.label">
        <line :x1="PL" :y1="mid(row)" :x2="W - PR" :y2="mid(row)" stroke="var(--vp-c-divider)" />
        <path :d="paths[row]" fill="none" stroke="var(--lg-latent)" stroke-width="2" />
        <text :x="PL - 10" :y="mid(row) + 4" font-size="12" text-anchor="end" fill="var(--vp-c-text-2)">{{ sh.label }}</text>
      </g>
      <g v-for="ms in [0, 5, 10, 15, 20]" :key="ms">
        <line :x1="sx(ms / 1000)" :y1="TOP + 3 * ROW" :x2="sx(ms / 1000)" :y2="TOP + 3 * ROW + 5" stroke="var(--vp-c-text-3)" />
        <text :x="sx(ms / 1000)" :y="H - 6" font-size="12" text-anchor="middle" fill="var(--vp-c-text-3)">{{ ms }} ms</text>
      </g>
    </svg>
    <div class="caption">Three periodic sounds over 20 milliseconds. They have the same period, <i>T</i> = 4.55 ms, so the same
      frequency, <i>f</i> = 1/<i>T</i> = 220 Hz, and three different shapes. Shaded: one period; dashed: its repetitions.</div>
  </div>
</template>
