<script setup lang="ts">
// The references page: entries grouped by theme, sorted by year, with a text filter.
// Each entry has an anchor (its key), the target of <Cite />.
import { computed, onMounted, onBeforeUnmount, ref } from 'vue'
import { references, sections } from '../data/references'

const query = ref('')
const target = ref('')
const words = computed(() => query.value.toLowerCase().split(/\s+/).filter(Boolean))
const match = (r: (typeof references)[number]) => {
  const text = `${r.authors} ${r.year} ${r.title} ${r.venue} ${r.note ?? ''}`.toLowerCase()
  return words.value.every((w) => text.includes(w))
}
const groups = computed(() => sections.map((s) => ({
  ...s,
  items: references.filter((r) => r.section === s.id && match(r))
    .sort((a, b) => (parseInt(a.year) || 9999) - (parseInt(b.year) || 9999)),
})).filter((g) => g.items.length))
const shown = computed(() => groups.value.reduce((sum, g) => sum + g.items.length, 0))

const readHash = () => { target.value = decodeURIComponent(window.location.hash.slice(1)) }
onMounted(() => { readHash(); window.addEventListener('hashchange', readHash) })
onBeforeUnmount(() => window.removeEventListener('hashchange', readHash))
</script>

<template>
  <div class="lg-bib">
    <div class="tools">
      <input v-model="query" type="search" placeholder="filter: author, year, word of the title" aria-label="filter the references" />
      <span class="count">{{ shown }} of {{ references.length }}</span>
    </div>
    <section v-for="g in groups" :key="g.id">
      <h2 :id="g.id">{{ g.title }}</h2>
      <p v-if="g.intro" class="intro">{{ g.intro }}</p>
      <ol>
        <li v-for="r in g.items" :id="r.key" :key="r.key" :class="{ target: r.key === target }">
          <span class="year">{{ r.year || 'n.d.' }}</span>
          <span class="body">
            <span class="authors">{{ r.authors }}.</span>{{ ' ' }}
            <em v-if="r.book" class="title">{{ r.title }}</em><span v-else class="title">“{{ r.title }}”</span><template
              v-if="r.venue">, <span class="venue">{{ r.venue }}</span></template>.
            <a v-if="r.url" :href="r.url" target="_blank" rel="noopener" class="open">open access</a>
            <span v-if="r.note" class="note">{{ r.note }}</span>
          </span>
        </li>
      </ol>
    </section>
    <p v-if="!shown" class="intro">No reference matches.</p>
  </div>
</template>

<style scoped>
.tools { display: flex; gap: 12px; align-items: center; margin: 20px 0 4px; }
.tools input {
  flex: 1; max-width: 420px; padding: 6px 12px; font-size: 14px;
  border: 1px solid var(--vp-c-divider); border-radius: 8px; background: var(--vp-c-bg-soft);
}
.tools input:focus { border-color: var(--vp-c-brand-1); outline: none; }
.count { font-size: 13px; color: var(--vp-c-text-3); font-variant-numeric: tabular-nums; }
.intro { font-size: 14px; color: var(--vp-c-text-2); margin: 4px 0 8px; }
ol { list-style: none; padding: 0; margin: 8px 0 0; }
li {
  display: grid; grid-template-columns: 5.5em 1fr; gap: 0 12px;
  padding: 8px 10px; margin: 0; border-top: 1px solid var(--vp-c-divider);
  font-size: 14.5px; line-height: 1.5; scroll-margin-top: 90px; border-radius: 4px;
}
li.target { background: var(--vp-c-brand-soft); }
.year { color: var(--vp-c-text-3); font-variant-numeric: tabular-nums; font-size: 13.5px; padding-top: 1px; }
.authors { color: var(--vp-c-text-2); }
.title { color: var(--vp-c-text-1); font-weight: 500; }
.venue { color: var(--vp-c-text-2); }
.open {
  margin-left: 6px; padding: 0 7px; font-size: 12px; white-space: nowrap; text-decoration: none;
  border: 1px solid var(--vp-c-brand-1); border-radius: 10px;
}
.note { display: block; font-size: 13px; color: var(--vp-c-text-3); margin-top: 2px; }
@media (max-width: 560px) { li { grid-template-columns: 1fr; } }
</style>
