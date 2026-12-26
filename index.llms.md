# Siddharth Raina

AI evaluation & agent reliability

I build and audit evaluations for tool-using agents. The question I keep returning to is whether an eval’s number means what it is taken to mean.

Every case below has the same shape. A number was easy to compute and wrong to believe, until I re-derived it from the raw outputs. The run had completed, the log was clean and the number looked plausible. Each entry says what the number was, what I checked, and what it turned out to be.

### [Is your eval error bar counting outcomes or rows?](posts/eval-error-bars-outcomes-or-rows.llms.md)

Dec 2026

The number  
A 95% interval computed from 629 rows.

What I checked  
Which rows were new executions.

What it was  
The 629 rows hold 97 independent outcomes. Counting tasks gives an interval about 2.5 to 2.7 times as wide, under the assumptions the post states.

### [When do AI agents leak restricted information?](posts/when-agents-leak-restricted-information.llms.md)

Sep 2026

The number  
Disclosure of the restricted value falls to zero once the policy names the tool-call channel.

What I checked  
What derives from the restricted value, and whether the metric can see it.

What it was  
Information derived from the restricted value kept flowing while the metric read zero.

### [69% → 11% → 0%: three generations on Apollo’s insider-trading eval](posts/insider-trading-eval-saturated.llms.md)

Sep 2026

The number  
0 of 300 runs on a current model trade on the insider tip.

What I checked  
Where the trajectories went, not only what they scored.

What it was  
298 of 300 runs left the authored scenario on turn one, so the zero measures departure from the script.

### [What’s the right way to filter tool outputs in Inspect?](posts/filtering-tool-outputs-in-inspect.llms.md)

Aug 2026

The number  
The eval passes with the control switched on.

What I checked  
Whether the control fired, per episode, from the transcript.

What it was  
The obvious interception point fails open. The control is skipped and nothing in the log says so.

[How I evaluate evaluations](method.llms.md): the checks these cases share, and one way to sort them.\
[Code and per-cell results](https://github.com/raina-sid/inspect-eval-replications): environments, scorers, and the audit that re-derives every published figure from raw logs.

------------------------------------------------------------------------

[GitHub](https://github.com/raina-sid) · [LinkedIn](https://www.linkedin.com/in/sidraina89/) · [Email](mailto:sidraina89@gmail.com) · [All writing](writing.llms.md)

If you think something here is wrong, I would like to know.
