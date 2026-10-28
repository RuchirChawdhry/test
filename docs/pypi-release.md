# Tagged PyPI releases (experiment 04)

The workflow in `.github/workflows/release.yml` builds a source distribution and
wheel on `ubuntu-slim`, smoke-tests the wheel, uploads a GitHub artifact, and
publishes to PyPI with **Trusted Publishing** (OIDC, no stored API token).

## Safety gates

- Manual `workflow_dispatch` executes **build only**. It never publishes.
- Pushing `v<version>` triggers publishing **only** if the exact tag matches
  `pyproject.toml` and the tagged commit is already on `main`.
- Build has read-only repository permissions. Only the separate publication job
  requests `id-token: write`.
- The publish job downloads the built artifact rather than rebuilding it.
- Nothing uploads to PyPI until a matching Trusted Publisher is configured on PyPI
  and a new version tag is pushed. Do not create that tag just to test the workflow.

## PyPI Trusted Publisher setup (private GitHub Free repository)

GitHub Free does **not** support GitHub Environments for private repositories.
Fortunately PyPI's Trusted Publisher **environment field is optional**.

1. Choose a unique distribution name and set the matching value in
   `pyproject.toml`. Our sample uses `markbox-cli`; verify availability before
   any real release.
2. Create a PyPI account, then visit
   https://pypi.org/manage/account/publishing/ and register a pending publisher
   (or add one to an existing PyPI project).
3. Use these exact identity settings:
   - **PyPI project name:** the package's `[project].name`
   - **GitHub owner:** `RuchirChawdhry`
   - **GitHub repository:** `test`
   - **Workflow filename:** `release.yml`
   - **GitHub environment:** leave empty
4. Merge the release workflow and its build dependencies to `main`.
5. Run the workflow manually from GitHub Actions to validate packaging with **no
   public upload**.
6. When ready for an actual public release, update the project version, commit
   on `main`, and push an annotated tag with exactly the same version.

```bash
uv version 0.1.1  # example only; ensure this exact version is intended
git add pyproject.toml uv.lock
git commit -m "release: 0.1.1"
git tag -a v0.1.1 -m "Release 0.1.1"
git push origin main v0.1.1
```

Do not try `v0.1.0` if you have already uploaded 0.1.0: PyPI does not permit
replacing previously published distributions with a different artifact.

**Important:** A GitHub Free private repository cannot use environment-based
approvals or environment secrets. Protect tag-creation permissions where
available, and review release changes carefully before pushing a tag.

## Future central CI repository

PyPI currently cannot directly trust a GitHub reusable workflow as the
publisher identity. Keep this small release workflow in each publishing
repository; shared CI and package-building logic can still be reusable.

References:
- https://docs.astral.sh/uv/guides/integration/github/#publishing-to-pypi
- https://docs.pypi.org/trusted-publishers/
- https://docs.pypi.org/trusted-publishers/troubleshooting/
