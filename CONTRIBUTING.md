# Contributing to Synthetix

Synthetix is a small open-source frontend testing and review workbench. Reports and focused contributions that make the existing workflow more reliable are welcome. You do not need an AI account or provider credentials.

## Run the project

Use [the Windows Python 3.12 setup](README.md#local-setup). From a clean working tree, install the pinned dependencies and Playwright Chromium, then run:

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Test the actual entry point you changed. For the workbench, start Streamlit, try the affected action and inspect the saved browser report; for browser code, include a regression test with the expected observable behavior. Use the [counter walkthrough](DEMO.md) as a small starting example.

## Report a reproducible issue

Check [existing issues](https://github.com/Praharsh1409/synthetix/issues) first. For a new [issue](https://github.com/Praharsh1409/synthetix/issues/new), copy only the details that are relevant:

```text
Title:
Synthetix revision or release:
OS and version:
Python / browser version (if applicable):
Workflow: local / hosted / terminal fixture
Steps to reproduce:
1.
2.
3.
Expected result:
Actual result:
Relevant sanitized console or browser-report excerpt:
Reproduction with the public counter example, if applicable:
```

For setup failures, include the failing command and its sanitized output. An execution failure (browser unavailable, timeout, etc.) is different from a completed assertion that failed. Report which one occurred.

Never attach API keys, .env files, private application source, account data, an entire user directory or sensitive screenshots. Use a tiny self-contained public example when possible. Avoid posting operational security details or exploits publicly; use GitHub's private vulnerability reporting mechanism if available, or ask the maintainer for a private channel without publishing exploit details.

## Make a focused change

- Work from the current public branch in a separate checkout or topic branch.
- Keep changes small; explain the motivation and include reproducible before/after behavior.
- Run the regression suite and relevant local smoke checks. State the exact command, environment and results, including failures or skipped checks.
- Keep the no-provider contract truthful: AI-dependent actions must remain unavailable unless a backend is explicitly developed, integrated and verified. Do not label seeded fixtures or mocked tests as live AI results.
- Preserve source until a user explicitly edits it, retain approval boundaries for browser checks, and preserve offline/sandbox behavior. Do not disable sandbox protections to work around a failed test.
- Do not commit generated artifacts, credentials or unrelated local changes. The repository is licensed under the [MIT License](LICENSE); any third-party materials must retain their applicable licenses.

Open a pull request against the public repository and include its scope, test results and limitations. Do not claim that a test passed if it did not run. No response time or feature acceptance is promised.

## Near-term priorities

1. Make clean installation and the manual browser-check workflow reproducible.
2. Improve diagnostics, error messages, report clarity and small regression fixtures.
3. Gather genuine feedback from people completing the workflow, then address reproducible problems.
4. Consider additional capabilities only after their safety and reliability are demonstrated.

These are priorities, not promises about delivery dates or future AI availability.
