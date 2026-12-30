# Issue #19 - Continuous Integration and Automated SemVer Tagging

**Developer:** Mathieu Antunes-Holué  
**Reviewers:** William and Lucas  
**Branch:** `feature/issue-19-ci-semver`

## 1. Objective

The objective of this feature was to automate code quality checks,
unit testing and semantic versioning for MarketPulse.

Previously, developers had to execute Ruff and Pytest manually
before submitting their changes.

The goal was to introduce GitHub Actions workflows that could
automatically validate contributions and prepare version releases.

This improves code reliability, reproducibility and collaboration.

## 2. Continuous Integration

The CI workflow was implemented in:

`.github/workflows/ci.yml`

It supports three triggering mechanisms:

- Pushes to branches other than `main`.
- Pull requests.
- Calls from another GitHub Actions workflow.

The workflow uses Python 3.12 on a Linux runner.

### 2.1. Code Quality

Two Ruff commands are executed:

```bash
ruff check .
ruff format --check .
```

The first command checks the code for linting issues.

The second verifies that the code follows Ruff's formatting rules.

### 2.2. Unit Testing

After successful linting and formatting checks, the workflow runs:

```bash
pytest -q
```

The `PYTHONPATH` environment variable is set to `src`
so that the application's modules can be imported.

If a previous step fails, the tests are not executed.

This prevents code that fails the quality checks from
successfully completing the CI workflow.

## 3. Semantic Versioning

The versioning script was implemented in:

`scripts/next_version.sh`

MarketPulse uses Semantic Versioning with the format:

`MAJOR.MINOR.PATCH`

The script analyzes Git tags and commit messages to determine
the next version.

The implemented conventions are:

| Commit type | Version increment |
|---|---|
| `feat:` | MINOR |
| `fix:` | PATCH |
| `BREAKING CHANGE:` | MAJOR |
| `feat!:` or `fix!:` | MAJOR |

For example:

- `v1.2.3` + `fix:` produces `v1.2.4`.
- `v1.2.3` + `feat:` produces `v1.3.0`.
- `v1.2.3` + breaking change produces `v2.0.0`.

If no semantic version tag exists, the script proposes:

```text
v0.1.0
```

If no relevant change is detected after the latest tag,
the script returns an empty value, indicating that no
new release is required.

## 4. Automated Release Workflow

The release workflow was implemented in:

`.github/workflows/release.yml`

It is triggered when changes are pushed to `main`.

The release process follows these steps:

1. Trigger the workflow after a push to `main`.
2. Reuse the CI workflow.
3. Wait for successful quality checks and tests.
4. Retrieve the complete Git history.
5. Execute `next_version.sh`.
6. Calculate the next semantic version.
7. Create an annotated Git tag if required.
8. Push the tag to the remote repository.

The workflow uses:

```yaml
permissions:
  contents: write
```

This grants the workflow permission to push version tags.

It also uses:

```yaml
concurrency:
  group: marketpulse-release
  cancel-in-progress: false
```

This prevents multiple release workflows from executing
simultaneously.

## 5. Branch Protection

A branch protection ruleset was planned for `main`.

The recommended configuration includes:

- Requiring pull requests before merging.
- Requiring at least one approval.
- Requiring successful CI checks.
- Preventing force pushes.
- Preventing branch deletion.

The purpose is to ensure that changes are reviewed and
validated before integration into the main branch.

The ruleset should be enabled after the CI workflow has
successfully executed on GitHub.

## 6. Testing and Validation

The versioning script was tested locally using Git Bash.

```bash
bash -n scripts/next_version.sh
```

The syntax check completed without errors.

The script was then executed using:

```bash
bash scripts/next_version.sh
```

The result was:

```text
v0.1.0
```

This validated the initial version calculation when no
semantic version tag was available.

The script was also marked as executable in Git.

```bash
git update-index --chmod=+x scripts/next_version.sh
```

The Git file mode was verified as:

```text
100755
```

Ruff and Pytest checks were also executed locally.

The CI and release workflows require GitHub Actions
execution to confirm their complete behavior.

## 7. Git Workflow

Development was performed on:

`feature/issue-19-ci-semver`

Three files were created:

- `.github/workflows/ci.yml`
- `.github/workflows/release.yml`
- `scripts/next_version.sh`

The implementation was prepared for review by William and Lucas.

## 8. Conclusion

This feature introduces an automated quality control and
versioning system for MarketPulse.

It reduces manual verification work and establishes a
consistent process for testing, reviewing and releasing code.

The implementation also provides a foundation for maintaining
reliable releases as the project evolves.