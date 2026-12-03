<script setup lang="ts">
// Review mode (dev server only): select a passage of the page, press "comment", type a remark.
// Each comment is saved with the page, the step (nearest heading above) and the selected text,
// in review/comments.json through the /__review endpoint (see .vitepress/review.ts).
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { useRoute } from 'vitepress'

type Comment = { id: number; page: string; step: string; quote: string; comment: string }
const route = useRoute()
const all = ref<Comment[]>([])
const here = computed(() => all.value.filter((c) => c.page === route.path))
const quote = ref('')     // current selection inside the page
const step = ref('')
const open = ref(false)   // panel
const draft = ref('')
const kept = ref({ quote: '', step: '' }) // what the open panel comments on

const api = (method = 'GET', body?: unknown, query = '') =>
  fetch('/__review' + query, { method, body: body ? JSON.stringify(body) : undefined })
    .then((r) => r.json()).then((l) => (all.value = l))

// the nearest heading above a node of the page
function headingAbove(node: Node | null): string {
  const doc = document.querySelector('.vp-doc')
  if (!doc || !node) return ''
  let last = ''
  for (const h of doc.querySelectorAll('h1, h2, h3')) {
    if (h.compareDocumentPosition(node) & Node.DOCUMENT_POSITION_FOLLOWING || h.contains(node)) last = h.textContent ?? ''
    else break
  }
  return last.replace(/​/g, '').trim()
}
function onSelection() {
  const s = document.getSelection()
  const doc = document.querySelector('.vp-doc')
  if (!s || s.isCollapsed || !doc || !doc.contains(s.anchorNode)) { quote.value = ''; return }
  quote.value = s.toString().replace(/\s+/g, ' ').trim()
  step.value = headingAbove(s.anchorNode)
}
function start(withQuote: boolean) {
  kept.value = withQuote ? { quote: quote.value, step: step.value } : { quote: '', step: '' }
  draft.value = ''
  open.value = true
}
async function send() {
  if (!draft.value.trim()) return
  await api('POST', { page: route.path, ...kept.value, comment: draft.value.trim() })
  draft.value = ''
  kept.value = { quote: '', step: '' }
  document.getSelection()?.removeAllRanges()
}
onMounted(() => { api(); document.addEventListener('selectionchange', onSelection) })
onUnmounted(() => document.removeEventListener('selectionchange', onSelection))
</script>

<template>
  <div class="rv">
    <button v-if="quote && !open" class="rv-pill rv-main" @pointerdown.prevent @click="start(true)">💬 comment the selection</button>
    <button v-else-if="!open" class="rv-pill" @click="start(false)">💬 {{ here.length || '' }}</button>
    <div v-if="open" class="rv-panel">
      <div class="rv-head">
        <b>Review</b> <span>{{ route.path }}</span>
        <button class="rv-x" @click="open = false">✕</button>
      </div>
      <blockquote v-if="kept.quote">{{ kept.quote }}</blockquote>
      <div v-else class="rv-note">Comment on the whole page (select a passage first to comment on it).</div>
      <textarea v-model="draft" rows="3" placeholder="Your remark…" />
      <button class="rv-send" :disabled="!draft.trim()" @click="send">save</button>
      <ul v-if="here.length">
        <li v-for="c in here" :key="c.id">
          <button class="rv-x" title="delete" @click="api('DELETE', undefined, '?id=' + c.id)">✕</button>
          <div v-if="c.step" class="rv-step">{{ c.step }}</div>
          <blockquote v-if="c.quote">{{ c.quote }}</blockquote>
          <div>{{ c.comment }}</div>
        </li>
      </ul>
    </div>
  </div>
</template>

<style scoped>
.rv { position: fixed; right: 16px; bottom: 16px; z-index: 100; font-size: 14px; }
.rv-pill { padding: 8px 14px; border-radius: 20px; border: 1px solid var(--vp-c-divider); background: var(--vp-c-bg-elv);
  box-shadow: var(--vp-shadow-2); color: var(--vp-c-text-1); }
.rv-main { background: var(--vp-c-brand-1); color: #fff; border-color: transparent; font-weight: 600; }
.rv-panel { width: min(380px, calc(100vw - 32px)); max-height: 70vh; overflow: auto; padding: 12px; border-radius: 10px;
  border: 1px solid var(--vp-c-divider); background: var(--vp-c-bg-elv); box-shadow: var(--vp-shadow-3); }
.rv-head { display: flex; gap: 8px; align-items: baseline; margin-bottom: 8px; }
.rv-head span { color: var(--vp-c-text-2); font-size: 12px; flex: 1; overflow: hidden; text-overflow: ellipsis; }
.rv-x { color: var(--vp-c-text-2); padding: 0 4px; float: right; }
blockquote { margin: 6px 0; padding-left: 8px; border-left: 3px solid var(--vp-c-brand-1); color: var(--vp-c-text-2);
  font-size: 13px; max-height: 5.5em; overflow: hidden; }
.rv-note, .rv-step { color: var(--vp-c-text-2); font-size: 12px; }
textarea { width: 100%; padding: 6px 8px; border: 1px solid var(--vp-c-divider); border-radius: 6px; background: var(--vp-c-bg);
  font-size: 16px; }
.rv-send { margin-top: 6px; padding: 5px 14px; border-radius: 6px; background: var(--vp-c-brand-1); color: #fff; font-weight: 600; }
.rv-send:disabled { opacity: 0.4; }
ul { list-style: none; margin: 12px 0 0; padding: 0; }
li { padding: 8px 0; border-top: 1px solid var(--vp-c-divider); }
</style>
