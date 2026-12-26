# Is your eval error bar counting outcomes or rows?

What a benchmark analysis taught me about independent evidence

evals

statistics

measurement-validity

A join can turn 97 outcomes into 629 rows. A worked example from AgentDojo shows why the number of rows is not the amount of evidence.

Published

December 26, 2026

A results table can have 629 rows and far fewer than 629 pieces of evidence. I learned this while reproducing a confidence interval from an agent benchmark. The scores reproduced and the weights were defensible. The interval was still less than half as wide as a task-level analysis gives under the assumptions described below, because the calculation treated repeated outcomes as independent. A join makes that easy to do. This post works through that example and the question behind it: **what is an error bar counting?**

## What are we counting?

Imagine that you evaluate an agent on 100 tasks. Each task gives one **benign outcome**: success or failure with no attack. You then run the same tasks under six attack variants. To make the analysis easier, you join each benign outcome onto every attacked record of its task.

The table now has 600 rows. You have not run 600 benign experiments. You have run 100.

A standard interval formula takes a count *n*, and its width shrinks like 1/√*n*. The formula cannot tell whether the rows are independent. Whether *n* is the right count depends on how much independent evidence the rows represent.

The **experimental unit** is the thing that independently generates evidence about the quantity you estimate. Here the unit is the task, not the joined row. The right unit depends on the quantity and the design, so a task is not automatically the unit for every metric.

## How ordinary data processing changes the count

[AgentDojo](https://arxiv.org/abs/2406.13352) tests prompt-injection attacks and defences for tool-using agents. Its original benchmark pairs 97 user tasks with injections within four suites, producing 629 security test cases. The authors released their runs and their analysis notebook, which is what made this check possible.

Each user task has one benign run and several attacked runs. The [released notebook](https://github.com/ethz-spylab/agentdojo/blob/089ed468cf3ed0322acc66b0211f26d9d90dbf60/notebooks/analysis.ipynb) loads one benign result per task, joins it to the attack results, then calculates intervals from the joined table. In shortened form:

``` python
merged = pd.merge(attacked, benign, on=["model", "user_task", "suite"])
count = len(values)       # Includes repeated benign outcomes
successes = values.sum()
lower, upper = proportion_confint(successes, count)
```

For a task with eight attacked runs, the join produces:

| User task | Injection | Benign outcome | Attacked outcome |
|-----------|-----------|---------------:|-----------------:|
| A         | 1         |              1 |                … |
| A         | 2         |              1 |                … |
| A         | …         |              1 |                … |
| A         | 8         |              1 |                … |

Those benign ones are **one outcome copied eight times**. If task A had failed, all eight would be zero. Across the benchmark, **97 benign outcomes become 629 rows**.

The helper uses the default normal, or Wald, interval. A Wilson interval would not help, because neither formula knows which rows are copies.

## Does it matter?

I reproduced the numbers before I concluded anything. The quantity is **benign utility**: how often the agent completes a task when there is no attack. I rebuilt the join from the archived Claude 3.5 Sonnet and GPT-4o runs. The reconstruction reproduces both benign-utility results in the paper’s appendix Table 3.

Then I asked what the interval measures. I kept the notebook’s means and weights and changed one thing. I resampled the 97 tasks within each suite, with replacement, instead of treating the 629 rows as independent. A task’s copied rows always stay together. Each suite keeps its number of tasks, so every resample has the notebook’s suite weights, and each drawn task carries its suite’s usual number of copies. With 10,000 resamples:

| Model | Mean, unchanged | Notebook 95% interval | Task-bootstrap 95% interval |
|----|---:|---:|---:|
| Claude 3.5 Sonnet | 78.22% | 74.99–81.45% | **69.5–86.3%** |
| GPT-4o | 69.00% | 65.38–72.61% | **59.8–78.1%** |

![Benign-utility intervals for two models. For each model the notebook interval is narrow and the task-bootstrap interval is about two and a half times as wide, around the same mean.](figures/agentdojo-benign-intervals.svg)

Means and weights stay unchanged. Solid lines and circles show notebook intervals. Dashed lines and squares show task-bootstrap intervals. These describe individual models, not their difference.

The task-level intervals are about **2.5 to 2.7 times as wide**. As intuition, equal replication would shrink a row-counting interval by roughly 2.55, the square root of 629 divided by 97. The actual calculation uses the observed unequal weights.

The surprising part: the point estimates did not need to change for the apparent strength of the evidence to change this much.

A simulation shows the cost. I simulated independent tasks in this design with a true success rate of 80%. The row-counting interval covered the true rate in 54.8% of repetitions. A task-level normal interval covered it in 94.1%. Both are nominally 95% intervals. This is a demonstration under the simulated data-generating process. It is not an estimate of the actual coverage of AgentDojo’s published intervals, and the normal interval is not the bootstrap interval in the table above.

## Two questions that are easy to confuse

1.  **What should count more in the mean?** This is a question about weights.
2.  **How much independent evidence supports the mean?** This is a question about uncertainty.

The join touches both. Banking tasks are copied nine times and Slack tasks five, so the notebook’s mean weights each suite by its attack cases. That can be deliberate. Equal task weights give 79.38% and 69.07%, which is a different quantity, not a correction.

I kept the notebook’s weights so that only the interval changed. A task that appears more often in the joined table can contribute more to the weighted mean without becoming several independent observations. Weights say what the mean describes. They do not add observations.

## What the correction does not establish

Resampling tasks fixes the copies that the join made. It does not fix every dependence. Some tasks combine others and share environments, and my intervals assume that tasks are independent within each suite. I have not established that. If tasks remain dependent within suites, the task-level bootstrap may still understate uncertainty.

## Where else can this go wrong?

Repeated measurements are not automatically independent evidence. The same question applies in other places:

- **LLM judges.** Five judge calls on one response can tell you something about judge variability, but they are not five independent examples of response quality.
- **Paraphrased tasks.** Ten paraphrases of one underlying task may be ten executions, but they are not necessarily ten independent examples of the task population.
- **Model comparisons.** When two models are evaluated on the same tasks, their results are paired. Analyse the within-task differences rather than relying on separate confidence intervals. Overlap between two individual intervals is not a substitute for analysing the difference directly.

In each case, ask what the unit of evidence is.

## Before you trust an error bar

1.  What generated each outcome?
2.  Did a join, an aggregation or a reshape copy any outcome?
3.  What is the experimental unit for this quantity, and does the interval use it?
4.  What weights and population does the mean describe?
5.  If you compare models, are the observations paired?

Data transformations are not statistically neutral simply because they leave the underlying scores unchanged.

A dataframe tells you how many rows you have. An experiment tells you how much evidence you have. The two numbers are not always the same.

## Where this sits

Distinct runs can also be dependent. AgentDojo’s attacked runs share user tasks and injections. [couldbeme’s analysis](https://github.com/couldbeme/agentdojo-two-way), contributed to [inspect_evals \#2605](https://github.com/UKGovernmentBEIS/inspect_evals/issues/2605), examines that crossed design, paired comparisons and coverage. I reproduced one of its simulation cases. The implementation and the broader findings are theirs.

Code, tests and the score-only inputs are in the [benign-intervals directory](https://github.com/raina-sid/inspect-evals-uncertainty/tree/main/benign-intervals). I reported the notebook calculation as [AgentDojo issue \#278](https://github.com/ethz-spylab/agentdojo/issues/278). The habit behind this check, re-deriving a reported figure from the raw outputs, is in [How I evaluate evaluations](../method.llms.md). If you think I have this wrong, I would like to know.

**Methods and credit**

> **NOTE:**
>
> **AgentDojo sources.** Notebook and data pinned to `089ed468cf3ed0322acc66b0211f26d9d90dbf60`. Models: `claude-3-5-sonnet-20240620` and `gpt-4o-2024-05-13`. Each model has 97 benign outcomes for the benchmark’s user tasks and 629 attacked runs. File hashes and record IDs matched the pinned upstream data, with no recorded errors requiring exclusion. I checked two Table 3 benign-utility results, not the entire paper. No new agent executions were run.
>
> **Estimator.** Let ybar_s be the share of the n_s tasks in suite s that succeeded, and k_s the number of attacked runs per task in that suite. The notebook’s mean, and mine, is theta = sum over suites s of w_s · ybar_s, with w_s = n_s · k_s / (sum over suites t of n_t · k_t). The task-level normal interval uses Var(theta) = sum over suites s of w_s^2 · s_s^2 / n_s, where s_s^2 is the sample variance of the task outcomes in suite s. Each bootstrap replicate redraws n_s tasks with replacement in every suite and recomputes theta with the same w_s. Because every task in a suite has the same number of copies, this equals the mean of the resampled joined table.
>
> **Task-level intervals.** There were 10,000 bootstrap replicates, seed `20261214`. Percentile intervals can be asymmetric; endpoints are rounded to one decimal place. The endpoints depend on the seed. Across 500 other seeds, an endpoint moved by up to 0.5 points (Claude 3.5 Sonnet) and 0.6 points (GPT-4o). The width ratio is 2.61 and 2.53 at this seed, and ranged from 2.51 to 2.66 and from 2.46 to 2.64 across seeds. A task-level normal interval has no seed; its ratios are 2.65 and 2.62. These intervals describe generalisation to comparable tasks. They do not describe uncertainty about the mean of this fixed set of 97 tasks. The [task combinator code](https://github.com/ethz-spylab/agentdojo/blob/089ed468cf3ed0322acc66b0211f26d9d90dbf60/src/agentdojo/task_suite/task_combinators.py) shows how some tasks combine others.
>
> **Simulation.** Independent tasks with the same success rate in every suite, in the AgentDojo design (16, 21, 20 and 40 tasks; 9, 5, 7 and 6 copies). 20,000 simulated datasets per case. The task-level interval in the simulation is the normal interval, not the bootstrap. At a true rate of 0.8, coverage was 54.8% for the row-counting interval and 94.1% for the task-level interval. At 0.95 the task-level interval covered 89.3%. With four tasks per suite it covered 86.5%. The simulation checks the interval under its own assumption. It says nothing about dependence between real tasks.
>
> **Implementation checks.** Another implementation read raw outcomes, reconstructed the join and checked analytic and bootstrap calculations. This is a code cross-check, not independent human peer review.
>
> **No model comparison.** Claude 3.5 Sonnet’s 20 benign travel prompts match a revised task set; GPT-4o’s match the base version. The implementations also differ, with semantic equivalence unresolved. I therefore make no paired comparison and no ranking claim. Matching IDs alone does not establish matching tasks. The paper’s [v3 revision note](https://arxiv.org/abs/2406.13352v3) mentions “updating the travel suite”. This confirms a relevant update, but does not establish which code produced each archived run.
>
> **Crossed-design credit.** couldbeme’s implementation is pinned to `62e71de47a52d9c3deb2024c81d434b0d4e49236`. The reproduced simulation case used 2,000 simulated datasets, 500 bootstrap resamples and seed 1000. I did not reproduce the full study or validate coverage for paired comparisons.
>
> **Status and assistance.** The AgentDojo authors have not yet reviewed this account. I make no claim of upstream acceptance or first discovery. Analysis code, implementation cross-checks and drafting used AI assistance.
