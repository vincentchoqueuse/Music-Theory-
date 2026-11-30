<script setup lang="ts">
// Inline citation: <Cite k="toussaint2005" /> → "Toussaint (2005)", linked to its entry on the references page.
// Several keys of the same author: <Cite k="toussaint2005,toussaint2013" /> → "Toussaint (2005, 2013)".
import { computed } from 'vue'
import { withBase } from 'vitepress'
import { byKey } from '../data/references'

const props = defineProps<{ k: string }>()
const refs = computed(() => props.k.split(',').map((s) => byKey[s.trim()]).filter(Boolean))
const href = (key: string) => withBase(`/references#${key}`)
</script>

<template>
  <span v-if="refs.length" class="lg-cite">{{ refs[0].short }} (<template v-for="(r, n) in refs" :key="r.key"><a
        :href="href(r.key)" :title="r.title">{{ r.year || 'n.d.' }}</a><template v-if="n < refs.length - 1">, </template></template>)</span>
  <span v-else class="lg-cite-missing">[{{ k }}?]</span>
</template>

<style scoped>
.lg-cite a { text-decoration: none; font-weight: 500; }
.lg-cite a:hover { text-decoration: underline; }
.lg-cite-missing { color: var(--vp-c-danger-1); }
</style>
