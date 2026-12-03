// npm always ships every README* file, which would publish the local-only README.local.md.
// So we publish from publish/, a copy holding only the public files: `npm publish ./publish`.
import { cpSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs'

const out = new URL('../publish/', import.meta.url)
rmSync(out, { recursive: true, force: true })
mkdirSync(out)
const pkg = JSON.parse(readFileSync(new URL('../package.json', import.meta.url)))
delete pkg.devDependencies
delete pkg.scripts
writeFileSync(new URL('package.json', out), `${JSON.stringify(pkg, null, 2)}\n`)
for (const f of pkg.files) cpSync(new URL(`../${f}`, import.meta.url), new URL(f, out), { recursive: true })
console.log(`Staged ${pkg.name}@${pkg.version} in publish/. Publish with: npm publish ./publish`)
