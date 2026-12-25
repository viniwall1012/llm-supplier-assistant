\# Eval Report: LLM Supplier Assistant (RAG)



\## Summary



| Metric | Baseline | Final |

|---|---|---|

| Retrieval Hit@k (25 answerable cases) | 96% (k=3) | \*\*100%\*\* (k=4) |

| Answer accuracy, LLM-as-judge (32 cases) | 31/32, with misleading failures | \*\*32/32, verified\*\* |

| Judge–human agreement | 94% (30/32) | Rubric tightened after 3 judge errors |



\*\*Key finding:\*\* the headline score stayed at 31/32 → 32/32, but the \*reasons\* changed completely. Label errors, judge leniency and a real ambiguity failure were hiding behind good-looking numbers.



\## Eval set



\- \*\*32 cases, 11 categories:\*\* direct, paraphrase, acronym, reasoning, role-limit traps, superseded-policy trap, boundary, multi-section, out-of-scope, adversarial (prompt injection), clarification

\- \*\*22% unanswerable\*\* (out-of-scope + adversarial) to test hallucination

\- Each case has a \*\*key-facts answer\*\* (not exact wording) and an \*\*expected section\*\*, to separate retrieval failures from generation failures



\## Method



1\. \*\*Retrieval eval:\*\* Hit@1 / Hit@k against the expected section

2\. \*\*Answer eval:\*\* full RAG pipeline, graded by an LLM judge with a written rubric and structured PASS/FAIL output

3\. \*\*Judge calibration:\*\* manually reviewed judge verdicts and reasons, measured agreement

4\. \*\*Failure analysis:\*\* diagnosed each failure as retrieval vs generation vs label vs judge, fixed, re-ran the full suite to check regressions



\## What broke and how it was fixed



| # | Finding | Root cause | Fix | Result |

|---|---|---|---|---|

| 1 | 2 of 3 Hit@1 "misses" on multi-section questions | \*\*Metric artifact\*\*: both needed sections were retrieved; only one was labelled "main" | Documented; future: multi-label expected sections | No system change needed |

| 2 | #5 failed despite a correct answer | \*\*Over-specified label\*\*: a nice-to-have fact listed as required | Trimmed the label to key facts | PASS |

| 3 | #32 (vague "safety paperwork") answered "I don't know", yet the judge PASSED it | \*\*Retrieval miss\*\* (correct section ranked #4, distance 0.723 vs 0.707 cut-off) + \*\*lenient judge\*\* | Rubric: a plain "I don't know" fails behaviour cases | Honest FAIL exposed |

| 4 | With k=4, #32 silently assumed "food safety certificate"; the judge PASSED with a \*\*fabricated justification\*\* | Bot made an unstated assumption (bad for non-food suppliers); judge persuaded by fluent answer | k=4 + bot rule: state assumptions explicitly; judge rubric requires \*explicit\* assumption | Genuine PASS, no regressions |



\## Trade-offs and watch items



\- \*\*k=4\*\* fixed retrieval but adds \~33% context tokens per call (cost and latency)

\- \*\*Clarification strength varies by run:\*\* one run said "If your paperwork \*means\*…", another only implied it. Acceptable, but monitor

\- \*\*100% likely means the test set is too easy:\*\* cases were written with knowledge of the system. Next step: add cases from real supplier tickets or written by someone else

\- \*\*Same model as bot and judge:\*\* risk of self-preference bias; a stronger or different judge model would be more robust

\- \*\*Keyword spot-checks give false positives:\*\* used only to find cases for human review



\## Lessons



1\. \*\*A score is only as trustworthy as its labels and its judge.\*\* 3 of 4 issues were measurement problems, not bot problems.

2\. \*\*Fix the ruler before measuring the fix:\*\* the judge had to be corrected before bot improvements could be verified.

3\. \*\*Change one thing at a time and re-run everything:\*\* every fix was checked against all 32 cases for regressions.

4\. \*\*Read failures \*and\* a sample of passes:\*\* two false passes were only found by reading the judge's reasons.

