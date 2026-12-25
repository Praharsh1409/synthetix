# Try a counter: fail, edit, pass, export

This exercise has a deliberate logic bug, not a random fault or a generated result. It uses the provider-free browser-check workflow. No API key, model request or automatic repair is involved.

## Option A: in the workbench

Start Synthetix using the [local setup](README.md#local-setup), or open the [hosted workspace](https://praharsh1409.github.io/synthetix/app.html) if it is available. The hosted workspace is temporary; download your work before leaving.

### 1. Import the broken counter

Choose **Test and repair**. Paste this complete, self-contained HTML into the **HTML** field. The Increase handler deliberately adds two rather than one.

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Intentional counter bug</title>
</head>
<body>
  <h1>Counter</h1>
  <output id="value" aria-live="polite">0</output>
  <button id="increase">Increase</button>
  <button id="decrease">Decrease</button>
  <button id="reset">Reset</button>
  <script>
    let count = 0;
    const display = document.getElementById('value');
    function render() { display.textContent = String(count); }
    document.getElementById('increase').onclick = () => {
      count += 2;
      render();
    };
    document.getElementById('decrease').onclick = () => {
      count -= 1;
      render();
    };
    document.getElementById('reset').onclick = () => {
      count = 0;
      render();
    };
  </script>
</body>
</html>
```

### 2. Reproduce the failure

Choose **Find errors** to inspect the submitted code. A runtime-only inspection may find no JavaScript or console error; that does not establish correct behavior.

Open **Write and approve your own browser checks** and replace the `Browser checks (JSON)` text with these steps:

```json
[
  {"action":"expect_text","by":"css","selector":"#value","text":"0"},
  {"action":"click","by":"role","role":"button","name":"Increase"},
  {"action":"expect_text","by":"css","selector":"#value","text":"1"},
  {"action":"click","by":"role","role":"button","name":"Increase"},
  {"action":"expect_text","by":"css","selector":"#value","text":"2"},
  {"action":"click","by":"role","role":"button","name":"Decrease"},
  {"action":"expect_text","by":"css","selector":"#value","text":"1"},
  {"action":"click","by":"role","role":"button","name":"Reset"},
  {"action":"expect_text","by":"css","selector":"#value","text":"0"}
]
```

Review the steps, select **I approve these browser checks**, then **Run approved checks**. The first increase assertion should fail because the observed value is 2, not 1. Subsequent steps may be marked not run. Open **Workspace** to inspect the failed run and browser evidence. A browser that cannot launch is an execution failure, not the intended behavioral failure.

### 3. Correct the source yourself

Return to **Test and repair**. In the original HTML field, change only `count += 2;` to `count += 1;`.

Choose **Find errors** again: the earlier evidence refers to the earlier source. Keep the exact same nine JSON steps, review them again, select **I approve these browser checks**, and choose **Run approved checks**. The expected outcome is all nine steps passing, with no execution, JavaScript or console errors. Do not replace or loosen the assertions just to obtain a successful result.

### 4. Review and export

Open the latest checked run in **Workspace**; verify its status and browser report. The earlier failed run and its source remain separate. Select **Download HTML** while the passing, saved version is selected. Open that downloaded file locally and try Increase, Decrease and Reset.

Passing the chosen checks establishes the behavior tested in this run only. It does not establish all possible functionality, accessibility or device compatibility.

## Option B: terminal reference fixture

The local command-line fixture follows the same fail-edit-pass flow using Chromium and a fixed declarative plan. Read the plan before explicitly approving a check. After the [local setup](README.md#local-setup) dependencies and Chromium have been installed, run from the repository root:

```powershell
.\.venv\Scripts\python.exe demo_counter.py prepare --directory artifacts/counter-demo
```

Read the fixed plan before consenting:

```powershell
Get-Content artifacts/counter-demo/checks.json
```

Once you have reviewed the plan, run:

```powershell
.\.venv\Scripts\python.exe demo_counter.py check --directory artifacts/counter-demo --approve
```

The prepare command creates `counter-draft.html` and `checks.json` in a new directory. Choose an unused directory such as `artifacts/counter-demo-2` for a repeat experiment; existing work is never overwritten. Read `checks.json` before running the check command with `--approve`. The initial check should exit with status 1 and record the deliberate assertion failure in a uniquely named report. Exit status 2 means the command could not complete or the result was incomplete, not successful reproduction.

Review the draft in a text editor and change `count += 2;` to `count += 1;`. Leave the fixed checks unchanged. Then explicitly approve the same plan again:

```powershell
.\.venv\Scripts\python.exe demo_counter.py check --directory artifacts/counter-demo --approve
.\.venv\Scripts\python.exe demo_counter.py export --directory artifacts/counter-demo --approve
```

The corrected check should pass (exit status 0); the export command independently reruns the same approved checks and writes `counter-verified.html` only for the passing one-line correction. It will not overwrite an earlier export. Reports record the tested source and plan fingerprints; the failed report is preserved. The directory is ignored by Git. Review the reports alongside the resulting HTML; do not publish a report that exposes private code or paths.

## Help improve the next release

If you actually try either workflow, tell us:

> Could you complete the fail → edit → pass → export loop without help? Where did you get stuck?

Open a [GitHub issue](https://github.com/Praharsh1409/synthetix/issues/new) for reproducible friction. Include the workflow used, source revision, OS/browser/runtime, the first step that failed, and the expected versus observed result. See [contribution guidance](CONTRIBUTING.md) for a copyable issue template. Do not share secrets, sensitive code or personal data.

Positive and negative feedback are both welcome. Trying the example is voluntary; there is no request for stars, endorsements or usage claims.
