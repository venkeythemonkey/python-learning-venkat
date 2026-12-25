# Verification

- Local CPython 3.14.10. tools/validate.py passed structure, links, bank consistency, near-duplicate prompt detection, 1,381 reference runs, 180 alternative runs and 115 failing debug starters. Expected outputs are generated from trusted reference code. This is a regression check, not an independent proof of teaching correctness.
- Eight project tests passed, including archive validation, rejected outputs, alternate configuration and failure recovery. Two million synthetic rows reconciled in streaming and chunked processing.
- Eleven native lab tests passed. Windows and WSL browser behaviour have not been independently verified.
- V8 with minimal document stubs rendered all 16 main routes. This does not exercise an actual browser, worker, IndexedDB or CSS layout.
- No live browser verification yet. Dependencies could not download, localhost sockets were blocked and no installed Chromium was available. Browser execution, stop/timeout, offline loading, persistence, restore and visual inspection require a connected installation. Pages deployment is unverified.
- Additional V8 coverage rendered 1,194 main and detail routes including exercises, quizzes and interviews with a mock document. Verified handler names, linked IDs, backup object round-trip, weak topic updates, successful retries and lesson reset.
- Three CPython worker-harness tests passed, including every reference case, custom input, wrong answers, exceptions and an output cap. Python inside WebAssembly is still unverified.
- A separate Chromium workflow job uses tools/browser_check.py against a repository subpath with outside requests blocked. Its screenshots are available as a GitHub Actions artifact after the job runs. It has not run in this environment.
