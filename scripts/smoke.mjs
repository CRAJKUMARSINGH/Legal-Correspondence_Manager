/**
 * smoke.mjs — production smoke test
 *
 * Runs after `vite build`. Starts the Vite preview server on a random port
 * and asserts that every critical asset is served correctly.
 *
 * Run via: pnpm smoke  (which runs: tsc && vite build && node scripts/smoke.mjs)
 */

import assert from 'node:assert/strict'
import { preview } from 'vite'

const server = await preview({
  configFile: false,
  preview: { host: '127.0.0.1', port: 0, strictPort: false },
})

try {
  const address = server.httpServer.address()
  assert.ok(
    address && typeof address !== 'string',
    'Preview must listen on a TCP port',
  )
  const origin = new URL(`http://127.0.0.1:${address.port}`)

  /**
   * Fetch a path from the preview server and assert status + content-type.
   * Returns the response body as a Buffer.
   */
  async function read(path, expectedType) {
    const url = new URL(path, origin)
    assert.equal(
      url.origin, origin.origin,
      'Smoke requests must stay on the local preview origin',
    )
    const response = await fetch(url, {
      signal: AbortSignal.timeout(10_000),
      redirect: 'error',
    })
    assert.equal(response.status, 200, `${path} returned HTTP ${response.status}`)
    const contentType = response.headers.get('content-type') ?? ''
    assert.match(contentType, expectedType, `${path} content-type: ${contentType}`)
    const bytes = Buffer.from(await response.arrayBuffer())
    assert.ok(bytes.length > 0, `${path} returned an empty response`)
    return bytes
  }

  // ── 1. App shell ─────────────────────────────────────────────────────────
  const html = (await read('/', /text\/html/)).toString()
  assert.match(html, /id="root"/, 'App shell must contain the React mount point #root')

  const script = html.match(/<script\b[^>]*\btype="module"[^>]*\bsrc="([^"]+)"/)?.[1]
  const stylesheet = html.match(/<link\b[^>]*\brel="stylesheet"[^>]*\bhref="(\/[^"]+)"/)?.[1]
  assert.ok(script, 'App shell must link its JavaScript bundle')
  assert.ok(stylesheet, 'App shell must link its CSS bundle')

  // ── 2. Concurrent load test (5 clients × 3 round-trips) ──────────────────
  const streams = Array.from({ length: 5 }, async () => {
    for (let i = 0; i < 3; i++) {
      await read('/', /text\/html/)
      await read(script,     /(?:application|text)\/javascript/)
      await read(stylesheet, /text\/css/)
    }
  })

  // ── 3. Static assets ─────────────────────────────────────────────────────
  const staticChecks = [
    // Favicon
    read('/favicon.svg', /image\/svg\+xml/),

    // Print preview (public/print-preview.html → dist/print-preview.html)
    read('/print-preview.html', /text\/html/).then(bytes => {
      const src = bytes.toString()
      assert.match(src, /नील कंठ|Neel Kanth|print/i, 'print-preview.html must contain expected content')
    }),

    // SNA SPARSH letter PDF
    read('/docs/SNA_SPARSH_SSO_Mapping_DN2_Udaipur.pdf', /application\/pdf/)
      .then(bytes => assert.equal(
        bytes.subarray(0, 5).toString(), '%PDF-',
        'SNA_SPARSH PDF must start with %PDF-',
      )),

    // Neel Kanth deposit refund — PDF
    read('/docs/neel_kanth_deposit_refund_application.pdf', /application\/pdf/)
      .then(bytes => assert.equal(
        bytes.subarray(0, 5).toString(), '%PDF-',
        'neel_kanth PDF must start with %PDF-',
      )),

    // Neel Kanth deposit refund — DOCX (Office Open XML ZIP)
    read('/docs/neel_kanth_deposit_refund_application.docx',
      /application\/(vnd\.openxmlformats|octet-stream|zip)/)
      .then(bytes => {
        // ZIP magic bytes: PK\x03\x04
        assert.equal(bytes[0], 0x50, 'neel_kanth.docx must be a valid ZIP/DOCX')
        assert.equal(bytes[1], 0x4b, 'neel_kanth.docx must be a valid ZIP/DOCX')
      }),
  ]

  // ── 4. Run all checks in parallel ────────────────────────────────────────
  const results = await Promise.allSettled([...streams, ...staticChecks])
  const failures = results.filter(r => r.status === 'rejected')

  if (failures.length > 0) {
    for (const f of failures) console.error('FAIL:', f.reason?.message ?? f.reason)
    throw new AggregateError(
      failures.map(r => r.reason),
      `${failures.length} smoke check(s) failed`,
    )
  }

  console.log(
    '✓ Smoke passed:',
    '15 page loads · 30 bundle requests · favicon · print-preview · 2 PDFs · 1 DOCX',
  )
} finally {
  await server.close()
}
