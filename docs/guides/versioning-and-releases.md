# Versioning and releases

New development uses calendar versions in the form `YYYY.MM.DD`. A second
revision on the same day adds a numeric suffix such as `.1`. The current
development version is `2026.12.29`.

Keep the package, project manifest, lockfile, citation, CodeMeta, Zenodo
metadata and manuscript configuration in sync with the planned changelog
entry. The development date records a source revision. Add publication dates
only when releasing.

Before release, regenerate derived documentation, run the project checks and
add release notes under `docs/releases/`. Tags require maintainer authorization.
Preserve existing release names, dates, tags and DOIs.
