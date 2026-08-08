# Developer guide — Mac & Linux (Pants)

This repo uses [Pants](https://www.pantsbuild.org/) for builds, tests, and packaging.  
Production runs on **linux x86_64**. Developer setups follow one rule:

| Host | How you run Pants |
|------|-------------------|
| **Linux x86_64** | Native — `pants …` directly on the machine |
| **Mac (Apple Silicon)** | Docker via Colima — `pants local …` (linux/amd64, same as prod) |

Mac developers **do not** run `pants` on the host for builds/tests/packages. That avoids wrong-arch wheels, protoc issues, and “works on my Mac” drift. Everything that matters goes through **`pants local`**, which runs Pants inside a **linux/amd64** container.

---

## Quick reference

```bash
# ── Mac only: start Colima (once per reboot) ──
colima start --cpu 4 --memory 8 --vm-type vz --mount-type virtiofs

# ── Mac: prefix every Pants command with "local" ──
pants local test ai/sentiment::
pants local run ai/sentiment:app@parametrize=cpu -- run_app_parser
pants local package ai/sentiment:app@parametrize=cpu

# ── Linux x86_64: no prefix ──
pants test ai/sentiment::
pants run ai/sentiment:app@parametrize=cpu -- run_app_parser
pants package ai/sentiment:app@parametrize=cpu
```

---

## Architecture

```text
 Production          Linux x86_64 dev        Mac (M4/M5) dev
 linux/amd64         native pants            Colima + pants local
      │                    │                        │
      └────────────────────┴────────────────────────┘
                    same lockfiles
              (cpu / cuda / neuron resolves)
              generated on linux/amd64
```

**Resolves (backends, not CPU arch):**

| Resolve | Lockfile | Use case |
|---------|----------|----------|
| `default_cpu` | `3rdParty/requirements-cpu.lock` | CPU / ONNX |
| `default_cuda` | `3rdParty/requirements-cuda.lock` | CUDA |
| `default_neuron` | `3rdParty/requirements-neuron.lock` | AWS Neuron |

Architecture is **not** a separate resolve. Mac gets prod parity by always using **linux/amd64 Docker**.

---

## Prerequisites

### Linux x86_64

| Tool | Notes |
|------|--------|
| Python 3.10 | Must satisfy `==3.10.*` in `pants.toml` |
| [Pants 2.24](https://www.pantsbuild.org/) | Installed on PATH |
| Docker | Optional — only for building app Docker images |

### Mac (Apple Silicon)

| Tool | Install |
|------|---------|
| [Colima](https://github.com/abiosoft/colima) | `brew install colima` |
| Docker CLI | `brew install docker` (Colima provides the daemon) |
| Pants on host | Optional — only needed to bootstrap `pants local` (install via `get-pants.sh`) |
| Cursor / editor | Edit code on the Mac host as usual |

**Recommended Colima profile (16 GB Mac, e.g. MacBook Air M5):**

```bash
colima start \
  --cpu 4 \
  --memory 8 \
  --disk 60 \
  --vm-type vz \
  --mount-type virtiofs
```

| Mac RAM | Colima `--memory` |
|---------|-------------------|
| 16 GB | 8 GB (do not exceed — leave room for macOS + Cursor) |
| 24 GB+ | 10–12 GB |

Check Colima is running:

```bash
colima status
docker info
```

---

## One-time setup

### 1. Clone and env files

```bash
git clone <repo-url>
cd ai-workspace

# App/runtime secrets (for running services)
cp .envrc.sample .envrc
# Edit .envrc — set TRITON_INFERENCE_URL, etc.

# Build env for Docker (already in repo)
# .envrc.build sets DOCKER_DEFAULT_PLATFORM=linux/amd64
```

### 2. Build the Pants dev Docker image

This image is the Linux environment Mac developers use for every `pants local` command.

**On Mac** (host Pants bootstraps the image build):

```bash
colima start --cpu 4 --memory 8 --vm-type vz --mount-type virtiofs
pants package :pants_cpu_linux_environment
docker tag pants_cpu_linux_environment:latest pants_cpu_linux_environment:latest
```

**On Linux x86_64** (same command if you need to rebuild the dev image):

```bash
pants package :pants_cpu_linux_environment
```

Verify:

```bash
docker images pants_cpu_linux_environment
# REPOSITORY                     TAG       ...
# pants_cpu_linux_environment    latest    ...
```

### 3. Smoke test

**Mac:**

```bash
pants local help goals
```

**Linux:**

```bash
pants help goals
```

---

## Daily development

### Rule for Mac developers

> If you would type `pants X`, type **`pants local X`** instead.

Examples:

| Task | Mac | Linux x86_64 |
|------|-----|--------------|
| Run tests | `pants local test ai/sentiment::` | `pants test ai/sentiment::` |
| Lint | `pants local lint ai/sentiment::` | `pants lint ai/sentiment::` |
| Format check | `pants local fmt --check ai::` | `pants fmt --check ai::` |
| Typecheck | `pants local check ai::` | `pants check ai::` |
| Build pex | `pants local package ai/sentiment:app@parametrize=cpu` | `pants package ai/sentiment:app@parametrize=cpu` |
| Run app | `pants local run ai/sentiment:app@parametrize=cpu -- run_app_parser` | `pants run ai/sentiment:app@parametrize=cpu -- run_app_parser` |

### Sentiment app example

The CPU sentiment service entrypoint is `cli/run_cli.py`. Modes:

- `run_app_parser` — start the API consumer
- `trace_model` — trace/export model (neuron/cuda/cpu)

**Run the app (requires Triton URL in environment):**

```bash
# Linux
export TRITON_INFERENCE_URL=localhost:8001
pants run ai/sentiment:app@parametrize=cpu -- run_app_parser

# Mac
export TRITON_INFERENCE_URL=localhost:8001
pants local run ai/sentiment:app@parametrize=cpu -- run_app_parser
```

`--` separates Pants args from app args. Everything after `--` is passed to the app.

### Parametrize backends

Targets use `@parametrize=cpu|cuda|neuron` for the ML backend:

```bash
# CPU (most local dev)
pants local package ai/sentiment:app@parametrize=cpu      # Mac
pants package ai/sentiment:app@parametrize=cpu            # Linux

# CUDA / Neuron — typically Linux CI or GPU hosts
pants package ai/sentiment:app@parametrize=cuda
pants package ai/sentiment:app@parametrize=neuron
```

---

## Before opening a PR (Mac checklist)

Because `pants local` already uses **linux/amd64**, your local build **is** the prod-architecture check. Run:

```bash
colima start   # if not running

pants local lint ai::
pants local test ai/sentiment::
pants local package ai/sentiment:app@parametrize=cpu
# Add any other targets your change touches
```

If these pass on Mac via `pants local`, you have validated **the same architecture as production** and Linux x86_64 CI.

---

## Lockfiles

Lockfiles are shared across Mac and Linux. Regenerate them **inside linux/amd64** so Linux prod wheels are correct.

| Resolve | Command (Mac) | Command (Linux) |
|---------|---------------|-------------------|
| CPU | `pants local generate-lockfile-cpu` | `pants generate-lockfile-cpu` |
| CUDA | `pants local generate-lockfile-cuda` | `pants generate-lockfile-cuda` |
| Neuron | `pants local generate-lockfile-neuron` | `pants generate-lockfile-neuron` |

**Policy:** CI on linux/amd64 is the source of truth for lockfiles at release time. After changing `3rdParty/requirements-*.txt`, regenerate and commit the lockfile.

CPU resolve uses extra PyPI indexes from `pants.cpu.toml` (PyTorch CPU wheels).

---

## How `pants local` works

The alias in `pants.toml`:

```toml
local = '--no-pantsd run :local -- '
```

runs the `:local` shell target in root `BUILD`, which:

1. Starts a **linux/amd64** container from `pants_cpu_linux_environment:latest`
2. Mounts the repo at `/app/workdir`
3. Mounts Docker volume `pants-cache` for Pants/pex caches
4. Loads env from `.envrc.build` (`DOCKER_DEFAULT_PLATFORM=linux/amd64`, etc.)
5. Runs Pants with `pants.docker.toml` (lower memory / LMDB limits; LMDB store on `/tmp/pants-lmdb` inside the container so the shared `pants-cache` volume only holds pip/pex caches)

You edit files on the host; Pants reads/writes them through the mount.

---

## Packaging & Docker images (app)

See root `README.md` § AI/ML Ops for full image pipeline. Short version:

```bash
# Mac
pants local package ai/sentiment:app-srcs@parametrize=cpu
pants local package ai/sentiment:app-deps@parametrize=cpu
pants local package ai/sentiment:app@parametrize=cpu

# Linux
pants package ai/sentiment:app-srcs@parametrize=cpu
pants package ai/sentiment:app-deps@parametrize=cpu
pants package ai/sentiment:app@parametrize=cpu
```

Outputs land under `dist/`.

---

## Troubleshooting

### Colima not running

```text
Cannot connect to the Docker daemon
```

```bash
colima start --cpu 4 --memory 8 --vm-type vz --mount-type virtiofs
```

### Dev image missing

```text
Unable to find image 'pants_cpu_linux_environment:latest' locally
```

```bash
pants package :pants_cpu_linux_environment
```

### LMDB / “Cannot allocate memory” inside Docker

`pants.docker.toml` lowers Pants cache limits for containers. If errors persist:

```bash
colima stop
docker volume rm pants-cache   # clears cached state — next build will be slower
colima start --cpu 4 --memory 8 --vm-type vz --mount-type virtiofs
```

Ensure Colima memory is **8 GB on 16 GB Macs**, not higher.

### “Resource temporarily unavailable” / BUILD read errors

Usually concurrent Pants + LMDB pressure in Docker. Fix:

1. Stop other `pants local` processes
2. Clear `pants-cache` volume (above)
3. Retry with `--no-pantsd` (already set by `pants local`)

### Mac developer ran host `pants` by mistake

Symptoms: wrong torch wheel, protoc “Bad CPU type”, missing deps.

**Fix:** Use `pants local …` only. Do not rely on host `pants run` / `pants package` on Mac.

### Slow builds on Mac

Expected — **linux/amd64 emulation** on Apple Silicon. M4/M5 makes it acceptable; first build is slowest (cache warm-up). Subsequent builds reuse `pants-cache` volume.

---

## FAQ

**Why not run Pants natively on Mac?**  
Production is linux x86_64. Native Mac builds pull macOS wheels and different tooling paths. One Docker path keeps dev and prod aligned.

**Why not Dev Containers?**  
Valid option for 24 GB+ Macs. This team standardizes on **`pants local`** for lighter RAM use on 16 GB machines and simpler IDE setup.

**Do Linux arm64 developers need Docker?**  
If on Graviton or arm64 Linux, use native Pants for iteration; confirm amd64 packages in CI or an amd64 Docker run before release.

**What about CUDA / Neuron on Mac?**  
CPU resolve via `pants local` is the Mac path. CUDA/Neuron builds are done on Linux GPU/Neuron hosts or CI.

---

## Related files

| File | Purpose |
|------|---------|
| `pants.toml` | Pants config, resolves, `local` alias |
| `pants.docker.toml` | Pants settings inside Docker (memory/LMDB) |
| `pants.cpu.toml` | Extra indexes for CPU lockfile generation |
| `BUILD` (root) | `:pants_cpu_linux_environment`, `:local` |
| `.envrc.build` | Docker platform env for builds |
| `3rdParty/requirements-*.txt` | Direct dependencies per resolve |
| `3rdParty/requirements-*.lock` | Locked transitive deps |

---

## Command cheat sheet

```bash
# ── Setup (Mac, once) ──
brew install colima docker
colima start --cpu 4 --memory 8 --vm-type vz --mount-type virtiofs
pants package :pants_cpu_linux_environment

# ── Daily (Mac) ──
pants local test ai::
pants local lint ai::
pants local run ai/sentiment:app@parametrize=cpu -- run_app_parser
pants local package ai/sentiment:app@parametrize=cpu

# ── Daily (Linux x86_64) ──
pants test ai::
pants lint ai::
pants run ai/sentiment:app@parametrize=cpu -- run_app_parser
pants package ai/sentiment:app@parametrize=cpu

# ── Lockfiles ──
pants local generate-lockfile-cpu          # Mac
pants generate-lockfile-cpu                # Linux

# ── Maintenance ──
colima status
docker volume rm pants-cache               # reset Docker Pants cache
pants package :pants_cpu_linux_environment # rebuild dev image
```
