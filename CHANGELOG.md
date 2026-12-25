# Changelog

Meaningful user-facing changes are recorded here. Version labels will correspond to published GitHub tags/releases after maintainer review; this document is not a release or deployment.

## Unreleased — proposed v0.1.0 development preview

**Release theme:** A provider-free browser-testing and review workbench with a reproducible manual correction example.

### Added
- Reproducible counter exercise: intentionally fail an approved Chromium assertion, manually correct the source, rerun the same assertions, and export verified HTML.
- Contributor setup, issue-reporting guidance, and a feedback prompt for real workflow testers.
- Regression coverage for the counter exercise, explicit approval, preserved evidence, changed-input protection and export conditions, including a real offline browser walkthrough.
- A versioned changelog to support future maintenance and release reviews.

### Fixed
- Test approval descriptions always show the actual action, locator and expected text/value. An optional user note is displayed separately rather than replacing these details. Added regression coverage for misleading annotations and supported locators.

### Changed
- Windows regression workflow updated to newer GitHub action versions; checkout does not retain credentials for subsequent steps.
- Local installation instructions include an alternate Python 3.12 interpreter invocation when the Windows launcher cannot locate it.

### Included from the existing workbench
- Import, preview, and inspect self-contained HTML/CSS/JavaScript without automatically changing the submitted source.
- Author and explicitly approve declarative browser checks, then inspect their evidence and selected-check verdict.
- Inspect saved run versions, snapshots, report data and differences; restore drafts and export a selected HTML version.
- Local Streamlit setup and a temporary hosted workspace, without AI credentials.

### Limitations
- AI generation, AI conversations, design refinement and automatic repair remain unavailable.
- Only the selected behavior and runtime checks are evaluated; a passing result is not a comprehensive quality, accessibility or compatibility certification.
- Browser sandbox failures are execution failures. The hosted environment is temporary and not a full isolated execution container; avoid confidential uploads.
- Publication is pending maintainer review and clean verification. Do not use the proposed version label to imply that a GitHub release, deployment, external adoption or third-party validation already exists.
