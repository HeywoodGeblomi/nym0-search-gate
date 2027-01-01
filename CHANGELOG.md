# Changelog

## v0.1.0

- Nym-0 Search Gate v1.6 frozen package under `v1_6/`, with earlier versions kept under `history/`.
- Root `SHA256SUMS` covers `v1_6/PREREG.md`, `v1_6/verify_package.sh` and `v1_6/RESULTS.md`.
- Workflow `.github/workflows/verify-package.yml` (job "verify package") checks the root `SHA256SUMS` and the matching frozen entries. Actions are pinned to full commit SHAs and the workflow uses `permissions: contents: read`.
- The frozen `v1_6/SHA256SUMS` is unchanged. Files it lists that are not in git are documented in `EXCLUDED.md`.
