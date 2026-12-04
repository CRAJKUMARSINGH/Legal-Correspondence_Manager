# Netlify link and branch audit

## Repository branches

The local checkout and GitHub remote exposed one branch, `main`. The drafting flows are UI paths under `src/components/CorrList.tsx` and `src/components/DraftModal.tsx`.

## Landing page and document paths

| Path | Finding and change |
| --- | --- |
| `/#dashboard`, `/#cases`, `/#correspondence`, `/#timeline` | The header tabs now have shareable links, support reload and browser history, and identify the current page. |
| Dashboard shortcuts | Their labels now match the lists they open. |
| Browser tab icon | The browser's fallback request for `/favicon.ico` returned 404. The page now declares a bundled icon. |
| `/docs/*` | Five documents ship in the build. Removed the catch-all rewrite so missing documents can return a 404. Corrected the example that linked to an SNA HTML file absent from the deployment assets. |
| Generated document links | The publish script emits hosted links when `NETLIFY_SITE` is set and URL-encodes the filenames. |
| Saved letter print view | Escapes letter text and metadata, and requests a supported font family from Google Fonts. |
| Draft actions | Reminder and payment demand now have accessible names. The other entry points are escalation, improve letter, and fresh legal notice. |

## Live obstructions

| Endpoint | Observed result |
| --- | --- |
| `https://legal-correspondence-manager.netlify.app/` | HTTP 404. This hostname was the document script's former default. The repository does not identify a working production hostname. The live landing page and its links remain unverified. |
| Luminaire `/api/cases` and `/api/correspondence` | Both configured endpoints returned HTTP 404. The app displays the sync error on the page. A working endpoint is required to verify import. |
| OpenAI generation | Requires a valid API key. Local smoke testing uses a mocked response. |

## Local verification

TypeScript and the Vite production build passed with an isolated output directory. A browser smoke test exercised the four tabs, Back, direct reload, all five drafting entry points, and reminder generation, revision and save with a mocked OpenAI response. All five published document URLs served the expected file bytes from the built output.
