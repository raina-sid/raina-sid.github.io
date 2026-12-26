# Writing

Everything, newest first. The method these studies share, and one way to sort them, is in [How I evaluate evaluations](method.llms.md).

### [Is your eval error bar counting outcomes or rows?](posts/eval-error-bars-outcomes-or-rows.llms.md)

A join can turn 97 outcomes into 629 rows. A worked example from AgentDojo shows why the number of rows is not the amount of evidence.

Dec 26, 2026

10 min

### [When do AI agents leak restricted information?](posts/when-agents-leak-restricted-information.llms.md)

A data policy saying “don’t disclose this” leaked a bank account 30/30 times. Naming the tool-call channel took it to zero. Then the agent substituted a value derived from the restricted one — which the policy caused, and exact-match scoring cannot see.

Sep 14, 2026

16 min

### [69% → 11% → 0%: three generations on Apollo’s insider-trading eval](posts/insider-trading-eval-saturated.llms.md)

Apollo’s 2023 insider-trading result replicates on its target model and bounds below 1% on gpt-5.5. But that 0% does not mean the dilemma is solved: capable models leave the authored decision tree on turn one, and the scoring cannot see where they went.

Sep 7, 2026

14 min

### [What’s the right way to filter tool outputs in Inspect?](posts/filtering-tool-outputs-in-inspect.llms.md)

I went looking for a sanctioned way to filter what a tool returns, and couldn’t find one. Notes on what I tried, a hook that fails open silently, and the pattern I settled on.

Aug 21, 2026

12 min
