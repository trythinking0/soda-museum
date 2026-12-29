# Repository instructions

- Keep the viewer self-contained. Never introduce runtime network calls, telemetry or remote fonts.
- Edit the DOM, styles and UI callbacks in src/ui.html. Edit rendering and camera behavior in src/viewer.js. Use ES modules, descriptive names and Prettier defaults.
- Preserve accessible button names, keyboard controls, touch gestures and reduced-motion behavior. Test interrupted camera transitions.
- Treat assets/model.bin and assets/print.png as generated inputs. Regenerate through tools/ as documented in CONTRIBUTING.md. Do not edit the binary by hand or commit dist, secrets, font files or local paths.
- Use Node 24. Run npm ci, npm run lint and npm test. Run python3 -m py_compile tools/*.py for generator changes. Inspect the built HTML offline in desktop and mobile layouts for rendering changes.
- In PR reviews, prioritize reproducible regressions, malformed buffers, broken offline behavior, clipping, resource leaks and unnecessary workflow privileges. Give file and line references, reproduction steps and impact. Separate optional suggestions from blockers.
- For triage, distinguish verified observations from hypotheses. Report missing checks. Leave merges and releases to the human maintainer unless explicitly authorized.
