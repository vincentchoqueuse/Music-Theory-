import { defineConfig } from 'vitepress'
import { reviewPlugin } from './review'

// On GitHub Pages the site lives under /<repository>/; the workflow sets BASE. Locally it is '/'.
const base = process.env.BASE || '/'

export default defineConfig({
  base,
  title: 'Latent Grid',
  description: 'Music as latent structures projected onto discrete grids',
  lang: 'en-GB',
  cleanUrls: true,
  // build output outside docs/, so that the dev server does not watch (and reload on) it
  outDir: '../site-dist',
  markdown: { math: true },
  vite: { plugins: [reviewPlugin()] },
  head: [['link', { rel: 'icon', href: `${base}logo.svg` }]],
  themeConfig: {
    logo: '/logo.svg',
    nav: [
      { text: 'The model', link: '/guide/thesis' },
      { text: 'Library', link: '/library/' },
      { text: 'References', link: '/references' },
    ],
    sidebar: [
      {
        text: 'I. Quantisation: the traditional approach',
        items: [
          { text: '1. The model', link: '/guide/thesis' },
          { text: '2. Projection onto a lattice', link: '/guide/projection' },
          { text: '3. The time grid', link: '/guide/time-grid' },
          { text: '4. Periodic sounds and scales', link: '/guide/sound' },
        ],
      },
      {
        text: 'II. A signal and a decision',
        items: [
          { text: '5. Event generators', link: '/guide/generators' },
          { text: '6. Oscillators that listen', link: '/guide/oscillators' },
        ],
      },
      {
        text: 'Even structures',
        items: [
          { text: '7. Several lines on one grid', link: '/guide/euclidean' },
          { text: '8. Nested projections', link: '/guide/scales' },
          { text: '9. The Fourier view', link: '/guide/fourier' },
        ],
      },
      {
        text: 'Departures from evenness',
        items: [
          { text: '10. Distances to evenness', link: '/guide/tension' },
          { text: '11. Transformations', link: '/guide/transformations' },
          { text: '12. Random latents', link: '/guide/stochastic' },
        ],
      },
      {
        text: 'Ensembles',
        items: [
          { text: '13. Grooves in Fourier space', link: '/guide/grooves' },
          { text: '14. Paths on the chord circle', link: '/guide/progressions' },
        ],
      },
      {
        text: 'Analysis',
        items: [{ text: '15. Reading MIDI files', link: '/guide/midi-analysis' }],
      },
      {
        text: 'Synthesis',
        items: [{ text: '16. Projections', link: '/guide/projections' }],
      },
      {
        text: 'Appendix',
        items: [{ text: 'Symbols', link: '/symbols' }],
      },
      {
        text: 'Detailed notes',
        collapsed: true,
        items: [
          { text: 'The model', link: '/notes/thesis-full' },
          { text: 'Two grids', link: '/notes/grids-full' },
          { text: 'Projection onto a lattice', link: '/notes/projection-full' },
          { text: 'Several lines on one grid', link: '/notes/euclidean-full' },
          { text: 'Nested projections', link: '/notes/scales-full' },
          { text: 'The Fourier view', link: '/notes/fourier-full' },
          { text: 'Distances to evenness', link: '/notes/tension-full' },
          { text: 'Transformations', link: '/notes/transformations-full' },
          { text: 'Random latents', link: '/notes/stochastic-full' },
          { text: 'Grooves in Fourier space', link: '/notes/grooves-full' },
          { text: 'Paths on the chord circle', link: '/notes/progressions-full' },
          { text: 'Reading MIDI files', link: '/notes/midi-analysis-full' },
          { text: 'Projections', link: '/notes/projections-full' },
          { text: 'How compact is a bar of drums?', link: '/notes/representations' },
        ],
      },
    ],
    outline: { level: [2, 3] },
    search: { provider: 'local' },
    footer: { message: 'Latent Grid: a signal-processing view of music.' },
  },
})
