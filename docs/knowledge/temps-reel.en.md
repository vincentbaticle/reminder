# Embedded and real-time systems

!!! warning "Disclaimer"
    These notes are personal cheat sheets, not a source of truth. They reflect my own understanding and choices: their content remains subjective, despite the quotes and references it contains. It may be incomplete, simplified, inaccurate or outdated. Always check the official documentation before applying it. This content is provided as is, without any warranty: you use it at your own risk.

!!! audience "Who and what for"
    - **Roles**: embedded developer, critical systems developer (automotive, aerospace, medical, industrial), embedded QA or validation engineer, system architect, low-level Linux developer
    - **Uses**: I must guarantee that the braking computation finishes in under 10 ms on every cycle; I look for why a high-priority task misses its deadline once a day; I check that a set of tasks fits on a processor before adding one; I measure the latency of a real-time Linux; I prepare an interview for an embedded role

!!! abstract "Scales"
    The colored badges under the headings say at which scale a notion applies:

    - <span class="pill pill-scope pill-scope-code">Code</span> the classes, functions and modules of one program;
    - <span class="pill pill-scope pill-scope-app">Application</span> one service or application and its internal split;
    - <span class="pill pill-scope pill-scope-system">System</span> several services talking to each other over the network;
    - <span class="pill pill-scope pill-scope-infra">Infrastructure</span> servers, network, zones and clusters, physical or virtual;
    - <span class="pill pill-scope pill-scope-enterprise">Enterprise</span> the whole information system and its organization.

    Details and ambiguous words: [map of scales](architecture.md#map-of-scales).

In most software, determinism is about the **result**: the same inputs give the same output (see [Determinism](determinisme.md)). In a real-time system, it is also about **time**: the right answer must arrive before a deadline, every time, including in the worst case. An airbag that fires correctly but 40 ms too late has failed. This page explains how that delay is guaranteed: knowing the worst-case execution time, scheduling tasks to meet deadlines, avoiding traps such as priority inversion, then measuring and testing.

In the examples, the tasks, durations and processors are fictitious, and the numbers are examples.

:material-swap-horizontal: The tools mentioned on this page: which ones replace each other, which ones combine? See [Complementary or competing](outils.md#complementary-or-competing).
{ .doc-ref }

## Terminology

### Real time, deadline, worst case

- **<span class="term" data-term="hard-real-time">Hard real time</span>**: missing a deadline is a system failure, like an ABS brake that recomputes the pressure too late. **Soft real time**: a delay degrades quality without being a failure, like a video frame shown late. In between, **firm**: a late result is useless, but a rare delay is tolerated.
- **Deadline**: the moment before which a task must have finished. Often equal to its **period**: a task started every 10 ms must finish before the next start.
- **<span class="term" data-term="wcet">WCET</span> (Worst-Case Execution Time)**: the longest possible execution time of a task on a given processor, across all inputs and states. It is neither the average nor the maximum observed in tests.
- **<span class="term" data-term="timing-jitter">Jitter</span>**: the variation of the moment a task starts or ends from one cycle to the next.
- **<span class="term" data-term="rtos">RTOS</span>**: a real-time operating system (FreeRTOS, Zephyr, VxWorks...) whose scheduler guarantees that a ready task of higher priority takes the processor within a bounded delay.

``` { .text .ex-illus title="Illustration" }
brake task, period 10 ms, deadline 10 ms

cycle   start    end      duration   deadline met
1       0.00     2.10     2.10       yes
2       10.02    12.30    2.28       yes
3       20.00    29.40    9.40       yes, barely   <- worst case: cache flushed by an interrupt
4       30.05    41.20    11.15      NO            <- the brake recomputes too late
```

!!! noob "As noob"
    A commuter train that is on time on average is not enough for a traveller with a 3-minute connection: what matters is the maximum delay. Hard real time reasons the same way, on the worst case and not the average. The takeaway: **in real time, a right answer that arrives late is a wrong answer.**

:material-book-open-variant: Reference docs: [FreeRTOS, What is an RTOS?](https://www.freertos.org/Documentation/01-FreeRTOS-quick-start/01-Beginners-guide/01-RTOS-fundamentals) (accessed November 2026)
{ .doc-ref }

### SLI, SLO, SLA

**SLI (Service Level Indicator)**: the indicator I actually measure, as a share of good events. Example: the share of brake task cycles finished before the deadline.

**SLO (Service Level Objective)**: an internal numeric target on an <span class="term" data-term="sli">SLI</span>. In hard real time, the target is 100% by construction, and it is demonstrated by analysis, not only by measurement.

**SLA (Service Level Agreement)**: the promise written in a contract with a penalty. In embedded work, the contractual commitment often takes the form of a specification requirement between manufacturer and supplier, and a certification (ISO 26262, DO-178C), rather than an <span class="term" data-term="sla">SLA</span> in the online service sense; the internal <span class="term" data-term="slo">SLO</span> is still measured in testing.

:material-book-open-variant: Reference docs: [Google SRE Book, Service Level Objectives](https://sre.google/sre-book/service-level-objectives/) (2016)
{ .doc-ref }

## Determinism of time

<a class="pill pill-scope pill-scope-code" href="../architecture/#map-of-scales">Scale · Code</a> <a class="pill pill-scope pill-scope-app" href="../architecture/#map-of-scales">Scale · Application</a>

### Knowing the worst case (WCET)

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

I must guarantee that the brake task finishes in under 10 ms. I run it a million times in tests, the observed maximum is 4.2 ms: that is not a guarantee, because the worst case may need a combination of inputs, cache state and interrupts that the test never met. Two ways to estimate the WCET:

| Method | How | What it gives | Limit |
|---|---|---|---|
| measurement | run the task on the target with varied inputs, keep the maximum, add a margin | a realistic order of magnitude, quick to get | proves nothing about the cases not met |
| static analysis | a tool (such as AbsInt's aiT) computes a safe bound from the binary and a processor model | a guaranteed bound, required for high criticality levels | pessimistic on processors with complex caches and pipelines, needs bounded loops |

Analysis is only possible if the code is **analyzable**: every loop has a known maximum number of iterations, no dynamic memory allocation, no recursion. Coding rules such as MISRA C ban the allocation functions of `<stdlib.h>` for that reason (rule 21.3 of MISRA C:2012).

``` { .c .ex-bad title="Avoid" }
/* Avoid: allocation in the control loop and a loop with no known bound, the worst case cannot be computed */
void brake_task(const sensor_t *s) {
    sample_t *buf = malloc(s->count * sizeof(sample_t));
    size_t i = 0;
    while (read_sample(s, &buf[i])) { i++; }
    apply_pressure(compute_pressure(buf, i));
    free(buf);
}
```

``` { .c .ex-good title="Recommended" }
/* Good: memory reserved once, loop bounded by a constant, the worst case can be computed */
#define MAX_SAMPLES 64
static sample_t buf[MAX_SAMPLES];

void brake_task(const sensor_t *s) {
    size_t n = 0;
    for (size_t i = 0; i < MAX_SAMPLES && read_sample(s, &buf[i]); i++) { n++; }
    apply_pressure(compute_pressure(buf, n));
}
```

`malloc` can take a very variable time depending on the heap state, and can fail; the `while` loop depends on a sensor that, when faulty, can return samples forever. The bounded version has a worst case that can be computed and tested.

**When.** Any task whose deadline is a safety or operating requirement. **Why.** Without a WCET, no scheduling analysis makes sense: one cannot guarantee a sum whose terms are unknown. **Risks.** A WCET measured with no margin, or measured on a development board different from the target (other frequency, other cache), gives a false guarantee.

:material-book-open-variant: Reference docs: [AbsInt, aiT WCET Analyzers](https://www.absint.com/ait/) (accessed November 2026); [MISRA](https://misra.org.uk/) (MISRA C:2012, accessed November 2026)
{ .doc-ref }

!!! maturity "Measuring maturity"
    | Level | What I see in the team |
    |---|---|
    | N1 | every critical task has a maximum execution time measured on the target, with a margin |
    | N2 | the code of critical tasks follows rules that make it analyzable (no dynamic allocation, bounded loops), checked by a static analysis tool |
    | N3 | the WCET is recomputed on every build and a rise beyond the task's budget blocks integration |
    | N4 | the team compares computed WCET and maximum measured in the field, and adjusts its margins and processor model from the gap |

    **I measure**: the margin between WCET and deadline for each critical task, read in the build's analysis report.

## Scheduling to meet deadlines

<a class="pill pill-scope pill-scope-app" href="../architecture/#map-of-scales">Scale · Application</a>

### Fixed priorities and rate monotonic

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

Several tasks share a processor. With preemptive fixed-priority scheduling, the classic rule is <span class="term" data-term="rate-monotonic">rate monotonic</span> (Liu and Layland, 1973): the shorter the period, the higher the priority. Their result gives a simple test: if the total processor utilization (the sum of WCETs divided by periods) stays under `n × (2^(1/n) - 1)` for n tasks, every deadline is met. This bound is about 78% for 3 tasks and tends towards 69% as the number of tasks grows.

``` { .text .ex-illus title="Illustration" }
task        period   WCET    utilization
brake       10 ms    3 ms    0.30
sensor      20 ms    4 ms    0.20
log         50 ms    10 ms   0.20
total                        0.70   <  bound for 3 tasks 0.78: deadlines guaranteed

I add "telemetry", period 100 ms, WCET 15 ms: total 0.85  >  bound for 4 tasks 0.76
the simple test no longer concludes: I move to response time analysis
  worst-case response time: brake 3 ms, sensor 7 ms, log 20 ms, telemetry 75 ms
  every time is under the period: deadlines met, with 25 ms of margin for telemetry
```

**Response time analysis** computes, for each task, its worst-case finishing time by adding every possible preemption by higher-priority tasks. It is exact where the Liu and Layland bound is only sufficient.

**When.** As soon as a processor runs several periodic tasks with deadlines. **Why.** The schedule is proven on paper before being tested. **Risks.** The computation assumes independent tasks: as soon as two tasks share a resource protected by a lock, the lock waiting time enters the computation, and priority inversion can break everything.

:material-book-open-variant: Reference docs: C. L. Liu and James W. Layland, "Scheduling Algorithms for Multiprogramming in a Hard-Real-Time Environment", Journal of the ACM (1973)
{ .doc-ref }

### Priority inversion

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

In 1997, the Mars Pathfinder lander kept resetting itself at irregular intervals. The cause, described afterwards by the JPL team: a low-priority task (meteorological data) held a lock on the data bus; the high-priority task that managed the bus waited for it; and a medium-priority task (communications), which did not need the lock, kept the low task from running, hence from releasing the lock. The high task missed its deadline, and the watchdog reset the system. This is <span class="term" data-term="priority-inversion">priority inversion</span>: a high task waits, indirectly, for a medium task.

```mermaid
sequenceDiagram
  participant B as low task (weather)
  participant M as medium task (communications)
  participant H as high task (bus)
  B->>B: takes the bus lock
  H->>H: wants the lock, blocks
  M->>M: becomes ready, preempts the low task
  Note over B,H: the low task no longer runs, does not release the lock
  Note over H: the high task misses its deadline, the watchdog resets
```

The fix is **priority inheritance**: while a low task holds a lock a high task waits for, it inherits the high priority, and the medium task can no longer preempt it. On Pathfinder, the VxWorks lock had a priority inheritance option, turned off; the team turned it on remotely.

``` { .c .ex-bad title="Avoid" }
/* Avoid: a binary semaphore used as a lock, FreeRTOS applies no priority inheritance to it */
SemaphoreHandle_t bus_lock;
bus_lock = xSemaphoreCreateBinary();
xSemaphoreGive(bus_lock);
```

``` { .c .ex-good title="Recommended" }
/* Good: a mutex, which applies priority inheritance while it is held */
SemaphoreHandle_t bus_lock;
bus_lock = xSemaphoreCreateMutex();
```

In FreeRTOS, mutexes have a priority inheritance mechanism, binary semaphores do not: the binary semaphore is for signalling an event from one task to another, the mutex for protecting a resource.

**Risks.** Priority inheritance limits the wait without removing it: I keep protected sections short and count their maximum duration in the response time analysis. A design error (two locks taken in different orders) can still deadlock the system: a global lock ordering avoids it.

:material-book-open-variant: Reference docs: [Mike Jones, What really happened on Mars Rover Pathfinder](https://www.cs.cornell.edu/courses/cs614/1999sp/papers/pathfinder.html) (December 1997, based on Glenn Reeves's account, JPL); [FreeRTOS, Mutexes](https://www.freertos.org/Real-time-embedded-RTOS-mutexes.html) (accessed November 2026)
{ .doc-ref }

### Time-triggered architectures

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

Another way to get deterministic timing behavior is not to let the scheduler decide as things happen. In a **cyclic executive**, a fixed table, computed before deployment, says which task runs at which moment of each cycle; no preemption, no lock between tasks. In aerospace, ARINC 653 splits the processor into **partitions** that each get fixed time windows and a separate memory area: an application that goes wrong cannot steal another's time.

``` { .text .ex-illus title="Illustration" }
20 ms major cycle, split into fixed windows

0 ms        5 ms        10 ms       15 ms       20 ms
| brake     | sensor    | brake     | log       |
```

**When.** Certified systems where behavior must be demonstrable and identical on every cycle. **Why.** Time is guaranteed by construction, and a faulty task does not overflow onto the others. **Risks.** Not very flexible: adding a task means recomputing the whole table, and time reserved but unused is lost.

:material-book-open-variant: Reference docs: Hermann Kopetz, "Real-Time Systems: Design Principles for Distributed Embedded Applications", 2nd edition (Springer, 2011)
{ .doc-ref }

!!! maturity "Measuring maturity"
    | Level | What I see in the team |
    |---|---|
    | N1 | task priorities are chosen and written down, and shared locks are mutexes with priority inheritance |
    | N2 | a scheduling analysis (utilization, response time) is done on every task addition, with WCETs and the duration of protected sections |
    | N3 | the analysis is redone automatically on every build from the computed WCETs, and an unguaranteed deadline blocks integration |
    | N4 | the team compares computed and measured response times on the target, and adjusts priorities, periods or splitting from the gap |

    **I measure**: the margin between worst-case response time and deadline for each task, read in the scheduling analysis report.

## Measuring and testing time

<a class="pill pill-scope pill-scope-code" href="../architecture/#map-of-scales">Scale · Code</a> <a class="pill pill-scope pill-scope-infra" href="../architecture/#map-of-scales">Scale · Infrastructure</a>

### Real-time Linux and latency measurement

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

My industrial robot runs Linux, and its control loop must wake up every millisecond. A standard Linux can delay that wake-up by several milliseconds when the kernel is busy elsewhere. The **PREEMPT_RT** patches make almost the whole kernel preemptible and bound that delay; they were merged into the mainline kernel for version 6.12, released at the end of 2024, after about twenty years of development outside the main tree.

*cyclictest: complements PREEMPT_RT, stress-ng*
{ .tool-rel }

The reference tool to measure this latency is `cyclictest` (rt-tests package): a high-priority thread asks to be woken at fixed intervals and records the gap between the planned and the actual time. I run it **while** the machine is loaded (`stress-ng`, network, disk), because idle latency says nothing about the worst case.

``` { .text .ex-ref title="Reference · cyclictest" }
$ sudo cyclictest --mlockall --priority=90 --interval=1000 --loops=1000000
T: 0 ( 4182) P:90 I:1000 C:1000000 Min:      2 Act:    4 Avg:    3 Max:      47
```

Values are in microseconds: here, over a million wake-ups, the worst delay observed is 47 µs (example figures). It is a measurement, not a proof: I make it last hours, under load, and redo it on every kernel or hardware configuration change.

**Risks.** A single badly tuned option (processor power management, interrupts badly spread across cores) pushes the worst case up: I document the measured configuration with the result.

:material-book-open-variant: Reference docs: [LWN, The realtime preemption pull request](https://lwn.net/Articles/990985/) (September 2024); [Linux Foundation, cyclictest](https://wiki.linuxfoundation.org/realtime/documentation/howto/tools/cyclictest/start) (accessed November 2026)
{ .doc-ref }

### Testing on target, in simulation and on a bench

<span class="pill pill-status pill-status-ok" title="Still valid, checked November 2026">Current · 11/2026</span>

Timing behavior depends on the real processor: a test on my PC proves the logic, not the time. So several test levels are stacked:

| Level | What runs | What it proves |
|---|---|---|
| unit tests on PC | the logic, compiled for the PC | the computations, with fixed inputs; the [Determinism](determinisme.md) core applies (injected clock, no hidden randomness) |
| SIL (software in the loop) | the complete software against a simulated model of the vehicle or the machine | operating scenarios, replayed identically |
| tests on target | the final binary on the real processor | execution times, jitter, interrupts |
| <span class="term" data-term="hil-testing">HIL</span> (hardware in the loop) | the real controller plugged into a bench that simulates sensors and actuators in real time | the complete behavior, deadlines included, sensor failures too |

Safety standards set what must be proven depending on criticality: ISO 26262 in automotive (2nd edition, 2018), DO-178C in aerospace (2011), IEC 61508 for industry (2nd edition, 2010). For software at the most critical level, DO-178C requires <span class="term" data-term="mc-dc">MC/DC</span> coverage: each condition of a decision must have shown, in a test, that it alone changes the result.

``` { .text .ex-illus title="Illustration" }
decision: brake = (pedal_pressed AND speed > 5) OR emergency

test   pedal   speed>5   emergency   brake   what it shows
1      T       T         F           T       reference
2      F       T         F           F       pedal alone changes the result (1 vs 2)
3      T       F         F           F       speed alone changes the result (1 vs 3)
4      F       T         T           T       emergency alone changes the result (2 vs 4)
```

**Risks.** A HIL bench whose sensor model is too ideal (no noise, no delay) validates a system that fails on the road. I replay real sensor recordings on the bench, including those of known failures.

:material-book-open-variant: Reference docs: [RTCA, DO-178C](https://www.rtca.org/do-178/) (2011, accessed November 2026); ISO 26262, Road vehicles, Functional safety, 2nd edition (2018)
{ .doc-ref }

!!! maturity "Measuring maturity"
    | Level | What I see in the team |
    |---|---|
    | N1 | the logic has unit tests, and times are measured by hand on the target before a delivery |
    | N2 | scenarios run in SIL on every MR, latency and execution times are measured on the target on every release build |
    | N3 | a HIL bench replays scenarios and failure recordings every night, and a missed deadline blocks delivery |
    | N4 | missed deadlines and latencies observed in the field are reported and compared with the bench measurements, and the bench is corrected when it is too optimistic |

    **I measure**: the number of missed deadlines per million cycles on the HIL bench, and the gap between the bench's maximum latency and the field's.

## Measuring success

I know a practice from this page works when a number has moved, not when it is in place. I record a baseline before (for example 3 missed deadlines per million cycles on the bench and an unknown WCET for half of the tasks, example figures), I measure the same thing the same way afterwards, over a long enough campaign (several nights on the bench), and I keep a guard metric that must not degrade: processor margin must not melt because I added measurement tasks.

| Solution | Success indicator (SLI) | Likely SLO | Likely SLA |
|---|---|---|---|
| computed WCET and analyzable code | share of critical tasks with a computed WCET under their budget | 100% | n/a: the commitment goes through the manufacturer's specification and certification |
| scheduling analysis | share of tasks whose worst-case response time is under the deadline | 100% | n/a: specification requirement, not a service contract |
| mutexes with priority inheritance | deadlines missed by a high task waiting on a lock, on the bench | 0 | n/a: no external contract |
| PREEMPT_RT Linux | maximum `cyclictest` latency under load, over 24 h | under 100 µs (example, depends on hardware) | n/a: no external contract |
| HIL bench | missed deadlines per million cycles | 0 | n/a: the commitment goes through certification |

[Take with caution: example values, to set according to the product, the hardware and the criticality level]

## Pitfalls to avoid

| Pitfall | What happens | Solution |
| --- | --- | --- |
| **The observed maximum taken for the worst case**: I ran the task a million times, the maximum is 4.2 ms, so the WCET is 4.2 ms. | A combination never tested (flushed cache, interrupt) exceeds the deadline in the field. | WCET by analysis, or measurement on target with margin and adverse conditions ([Knowing the worst case](#knowing-the-worst-case-wcet)). |
| **`malloc` in the control loop**: I allocate a buffer on every cycle. | Allocation time varies with the heap state, and allocation can fail after hours. | Memory reserved at startup, bounded loops ([Knowing the worst case](#knowing-the-worst-case-wcet)). |
| **A binary semaphore as a lock**: I protect the bus with `xSemaphoreCreateBinary`. | No priority inheritance: a medium task indirectly blocks the high task. | A mutex, short protected sections ([Priority inversion](#priority-inversion)). |
| **Latency measured at idle**: `cyclictest` on a machine doing nothing. | The real worst case, under network and disk load, is ten times higher. | Long measurement, under load ([Real-time Linux](#real-time-linux-and-latency-measurement)). |
| **Time tested on PC**: tests pass on my machine, I conclude deadlines are met. | The target processor is slower and has another cache. | Tests on target and HIL bench for anything time-related ([Testing on target](#testing-on-target-in-simulation-and-on-a-bench)). |
| **A task added without redoing the analysis**: the new telemetry "only takes 15%". | Utilization exceeds the bound and an existing task misses its deadline. | Scheduling analysis on every addition ([Fixed priorities and rate monotonic](#fixed-priorities-and-rate-monotonic)). |

## What interviews ask

The typical questions:

- "What is the difference between hard and soft real time?" To answer: hard, missing the deadline is a failure; soft, a degradation; I give an example of each and say real time is about the worst case, not average speed ([Real time, deadline, worst case](#real-time-deadline-worst-case)).
- "How do you guarantee a task meets its deadline?" To answer: WCET by analysis or measurement with margin, analyzable code, then scheduling analysis (rate monotonic, response time) ([Knowing the worst case](#knowing-the-worst-case-wcet), [Fixed priorities and rate monotonic](#fixed-priorities-and-rate-monotonic)).
- "What is priority inversion?" To answer: I tell the Mars Pathfinder story, then priority inheritance and the difference between a mutex and a binary semaphore ([Priority inversion](#priority-inversion)).
- "How do you test a real-time embedded system?" To answer: unit tests on PC for the logic, SIL for scenarios, tests on target for time, a HIL bench for the whole, and the coverage required by the domain's standard ([Testing on target](#testing-on-target-in-simulation-and-on-a-bench)).

What makes a good answer: reasoning in worst cases and margins, and saying what measurement does not prove.

The questions by role, with more detailed answers and worked exercises: [Software Engineer](../entretiens/software-engineer/questions.md), [QA Engineer](../entretiens/qa-engineer/questions.md).

## What to use in which situation

| Situation | I use |
|---|---|
| my braking task must finish in under 10 ms on every cycle, and I must prove it | WCET by static analysis, analyzable code |
| I add a task on a processor that already runs three | utilization analysis then response time analysis |
| a high-priority task occasionally misses its deadline although it is short | look for priority inversion, mutex with inheritance |
| my certified system must behave identically on every cycle | cyclic executive or ARINC 653 partitions |
| my control loop runs on Linux and must wake up every millisecond | PREEMPT_RT kernel, `cyclictest` under load |
| I must validate the complete controller with sensor failures | HIL bench with real recordings |

## Sources

- C. L. Liu and James W. Layland, "Scheduling Algorithms for Multiprogramming in a Hard-Real-Time Environment", Journal of the ACM (1973)
- Hermann Kopetz, "Real-Time Systems: Design Principles for Distributed Embedded Applications", 2nd edition (2011)
- [Mike Jones, What really happened on Mars Rover Pathfinder (1997)](https://www.cs.cornell.edu/courses/cs614/1999sp/papers/pathfinder.html)
- [FreeRTOS, What is an RTOS? (accessed November 2026)](https://www.freertos.org/Documentation/01-FreeRTOS-quick-start/01-Beginners-guide/01-RTOS-fundamentals)
- [FreeRTOS, Mutexes (accessed November 2026)](https://www.freertos.org/Real-time-embedded-RTOS-mutexes.html)
- [AbsInt, aiT WCET Analyzers (accessed November 2026)](https://www.absint.com/ait/)
- [MISRA (accessed November 2026)](https://misra.org.uk/)
- [LWN, The realtime preemption pull request (September 2024)](https://lwn.net/Articles/990985/)
- [Linux Foundation, cyclictest (accessed November 2026)](https://wiki.linuxfoundation.org/realtime/documentation/howto/tools/cyclictest/start)
- [RTCA, DO-178C (2011)](https://www.rtca.org/do-178/)
- ISO 26262, Road vehicles, Functional safety, 2nd edition (2018)
- IEC 61508, Functional safety of electrical/electronic/programmable electronic safety-related systems, 2nd edition (2010)
- [Google SRE Book, Service Level Objectives (2016)](https://sre.google/sre-book/service-level-objectives/)
