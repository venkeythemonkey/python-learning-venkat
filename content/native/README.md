# Python Learning terminal lab

Work through these four small investigations in your own copy of this folder. They use only CPython 3.11 or later, the standard library and fictional records. Use a normal terminal for the debugger and process pool. No external services or package installs are needed.

Unzip the download. Open a terminal in the folder containing this file and run the baseline suite.

```sh
python -m unittest -v
```

On Windows you can replace `python` with `py -3`. On Linux or WSL use `python3` if needed. The eleven checks include a child process and two worker processes. Keep the original ZIP as a clean reference, then experiment with the extracted files. The tests use temporary directories and the CSV samples are read-only inputs to the programs.

## 1. Watch the first reject

Review lessons l0705 and l0706. Allow about 15 minutes.

Run both commands, then separate the JSON report from the status messages in your head.

```sh
python batch.py --debug
python -m pdb batch.py
```

At the debugger prompt enter one command at a time.

```
break parse_units
c
p field
n
p value
c
p field
c
p field
n
n
where
q
```

`break` pauses at the function entry. `c` continues to the next stop. `p` evaluates an expression. `n` steps over the current line. `where` shows who called the function. The first three input fields are '12', '0' and '-9'. A zero contributes an accepted row, even though the total stays unchanged. The first reject comes from record four including the header. It is an integer outside the allowed range. The last row later fails conversion.

**Exercise.** Change the comparison in `parse_units` from `<` to `<=`. Predict the accepted count, units and warnings. Run `python -m unittest -v test_lab.TerminalLab.test_audit_and_logs`. Read the failing assertion and correct the change. The original contract requires three accepted records, two rejects and 16 units. Why was checking the units alone insufficient?

## 2. Supervise a file delivery

Review l1004 and l1008. Allow about 20 minutes.

```sh
python batch.py --help
python batch.py data/january.csv --strict
python batch.py data/february.csv
python batch.py data/invalid.csv
python supervise.py
```

After each batch command use `echo $?` in Bash, `$LASTEXITCODE` in PowerShell or `echo %ERRORLEVEL%` in Command Prompt. January returns 2 in strict mode, February returns 0 and the invalid header returns 1. The validly parsed reports go to stdout and diagnostic logs go to stderr. A command line syntax error may also use exit code 2, so the supervisor validates the JSON report as well.

Inspect `supervise.launch`. It selects the current interpreter, passes arguments individually, waits at most ten seconds and checks the response before accepting a delivery. The supervisor's three lines should begin with `january.csv HOLD 16`, `february.csv READY 20` and `invalid.csv FAIL`.

**Exercise.** In a new test, use `tempfile.TemporaryDirectory` to create a file named `late delivery.csv` with a valid header and no details. Use `launch(path, strict=True)`. Expect READY and four zero counts. Add one blank account with quantity 8 and expect HOLD, one reject and zero units. Adapt `test_bad_record_width` to check both cases. Use the file path as one argument, even though it contains a space.

## 3. Compare peak memory and runtime

Review l1104 and l0910. Allow about 15 minutes.

```sh
python measure.py --rows 1003
python measure.py --rows 100000
python measure.py --rows 1000000
```

Both implementations generate the same repeated sequence of strings from 0 through 99. One materialises all converted integers. The other feeds values directly into sum. Each validates against an independent arithmetic formula. The control totals are 49,503, 4,950,000 and 49,500,000.

Record the row count, implementation, minimum seconds over three timeit runs and peak traced bytes for each command. Compare how the peak changes when rows increase tenfold. tracemalloc sees allocations tracked by Python. Operating system process memory includes other allocations too. A smaller peak can coexist with a longer runtime.

cProfile runs the streaming version once. In the printed table, `ncalls` counts calls, `tottime` excludes callees and `cumtime` includes callees. Generator calls include resuming the generator. Avoid adding overlapping cumulative values together.

**Exercise.** Profile `retained` in a second run. Identify the code responsible for conversion and compare the number of calls to `generated`. Replace `streaming` with `sum(map(int, generated(n)))` and rerun the checks before comparing timings. Keep the arithmetic control independent of both implementations.

## 4. Schedule three kinds of work

Review l1106 and l1107. Allow about 25 minutes.

```sh
python concurrent_jobs.py
python -m unittest -v
```

The thread pool reads two independent local files. The CPU exercise sends ranges to a process pool. The async exercise uses short sleeps to simulate waiting for pages while a semaphore limits active calls to two. The three expected stdout lines are below. The two January warning records can appear on stderr as well.

```
threaded units [16, 20]
process total 328350005
async ids [0, 1, 2, 3, 4, 5]
```

**Exercises**

1. Reverse the file list in `main`. The returned totals should be [20, 16] because map preserves input order. Add invalid.csv and observe how a worker exception reaches the caller. Restore the valid list.
2. Use a partition width of 9 and 17 records. Write the half-open bounds on paper. Verify the final partial range ends at 17. Compare the parallel sum with `compute_partition((0, 17))`. Leave the main guard intact because spawn workers import this module.
3. Make page 0 sleep 0.03 seconds and later pages sleep 0.001 seconds. Log the page number just before returning each page. Observe completion order, then confirm `asyncio.gather` still returns the pages in input order. The semaphore bounds simultaneous waits. It does not bound the total number of scheduled tasks. For millions of pages use a bounded queue and a fixed set of workers.

## Finish

Restore intentional breakages and run all eleven checks again. In the Academy notes record the first rejection reason, the event that caused a HOLD, your observed peak memory ratio and why ordered output differs from completion order. Terminal activity stays local and is not added automatically to the browser's learning history.
