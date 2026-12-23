<img src=".github/assets/banner.jpg" width="100%" alt="Airflow. You speak. Your computer does">

<br>

<p align="center">
  <a href="LICENSE"><img src="https://shieldcn.dev/badge/license-Apache%202.0.svg?logo=lu:Scale&variant=secondary&mode=dark&font=geist" alt="Apache 2.0 license" /></a>
  &nbsp;
  <img src="https://shieldcn.dev/badge/runtime-Python%203.12.svg?logo=python&variant=secondary&mode=dark&font=geist" alt="Runtime in Python 3.12" />
  &nbsp;
  <a href="#languages-and-control"><img src="https://shieldcn.dev/badge/languages-multilingual.svg?logo=lu:Languages&variant=secondary&mode=dark&font=geist" alt="Multilingual" /></a>
  &nbsp;
  <a href="documentation/PORTING.md"><img src="https://shieldcn.dev/badge/core-cross%20platform.svg?logo=lu:Monitor&variant=secondary&mode=dark&font=geist" alt="Cross-platform core" /></a>
</p>

# Airflow

Airflow is an open-source, multilingual voice agent that drives a Mac. It can start working while
you speak. Most everyday commands run on your Mac with no model. For longer tasks you can connect a
planner: a cloud account or a server of your own.

It needs macOS 14 or later on Apple Silicon. [Download the app](#install-it) or
[try it without touching your computer](#try-it-without-touching-your-computer).

<!-- LAUNCH VIDEO: put the link or the picture of the video on the next line. -->

<br>

## How it works

Say **“Open Notes and type hello.”** Airflow can open Notes while you’re still speaking.
It waits for the app to appear, finds the text field, then types “hello.” If Notes fails to
open, Airflow stops. Opening Notes takes no model. Typing in the app that was just opened takes one:
today, that is the planner you connect.

<br>

![A spoken command can run directly, use on-screen controls or go to an optional cloud service.](.github/assets/architecture.svg)

<br>

- **Familiar commands** like “Open Notes” can run locally as soon as the words are clear.
- **On-screen actions** like “Press Preview” depend on the current window. Airflow reads the
  controls and checks that the button is still there before clicking.
- **Cloud planning** is [optional](#optional-cloud-planning). If you enable it, a planner can
  take on a longer task or help with a step Airflow couldn’t finish locally. It answers with short
  lines such as `press #12`, and your Mac checks and runs each one.
- **Live conversation** is a separate option that streams audio to your chosen provider.
  Your computer still runs the actions and handles stop requests.

<br>

<details open>
<summary>Watch Notes open before the sentence ends</summary>

<br>

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset=".github/assets/trace.svg">
  <img src=".github/assets/trace.gif" width="100%" alt="Airflow opens Notes while you speak and types “hello” once Notes is ready.">
</picture>

[View the still diagram](.github/assets/trace.svg). The animation illustrates the order of events.

</details>

<br>

<details open>
<summary>What if the Preview button disappears?</summary>

<br>

Airflow can read the button names the app provides or look for text in the window.
If it can’t verify the same button in the expected window, it skips the click.

![Airflow finds Preview, checks the window again and skips the click if the button changed.](.github/assets/selector.svg)

</details>

<br>

## What you can ask for

- **Everyday commands**, with no model: open an app or a site, tabs, windows, scroll, zoom, copy and
  paste, volume, playback, dictated text, or a control by its name.
- **Longer tasks**, with a planner: “find out what year Ada Lovelace was born and write it in this
  note.” What one screen shows and a later one needs is written down, so the planner doesn’t go back
  to look.
- **Something that hasn’t happened yet**: “as soon as the parcel is delivered, press Sign.” The
  planner prepares the press, and your Mac makes it when the words show. While nothing new
  happens a quick model keeps watch, and a stronger one decides when something does.
- **Things that move**: the planner says where to go, and your Mac works the arrow keys. It can
  steer something around walls, place pieces that fall and aim at a point.

<br>

## Setup

### Install it

Download the signed app from the [latest release](https://github.com/galfrevn/airflow/releases/latest) and drag
it to Applications. The first time it opens it downloads its engine and models, about 1.4 GB, and
guides you through the permissions. Then hold right Option, say “open Notes” and let go; press Escape
twice to stop. It tells you when there is a newer version and installs it if you accept.

### Try it without touching your computer

For the offline demo, use Python 3.12 or 3.13 and [uv](https://docs.astral.sh/uv/). The packages it
installs take about 1.3 GB of disk.

```sh
git clone https://github.com/galfrevn/airflow.git
cd airflow
uv sync --locked
.venv/bin/python -m tools.checks.demo --lang en "open Notes"
```

The demo prints the actions Airflow would take on a simulated desktop. It runs offline
without a microphone, model downloads or control of your computer.

### Run it from the code

The first line is optional. It installs the two small models trained for Airflow, which pick a control
on the Mac, and a lighter copy of the speech model: 1.3 GB, with the [GitHub CLI](https://cli.github.com)
signed in. Without them, what the rules don’t know goes to the account you choose.

```sh
.venv/bin/python tools/packaging/install_models.py --download
printf '%s\n' "your-openrouter-key" | .venv/bin/python -m runtime.secrets OPENROUTER_API_KEY
.venv/bin/python -m runtime --doctor
.venv/bin/python -m runtime
```

The second line is optional too and turns [cloud planning](#optional-cloud-planning) on. Without the
models of the first line, the first start downloads the public speech model, about 2.5 GB. macOS asks
you to allow the microphone, Accessibility and Input Monitoring for your terminal. macOS 27.3 calls the
second one System & App Protection Override. Screen Recording is optional: without it the planner gets
no picture. The
[setup guide](documentation/SETUP.md) covers the permissions, other providers, servers on your own
Mac and the menu bar app.

<br>

## Languages and control

Hold **right Option** while speaking. Release it to finish the command. Press **Escape twice**
to stop.

Airflow has [25 language packs](data/lang/). English and Spanish have the widest coverage.
The other 23 are experimental. See [example commands](documentation/USE_CASES.md).

> [!IMPORTANT]
> Airflow can act without asking for confirmation, including sending messages and deleting
> files. Use **Guide** mode if you want it to show you what to do without taking those actions.

<br>

## Optional cloud planning

Cloud planning is off by default. If you enable it, your provider can receive the transcript,
window text, action history and, depending on your settings, screenshots. Live conversation
is a separate opt-in mode that streams microphone audio and shares window images by default.

You choose the account and the model: a quick one, a strong one, or an open one on a server of
your own Mac. Review [privacy and permissions](documentation/PRIVACY.md) before
[connecting a provider](documentation/INTELLIGENCE.md).

<br>

## Limits

- **Long tasks can fail.** The same request can work once and not the next time. The
  [benchmarks](documentation/BENCHMARKS.md) show how often, with the runs that went worse.
- **Long tasks can cost dollars.** The ten web tasks of a pass cost about US$16 with the strongest
  model. One request stops at US$10 unless you change it in **Settings > Behavior**. See
  [which model runs and what it costs](documentation/INTELLIGENCE.md#which-model-runs-and-what-it-costs).
- **Pictures are sent as they are.** A cloud planner that reads pictures gets the window in front on
  every turn. You can turn that off in **Settings > Screen**.
- **Only macOS for now.** The [core](documentation/PORTING.md) is tested on Linux and Windows too, but
  nothing controls their desktops yet.

<br>

## Documentation

- [Architecture](documentation/ARCHITECTURE.md) follows a command from speech to execution.
- [Model Context Protocol](documentation/MCP.md) explains how other agents can use the same controls.
- [Benchmarks](documentation/BENCHMARKS.md) has every number with its method.
- [Contributing](documentation/CONTRIBUTING.md) explains how to make and test a change.
- [Documentation index](documentation/README.md) lists all setup, testing and release guides.

<br>

## License

[Apache License 2.0](LICENSE). See [NOTICE](NOTICE) for the original MIT notice and
[third-party licenses](documentation/THIRD_PARTY.md) for bundled components and models.
