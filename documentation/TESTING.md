# Choosing tests

Run only the tests that exercise the change. Include the caller and any shared contract that
changed. Keep unrelated suites out of the local run. Use fakes for the screen, apps, hardware,
models and network. No live commands or downloads are needed. A fake that stands in for the Mac
must answer in the types the Mac answers in, not convenient Python ones: a long text read whole
past the host's cut, a node's children as the host's own array, a page address as a URL object.
`tests/actions/test_background_host_types.py` is the model to follow.

## Find and run one behavior

From the repository root, list cases without running their test bodies.

```sh
.venv/bin/python -m pytest --collect-only -q tests/vision
.venv/bin/python -m pytest --collect-only -q
```

Choose a file, a name within that file or the smallest set of related files.

```sh
.venv/bin/python -m pytest -q tests/routing/test_general.py
.venv/bin/python -m pytest -q tests/vision/test_surfaces.py -k hidden
.venv/bin/python -m pytest -q tests/safety/test_direct.py tests/safety/test_confirm_stop.py
swift test --package-path clients/macos --filter everyClipKnowsItsStep
```

Use `make test` only for integration or an explicit full run. The [Python workflow](../.github/workflows/python.yml)
runs the suite on Ubuntu for pull requests. Pushes to main also cover macOS and a portable
subset on Windows. The [Swift workflow](../.github/workflows/swift.yml) covers the macOS client. The
[Rust workflow](../.github/workflows/rust.yml) tests the `wire` crate on Ubuntu and builds and tests
`transport` and `native` on Windows, with `cargo test --locked` in each crate.
The benchmarks in the table use simulated inputs. Running live benchmarks is a separate operation.

## Python inventory

Counts from pytest collection on 2026-12-23: 25,359 cases in 1444 files. Each parameter
combination has its own case. Dialog tests cover the optional review mode.

| Folder under [tests](../tests) | Cases | Files | What a failure points to |
|---|---:|---:|---|
| [accessibility](../tests/accessibility) | 642 | 53 | Reading controls, focus, windows and menus |
| [actions](../tests/actions) | 2,410 | 135 | Keyboard, text, clipboard, pointer and drag operations |
| [aiming](../tests/aiming) | 78 | 5 | Aiming at a point and clearing a board |
| [benchmarks](../tests/benchmarks) | 2,178 | 79 | Simulated tasks, expected results and scoring |
| [closer](../tests/closer) | 51 | 4 | The part of a picture the planner asked to see larger |
| [commands](../tests/commands) | 1,135 | 80 | Partial speech, command ordering, cancellation and replay |
| [files](../tests/files) | 154 | 7 | Work on the person's files by path |
| [host](../tests/host) | 85 | 8 | Platform interfaces and their fakes |
| [inference](../tests/inference) | 523 | 23 | Local model inputs, selection and inference adapters |
| [judge](../tests/judge) | 118 | 11 | Questions to the judge and its local fallback |
| [moving](../tests/moving) | 228 | 18 | Lines prepared for things that move or show up |
| [packaging](../tests/packaging) | 814 | 48 | Build manifests, distribution and installation |
| [placing](../tests/placing) | 74 | 5 | Placing pieces that fall |
| [planning](../tests/planning) | 3,978 | 252 | Sessions, evidence, progress and completion |
| [privacy](../tests/privacy) | 809 | 50 | Redaction, cloud boundaries, sensitive fields and captures |
| [protocol](../tests/protocol) | 795 | 47 | Messages between the core and the client |
| [providers](../tests/providers) | 906 | 49 | Planner adapters, responses and errors |
| [reacting](../tests/reacting) | 145 | 6 | Clicking what shows up or changes color |
| [realtime](../tests/realtime) | 640 | 69 | The live conversation, its tools and interruptions |
| [routing](../tests/routing) | 3,817 | 104 | Spoken commands, languages, search and app resolution |
| [safety](../tests/safety) | 880 | 53 | Risk classification, execution policy, stop and stale targets |
| [steering](../tests/steering) | 41 | 5 | Routes and keys for what moves by itself |
| [support](../tests/support) | 31 | 6 | Shared test fixtures and helpers |
| [system](../tests/system) | 639 | 59 | Startup, configuration, service and local server |
| [training](../tests/training) | 65 | 6 | Dataset preparation and training utilities |
| [transcription](../tests/transcription) | 609 | 45 | Speech recognition, vocabulary, names and corrections |
| [vision](../tests/vision) | 1,712 | 104 | Screen text, image boundaries, visible targets and coordinates |
| [voice](../tests/voice) | 560 | 55 | Audio processing, activation and listening |
| [wordwait](../tests/wordwait) | 50 | 3 | Lines that wait for words |
| [world](../tests/world) | 1,192 | 55 | Learned skills, their storage and replay |

## Task benchmark

`data/eval/agent_tasks.yaml` holds the task benchmark: 55 multi-step requests, each with a Spanish
and an English wording, a `max_seconds` and one or more `tags` (`web`, `search`, `answer`, `files`,
`cross-app`, `turns`, `draw`, `follow` and so on). `python -m benchmark.tasks --file
data/eval/agent_tasks.yaml --list` prints them and runs none; `--tags` runs a subset. The runner is
`benchmark/tasks.py`, and every check reads the state the Mac ends in: the address, the title, the
front app, visible text, page text, the clipboard, files, the answer, or the lines the agent carried
out. Each run uses a scratch folder directly in the user's home folder,
`~/airflow-benchmark-sandbox` (`benchmark/sandbox.py`): created empty and seeded with `alpha.txt`,
`beta.txt` and `gamma.txt`, then removed, so Finder and TextEdit touch only that folder. Three tasks
also give `follow`, a second request said after the first ends and checked from the same state.
[BENCHMARKS.md](BENCHMARKS.md) covers the rest of the harness.

## macOS client

[clients/macos/Tests](../clients/macos/Tests) contains 652 Swift Testing declarations in 102 files.
Some have multiple arguments. Their count is separate from pytest cases.

| Target | Declarations | Coverage |
|---|---:|---|
| AirflowCoreTests | 48 | Core state and service coordination |
| AirflowProtocolTests | 46 | Wire format and decoding |
| AirflowSetupTests | 85 | Installation and setup |
| AirflowTests | 20 | App integration, permissions and menu bar |
| AirflowUITests | 453 | Onboarding, preferences, status and overlays |

## First run on a clean Mac

The [first run workflow](../.github/workflows/firstrun.yml) does what a person does the first time,
on hosted Macs with macOS 26 and macOS 15 that never had Airflow. Fakes cannot find what it looks for:
a crash that only appears with the SDK a release is built with, or a window that does not come back
after System Settings. Start it from the Actions page or with `gh`.

```sh
gh workflow run firstrun.yml
gh workflow run firstrun.yml -f release=v0.2.0
```

Without `release` it builds the disk image of the commit on the same runner and with the same pinned
Xcode as a release ([toolchain.json](../tools/packaging/toolchain.json)), signed ad hoc, and takes the
engine from the latest published release. The steps are in
[journey.py](../tools/checks/firstrun/journey.py):

1. Install the app in Applications, open it and wait for the welcome window.
2. Press the microphone button and Allow in the question macOS shows.
3. Turn on Airflow for Input Monitoring, Accessibility and Screen Recording with the switches of System
   Settings, sign with an administrator added for the run, and accept Quit & Reopen when macOS offers it.
   Input Monitoring goes first because Accessibility gives it too. Then close System Settings and expect
   the window in front without opening the app again.
4. Wait for the engine to download and start, then greet the installed core and expect `ready`.
5. Open the app again while the addresses of the release go nowhere.

After each step the app must be the same live process, with no new crash report and its window the first
one on the screen. While System Settings may still ask to quit and reopen, the window may wait behind it.
A step that leaves the window behind is reported and the run goes on; a crash ends it. The job fails with one sentence, and its artifact keeps a picture of every step, the crash reports, the
system log and `summary.md`.

When a switch does not move, the permission is written in the permission database of macOS, which the
hosted runners leave writable. The run can still pass, but its first line sends you to the notes.
The driver refuses to start outside a hosted GitHub runner: it never runs on a person's Mac. Its logic is tested with a pretend Mac in
`tests/packaging/test_firstrun_*.py`.
