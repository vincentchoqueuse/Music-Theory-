// Review mode, dev server only: the ReviewMode widget posts the reader's comments here and they
// are kept in review/comments.json at the project root (outside docs/, so the dev server does not
// reload on it; ignored by git). GET lists them, POST adds one, DELETE ?id= removes one.
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { dirname } from 'node:path'
import { fileURLToPath } from 'node:url'
import type { Plugin } from 'vite'

const FILE = fileURLToPath(new URL('../../review/comments.json', import.meta.url))

const load = (): any[] => (existsSync(FILE) ? JSON.parse(readFileSync(FILE, 'utf8')) : [])
function save(list: any[]) {
  mkdirSync(dirname(FILE), { recursive: true })
  writeFileSync(FILE, JSON.stringify(list, null, 2) + '\n')
}

export function reviewPlugin(): Plugin {
  return {
    name: 'latentgrid-review',
    apply: 'serve',
    configureServer(server) {
      server.middlewares.use('/__review', (req, res) => {
        const send = (body: unknown) => {
          res.setHeader('Content-Type', 'application/json')
          res.end(JSON.stringify(body))
        }
        if (req.method === 'POST') {
          let raw = ''
          req.on('data', (c) => (raw += c))
          req.on('end', () => {
            const b = JSON.parse(raw || '{}')
            const list = load()
            const id = list.reduce((m, c) => Math.max(m, c.id), 0) + 1
            list.push({
              id,
              page: String(b.page ?? ''),
              step: String(b.step ?? ''),
              quote: String(b.quote ?? '').slice(0, 2000),
              comment: String(b.comment ?? '').slice(0, 5000),
              time: new Date().toISOString(),
            })
            save(list)
            send(list)
          })
        } else if (req.method === 'DELETE') {
          const id = Number(new URL(req.url ?? '', 'http://x').searchParams.get('id'))
          const list = load().filter((c) => c.id !== id)
          save(list)
          send(list)
        } else send(load())
      })
    },
  }
}
