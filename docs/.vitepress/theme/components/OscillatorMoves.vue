<script setup lang="ts">
// Chapter 6, step 1: the three moves of one pulse (turn, shrink, push), then why pushes add up or cancel.
// part "moves": the three moves. part "sum": the pushes of five events, in step and out of step.
const props = defineProps<{ part?: 'moves' | 'sum' }>()
const pt = (cx: number, cy: number, r: number, deg: number) => ({ x: cx + r * Math.cos((deg * Math.PI) / 180), y: cy - r * Math.sin((deg * Math.PI) / 180) })
const arc = (cx: number, cy: number, r: number, a0: number, a1: number) => {
  const p0 = pt(cx, cy, r, a0), p1 = pt(cx, cy, r, a1)
  return `M${p0.x},${p0.y} A${r},${r} 0 0 0 ${p1.x},${p1.y}`
}
// head-to-tail sum of unit pushes seen from the turning point: push number c is turned by -c * step
const chain = (x0: number, y0: number, len: number, stepDeg: number, count: number) => {
  const pts = [{ x: x0, y: y0 }]
  for (let c = 0; c < count; c++) {
    const last = pts[pts.length - 1]
    pts.push({ x: last.x + len * Math.cos((c * stepDeg * Math.PI) / 180), y: last.y - len * Math.sin((c * stepDeg * Math.PI) / 180) })
  }
  return pts
}
const inStep = chain(60, 150, 46, 0, 5)
const outStep = chain(490, 205, 78, 112.5, 5)
</script>

<template>
  <div class="lg-widget">
    <svg v-if="props.part !== 'sum'" viewBox="0 0 700 250" width="100%">
      <defs>
        <marker id="mv-a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="var(--lg-latent)" /></marker>
        <marker id="mv-b" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="var(--lg-onset)" /></marker>
        <marker id="mv-g" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="var(--vp-c-text-2)" /></marker>
      </defs>
      <g v-for="(cx, c) in [120, 350, 580]" :key="c">
        <circle :cx="cx" cy="125" r="80" fill="none" stroke="var(--lg-grid)" stroke-opacity="0.35" />
        <line :x1="cx - 88" y1="125" :x2="cx + 88" y2="125" stroke="var(--lg-grid)" stroke-opacity="0.35" />
        <line :x1="cx" y1="37" :x2="cx" y2="213" stroke="var(--lg-grid)" stroke-opacity="0.35" />
      </g>
      <g font-size="13" text-anchor="middle">
        <text x="120" y="22" font-weight="700" fill="var(--vp-c-text-1)">1. it turns</text>
        <text x="350" y="22" font-weight="700" fill="var(--vp-c-text-1)">2. it shrinks</text>
        <text x="580" y="22" font-weight="700" fill="var(--vp-c-text-1)">3. an event pushes it</text>
        <text x="120" y="240" font-size="11" fill="var(--vp-c-text-2)">by k/N of a turn</text>
        <text x="350" y="240" font-size="11" fill="var(--vp-c-text-2)">by the factor α, a little below 1</text>
        <text x="580" y="240" font-size="11" fill="var(--vp-c-text-2)">by 1 to the right, if x[n] = 1</text>
      </g>
      <!-- 1 turn: from 20 degrees to 132.5 (k = 5 on 16 steps) -->
      <line x1="120" y1="125" :x2="pt(120, 125, 62, 20).x" :y2="pt(120, 125, 62, 20).y" stroke="var(--lg-grid)" stroke-width="2" stroke-dasharray="4 3" />
      <line x1="120" y1="125" :x2="pt(120, 125, 62, 132.5).x" :y2="pt(120, 125, 62, 132.5).y" stroke="var(--lg-latent)" stroke-width="2.5" marker-end="url(#mv-a)" />
      <path :d="arc(120, 125, 36, 24, 126)" fill="none" stroke="var(--vp-c-text-2)" marker-end="url(#mv-g)" />
      <!-- 2 shrink -->
      <line x1="350" y1="125" :x2="pt(350, 125, 62, 132.5).x" :y2="pt(350, 125, 62, 132.5).y" stroke="var(--lg-grid)" stroke-width="2" stroke-dasharray="4 3" />
      <line x1="350" y1="125" :x2="pt(350, 125, 50, 132.5).x" :y2="pt(350, 125, 50, 132.5).y" stroke="var(--lg-latent)" stroke-width="2.5" marker-end="url(#mv-a)" />
      <!-- 3 push -->
      <line x1="580" y1="125" :x2="pt(580, 125, 50, 132.5).x" :y2="pt(580, 125, 50, 132.5).y" stroke="var(--lg-grid)" stroke-width="2" stroke-dasharray="4 3" />
      <line :x1="pt(580, 125, 50, 132.5).x" :y1="pt(580, 125, 50, 132.5).y" :x2="pt(580, 125, 50, 132.5).x + 44" :y2="pt(580, 125, 50, 132.5).y" stroke="var(--lg-onset)" stroke-width="2.5" marker-end="url(#mv-b)" />
      <line x1="580" y1="125" :x2="pt(580, 125, 50, 132.5).x + 44" :y2="pt(580, 125, 50, 132.5).y" stroke="var(--lg-latent)" stroke-width="2.5" marker-end="url(#mv-a)" />
      <text :x="pt(580, 125, 50, 132.5).x + 22" :y="pt(580, 125, 50, 132.5).y - 8" font-size="12" text-anchor="middle" fill="var(--lg-onset)">+1</text>
    </svg>
    <svg v-else viewBox="0 0 700 250" width="100%">
      <defs>
        <marker id="sm-b" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="var(--lg-onset)" /></marker>
        <marker id="sm-a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="var(--lg-latent)" /></marker>
      </defs>
      <g font-size="13">
        <text x="30" y="26" font-weight="700" fill="var(--vp-c-text-1)">in step: the pushes add up</text>
        <text x="30" y="46" font-size="11" fill="var(--vp-c-text-2)">between two events the point makes whole turns</text>
        <text x="390" y="26" font-weight="700" fill="var(--vp-c-text-1)">out of step: the pushes cancel</text>
        <text x="390" y="46" font-size="11" fill="var(--vp-c-text-2)">between two events the point makes a turn and a bit</text>
      </g>
      <line v-for="c in 5" :key="'a' + c" :x1="inStep[c - 1].x" :y1="inStep[c - 1].y" :x2="inStep[c].x - 3" :y2="inStep[c].y" stroke="var(--lg-onset)" stroke-width="2.5" marker-end="url(#sm-b)" />
      <line :x1="inStep[0].x" :y1="inStep[0].y + 26" :x2="inStep[5].x - 3" :y2="inStep[5].y + 26" stroke="var(--lg-latent)" stroke-width="3" marker-end="url(#sm-a)" />
      <text :x="(inStep[0].x + inStep[5].x) / 2" :y="inStep[0].y + 48" font-size="12" text-anchor="middle" fill="var(--lg-latent)">total: far from the centre, the oscillator is excited</text>
      <line v-for="c in 5" :key="'b' + c" :x1="outStep[c - 1].x" :y1="outStep[c - 1].y" :x2="outStep[c].x" :y2="outStep[c].y" stroke="var(--lg-onset)" stroke-width="2.5" marker-end="url(#sm-b)" />
      <line :x1="outStep[0].x" :y1="outStep[0].y" :x2="outStep[5].x" :y2="outStep[5].y" stroke="var(--lg-latent)" stroke-width="3" marker-end="url(#sm-a)" />
      <text x="530" y="238" font-size="12" text-anchor="middle" fill="var(--lg-latent)">total: close to the centre</text>
    </svg>
    <div v-if="props.part !== 'sum'" class="caption">One pulse of an oscillator, in three moves. Dashed: the state before the move.</div>
    <div v-else class="caption">Five pushes of one unit (blue), drawn one after the other as the turning point sees them, and
      their total (orange). The shrinking is left out of the drawing.</div>
  </div>
</template>
