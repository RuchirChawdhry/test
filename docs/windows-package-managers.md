# Scoop and WinGet distribution experiment

**Status:** This is a manifest-and-binary pipeline experiment. No public
package-manager listing is created just by merging this workflow.

## What runs

- Every PR: build `markbox.exe` on a Windows runner, smoke-test it,
  generate Scoop JSON and a **three-file** WinGet manifest set, then
  upload the results as a GitHub Actions artifact.
- `workflow_dispatch`: the same **build-only** rehearsal.
- A validated `v<version>` tag already on `main`: build and attach the
  executable and manifests as **GitHub Release assets**.
  Tagged releases also trigger the existing independent PyPI workflow.

The code is a Python app; `PyInstaller` packages it into a Windows x64
portable executable without requiring the end user to install Python.
The `markbox.exe --help` smoke test runs on Windows itself.

## Scoop distribution

The generator outputs `dist/manifests/scoop/markbox.json` containing
version, HTTPS GitHub Release download URL, SHA-256, a `markbox.exe`
command shim, and Scoop's `checkver` / `autoupdate` configuration.

For `scoop install markbox` to work, publish this manifest in a Scoop
bucket, such as a future public `RuchirChawdhry/scoop-bucket`
repository. Users would do:

```powershell
scoop bucket add ruchir https://github.com/RuchirChawdhry/scoop-bucket
scoop install ruchir/markbox
```

That bucket and those package links do **not** exist yet; these commands
describe the future configuration, not a currently available install.

## WinGet distribution

The generator outputs the community-required three-file manifest set under
`dist/manifests/winget/manifests/r/RuchirChawdhry/Markbox/<version>/`:

- `RuchirChawdhry.Markbox.yaml`: version manifest
- `RuchirChawdhry.Markbox.installer.yaml`: portable x64 executable,
  release URL and SHA-256 checksum
- `RuchirChawdhry.Markbox.locale.en-US.yaml`: publisher, description
  and license metadata

First submit the manifest set to `microsoft/winget-pkgs` through a PR,
typically using Microsoft's `wingetcreate new` or `wingetcreate submit`
after validating the YAML with `winget validate --manifest <directory>`.
The community repository reviews submissions. For subsequent versions,
`wingetcreate update RuchirChawdhry.Markbox -u <public-release-url>
-v <version> --submit --token <PAT>` can submit version updates through
CI, using an appropriately scoped GitHub secret. Do not hardcode tokens.
No external PRs or WinGet catalog submissions are made here.

## Important public-distribution prerequisites

1. **The test repository is currently private.** PyPI packages can be
   public independently, but GitHub Release assets from this repo are
   not publicly downloadable without authentication. Scoop and the
   public WinGet community repository need openly accessible,
   durable HTTPS release assets. A public product repository or public
   asset-hosting repository is required for real distribution. The
   generated URLs use the current test repo for preview purposes.
2. **License:** Markbox has no declared license in this experiment.
   Manifests therefore use `Proprietary`; set an actual intended
   project license before public submission.
3. **WinGet acceptance:** A generated manifest does not make
   `winget install RuchirChawdhry.Markbox` available until its
   contribution is reviewed and merged by Microsoft.
4. **Scoop bucket:** This experiment generates valid candidate
   manifests, but does not automatically update a different bucket
   repository. Cross-repo automation can be added after the
   bucket exists, using a dedicated GitHub App or scoped token.
5. **Unsigned binaries:** PyInstaller produces an unsigned executable.
   Signing and Windows SmartScreen reputation are a separate
   distribution consideration; WinGet's portable installer type
   does not itself provide a signature.

## References

- https://github.com/ScoopInstaller/Scoop/wiki/App-Manifests
- https://github.com/ScoopInstaller/Scoop/wiki/App-Manifest-Autoupdate
- https://github.com/microsoft/winget-pkgs/blob/master/doc/Authoring.md
- https://github.com/microsoft/winget-pkgs/blob/master/.github/instructions/manifests.instructions.md
- https://github.com/microsoft/winget-create/blob/main/doc/update.md
