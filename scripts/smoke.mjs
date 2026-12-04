import assert from 'node:assert/strict'
import { preview } from 'vite'

const server = await preview({
  configFile: false,
  preview: { host: '127.0.0.1', port: 0, strictPort: true },
})

try {
  const address = server.httpServer.address()
  assert.ok(address && typeof address !== 'string', 'Preview must listen on a TCP port')
  const origin = new URL(`http://127.0.0.1:${address.port}`)

  async function read(path, expectedType) {
    const url = new URL(path, origin)
    assert.equal(url.origin, origin.origin, 'Smoke requests must stay on the local preview')
    const response = await fetch(url, { signal: AbortSignal.timeout(10_000), redirect: 'error' })
    assert.equal(response.status, 200, `${path} returned HTTP ${response.status}`)
    const contentType = response.headers.get('content-type') ?? ''
    assert.match(contentType, expectedType, `${path} returned ${contentType}`)
    const bytes = Buffer.from(await response.arrayBuffer())
    assert.ok(bytes.length, `${path} returned an empty response`)
    return bytes
  }

  const html = (await read('/', /text\/html/)).toString()
  assert.match(html, /id="root"/, 'Production page must contain the React mount point')
  const script = html.match(/<script\b[^>]*\btype="module"[^>]*\bsrc="([^"]+)"/)?.[1]
  const stylesheet = html.match(/<link\b[^>]*\brel="stylesheet"[^>]*\bhref="(\/[^"]+)"/)?.[1]
  assert.ok(script && stylesheet, 'Production page must link its JavaScript and CSS bundles')

  const streams = Array.from({ length: 5 }, async () => {
    for (let iteration = 0; iteration < 3; iteration++) {
      await read('/', /text\/html/)
      await read(script, /(?:application|text)\/javascript/)
      await read(stylesheet, /text\/css/)
    }
  })
  const results = await Promise.allSettled([
    ...streams,
    read('/favicon.svg', /image\/svg\+xml/),
    read('/docs/SNA_SPARSH_SSO_Mapping_DN2_Udaipur.pdf', /application\/pdf/)
      .then(bytes => assert.equal(bytes.subarray(0, 5).toString(), '%PDF-')),
  ])
  const failures = results.filter(result => result.status === 'rejected')
  if (failures.length) {
    throw new AggregateError(failures.map(result => result.reason), 'Production smoke checks failed')
  }
  console.log('Smoke passed: 15 page loads, 30 bundle requests, favicon, and sample PDF.')
} finally {
  await server.close()
}
