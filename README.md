# Automated Test Runner

[![Tests](https://github.com/Ykpern/test-runner/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/test-runner/actions/workflows/tests.yml)

A test harness should reveal the difference between an assertion failure and a test that never terminates. This repository makes those outcomes explicit and illustrates how suites can be scheduled.

## How it works

The isolated runner starts test scripts in subprocesses with a per-test timeout and captures outcome data. Its scenario creates controlled passing, failing and slow cases. The sharding module assigns synthetic duration estimates to the least-loaded worker using a heap; estimates are not measured benchmark timings.

### Test execution and shard planning

The actual runner distinguishes pass, failure and timeout. The separate sharding experiment assigns cases using duration estimates rather than measured runtimes.

```mermaid
flowchart TD
    A["Demo test cases and timeout"] --> B["Launch each test subprocess"]
    B --> C{"Process exceeded timeout?"}
    C -->|Yes| D["Record timeout"]
    C -->|No| E{"Exit code is zero?"}
    E -->|Yes| F["Record pass"]
    E -->|No| G["Record failure"]
    D --> H["Execution results"]
    F --> H
    G --> H
    A --> I["Sort cases by estimated duration"]
    I --> J["Pick least-loaded worker from heap"]
    J --> K["Assign next case and update worker load"]
    K --> L{"Cases remain?"}
    L -->|Yes| J
    L -->|No| M["Estimated shard makespan"]
    H --> N["Combined test report"]
    M --> N
```

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/test-runner.git
cd test-runner
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`cases` selects the supplied demonstration case labels, while `timeout` specifies the subprocess execution limit in seconds.

| Field | Shape in the fixture |
| --- | --- |
| `cases` | array (3 items; string) |
| `timeout` | number |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "cases": [
    "pass",
    "fail",
    "slow"
  ],
  "timeout": 0.6
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `passed` | Successful core cases | `1` |
| `timeouts` | Cases that exceeded the limit | `1` |
| `engineering_analysis.estimated_makespan` | Estimated duration of the longest shard | `1.2` |

The `engineering_analysis` section comes from `test_sharding.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Change the timeout with the same case set and inspect how actual subprocess outcomes and the separate planning estimates differ.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`isolated_runner.py`](isolated_runner.py) | Execute isolated test scripts. |
| [`test_suite_report.py`](test_suite_report.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`test_sharding.py`](test_sharding.py) | Plan duration-aware shards. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

The scenario and `test_sharding.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_test_sharding.py`](test_test_sharding.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['over_timeout'], ['slow'])
self.assertEqual(sum((len(x['cases']) for x in report['shards'])), 3)
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_isolated_runner.py
python test_test_suite_report.py
python test_server.py
python test_test_sharding.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

The harness is a teaching tool, not a replacement for pytest or a sandbox for untrusted code; only execute test scripts you trust.
