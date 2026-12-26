# Automated Test Runner

A test harness should reveal the difference between an assertion failure and a test that never terminates. This repository makes those outcomes explicit and illustrates how suites can be scheduled.

[![Tests](https://github.com/Ykpern/test-runner/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/test-runner/actions/workflows/tests.yml)

## Quick start

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/test-runner.git
cd test-runner
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Three different subprocess outcomes

The demonstration contains a passing, failing and slow case under a 0.6-second timeout. One passes and one times out. The estimated longest scheduling shard is 1.2 seconds, a planning value rather than observed runtime.

`cases` selects the supplied demonstration case labels, while `timeout` specifies the subprocess execution limit in seconds.

Input from [`examples/scenario.json`](examples/scenario.json):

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

- Successful core cases: `1` (`passed`)
- Cases that exceeded the limit: `1` (`timeouts`)
- Estimated duration of the longest shard: `1.2` (`engineering_analysis.estimated_makespan`)

## Test execution versus scheduling

The isolated runner starts test scripts in subprocesses with a per-test timeout and captures outcome data. Its scenario creates controlled passing, failing and slow cases. The sharding module assigns synthetic duration estimates to the least-loaded worker using a heap; estimates are not measured benchmark timings.

A subprocess timeout is an execution outcome, not a failed assertion. The independent duration-aware sharder uses synthetic estimates, so decreasing timeout does not turn those estimates into benchmarks.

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

### Source paths

- [`isolated_runner.py`](isolated_runner.py) — Execute isolated test scripts. Code: `run_tests`.
- [`test_suite_report.py`](test_suite_report.py) — Pass fail timeout and shard report (scenario orchestration). Code: `base_run`, `run`.
- [`test_sharding.py`](test_sharding.py) — Plan duration-aware shards. Code: `make_shards`, `analyze`.

## Try another case

Change the timeout with the same case set and inspect how actual subprocess outcomes and the separate planning estimates differ.

## Check the implementation

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_isolated_runner.py
python test_test_suite_report.py
python test_server.py
python test_test_sharding.py
python test_client.py
python test_batch_runner.py
```

[`test_test_sharding.py`](test_test_sharding.py) checks the sample invariants, including:

```python
self.assertEqual(report['over_timeout'], ['slow'])
self.assertEqual(sum((len(x['cases']) for x in report['shards'])), 3)
```

## Known limitations

The harness is a teaching tool, not a replacement for pytest or a sandbox for untrusted code; only execute test scripts you trust.

<details>
<summary>HTTP and batch tools — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>
