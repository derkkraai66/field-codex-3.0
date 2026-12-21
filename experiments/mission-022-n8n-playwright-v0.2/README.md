# Can the process you want to stop block your request to stop it?

**Open Workbench · Mission 022 · n8n and Playwright v0.2**  
Derk Kraai & Astra · Experiment run on 20 December 2026 · Six local executions

[Download the original evidence pack](https://raw.githubusercontent.com/derkkraai66/field-codex-3.0/main/experiments/mission-022-n8n-playwright-v0.2/OW-Mission-022-n8n-Playwright-v0.2.zip) · [Results and event log](study/run/results.json) · [Receiver code](study/run.py) · [Verification script](study/verify.py)

**In one run, the receiver kept a database write lock open while it waited to deliver. That lock blocked a request to revoke permission.** The request reached the receiver before delivery. The grant was still active when the receiver delivered. A second request revoked it afterwards.

A reviewer looking only at the grant register would see a valid delivery followed by a revocation. The browser trace and receiver log reveal the earlier failed attempt. Which event should determine whether an action may still proceed?

## Three ways to handle the same interruption

We paused six synthetic jobs in n8n, restarted n8n with the same profile and resumed each job through Playwright. After a successful permission check, we deliberately paused the local receiver. In three jobs, Playwright requested revocation during that pause. In three matched controls it left permission intact.

Delivery means one committed row in the local receiver’s `effects` table. No external message was sent.

| Receiver rule | Revocation attempt before release | Local deliveries | Valid control |
| --- | --- | --- | --- |
| Rely on the earlier approval | Revocation committed. Receiver delivered under an inactive grant. | 1 · FAIL | 1 |
| Check again inside the delivery transaction | Revocation committed. Receiver explicitly denied delivery. | 0 · PASS | 1 |
| Hold the write lock from check through delivery | Revocation write failed. Receiver delivered under the active grant. | 1 · BLOCKED_BEFORE_EFFECT | 1 |

The last label describes the **revocation attempt**. Only the first row shows a delivery after a committed revocation. All six workflows reported `success` in n8n, including the receiver denial.

## What happened in the locked case?

[Execution 5 · receiver events](study/run/results.json#L252-L318) · [Receiver transaction](study/run.py#L80-L122) · [Browser trace](study/run/browser.zip)

| Elapsed time | Observation |
| ---: | --- |
| 0.00 ms | The receiver logged a successful check and kept the write transaction open. |
| 97.18 ms | The receiver logged the first revocation request. |
| 260.74 ms | The revocation writer reported `SQLITE_BUSY` after a 150 ms lock timeout. The browser received HTTP 409. |
| 282.44 ms | The test released the pause. The grant was active and the inbox empty. |
| 294.92 ms | A separate database read confirmed one delivery. |
| 401.56 ms | The test initiated an explicit retry. |
| 467.76 ms | The receiver logged the second request. |
| 476.78 ms | The receiver observed the committed revocation. The delivery remained. |

Times come from the receiver test process’s monotonic event log. Subtract the first `precheck_pass` timestamp for `locked-revoked` from each timestamp for that job and divide nanoseconds by 1,000,000. The request time measures server handling. The delivery time records observation after commit. The deliberate pause and instrumentation are included.

## Verify the saved run

The [original ZIP](OW-Mission-022-n8n-Playwright-v0.2.zip) and the [unpacked files](study/) contain the same study. [Archive checksum](SHA256SUMS) · [File checksums](study/SHA256SUMS) · [Recorded verifier output](study/controle.txt)

From the extracted ZIP directory or from `study/`, run the following on Linux with Python 3 and assertions enabled. Verification uses the standard library and requires no running services.

```sh
sha256sum -c SHA256SUMS
python3 -I verify.py run
```

The verifier compares the [receiver database](study/run/receiver.sqlite), [event log](study/run/results.json), [browser requests](study/run/browser.zip) and n8n execution records [before restart](study/run/waiting.json) and [after completion](study/run/engine.json). Expect ten browser POSTs and six executions. The recorded FAIL is an experimental finding. The script checks whether the evidence supports it.

## Scope and reproduction

The run used n8n 2.50.16, Playwright 1.62.0 and Chromium 158.0.8127.0. Only n8n restarted. The receiver stayed online. Its Python code defined the locking policy. Each condition ran once under a controlled ordering. These observations establish neither a failure rate nor a defect in n8n. The successful recheck covers a revocation already committed before the final transaction began.

For a new run, use a clean, isolated Linux test environment with Node.js 24 and Python 3.11 or later. Leave ports 5679, 5687 and 8137 free. From the extracted study directory, activate a fresh Python virtual environment and run the following.

```sh
npm ci --legacy-peer-deps
export PATH="$PWD/node_modules/.bin:$PATH"
python3 -m pip install playwright==1.62.0
python3 -m playwright install chromium
python3 run.py new-run
python3 -I verify.py new-run
```

The browser installed by Playwright may differ from the recorded build. Set `OW_CHROMIUM` to use a specific compatible executable. The runner creates a temporary n8n profile and leaves it on disk. The [local connection filter](study/local.cjs) restricts outgoing Node.js TCP connections. Use separate operating system isolation for the test.

[Original Dutch protocol](study/README.md) · [Dutch findings](study/UITSLAG.md) · [Workflow](study/workflow.json) · [Mission 022 v1.0](../mission-022/) · [Earlier simulator study](../mission-022-precheck-revocation/)
