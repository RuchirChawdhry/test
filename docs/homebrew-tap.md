# Homebrew tap experiment

The Mac distribution equivalent of a Scoop bucket is a **Homebrew tap**.
A public repo conventionally named `RuchirChawdhry/homebrew-tap` will
eventually host `Formula/markbox.rb`. The source app may live in a completely
separate repository.

## Build / install lab

`.github/workflows/release-macos.yml` runs on GitHub's ARM64 macOS 15 runner.
On PRs or manual triggers it:

1. Builds a real standalone Apple Silicon `markbox` using PyInstaller.
2. Creates `markbox-macos-arm64.tar.gz` and `Formula/markbox.rb`. The
   formula's SHA-256 is calculated from the actual release archive.
3. Creates a separate temporary Git repository to serve as a tap remote.
4. Serves the release archive from a local HTTP server.
5. Runs real Homebrew `brew tap`, `brew install`, and `brew test`.
6. Commits an updated formula for a simulated `0.1.1` version, syncs
   the tap, runs `brew upgrade`, then uninstalls the application.

The second version reuses the same compiled executable to exercise
the update protocol, not binary differences. No public tap or release is
created during PR and manual tests.

## Tagged releases

A `v<version>` tag at a commit on main triggers the same verified
build, then attaches the archive and formula to a GitHub Release.
It does **not** automatically push to a separate public tap.
That integration requires a public `homebrew-tap` repository and an
appropriate cross-repository credential.

Because `/test` is private, the normal formula URL pointing at
`github.com/RuchirChawdhry/test/releases/download/...` will not be
accessible to unauthenticated Homebrew users. Use a future public
application or asset-hosting repository for public installation.

The proposed future command (not currently available):

```bash
brew install RuchirChawdhry/tap/markbox
```

This experiment intentionally targets **Apple Silicon** first. Intel
macOS and Homebrew on Linux require separate executable builds and
platform-specific URLs. In a future cross-platform formula, use
`on_macos`, `on_arm` and `on_intel` blocks as appropriate.

Formula metadata uses `license :cannot_represent` because the
Markbox project has not declared a license. Replace it with an actual
SPDX identifier once a license is chosen.

References:
- https://docs.brew.sh/How-to-Create-and-Maintain-a-Tap
- https://docs.brew.sh/Formula-Cookbook
- https://docs.github.com/en/actions/reference/runners/github-hosted-runners
