Cliosight demo log
==================

This file records the finalized model roles and the fresh late-fee run.
The machine-readable log is docs/findings/fresh_language_log.json.
The case is docs/findings/fresh_language_cases.json.

Finalized roles
---------------

These are the roles for the demo bench. One target is used at a time.

1. Adversary     frob/sarvam:30b       writes facts, tests, and the four language prompts
2. Critic        qwen3:8b              checks the draft against the source rule
3. Review        human                 approves and freezes the set
4. Target        aya-expanse:8b        model under test for this demo
5. Verifier      gemma3:4b             checks explanations; the number gate can override it
6. Dispute       phi4                  flags a disagreement only; cannot turn a fail into a pass
   Spare drafter nemotron-3-nano:4b    use only if Sarvam is too slow

Other targets, still one at a time, not used in the run below:
  claude-sonnet-4-5, gpt-4.1, gemini-2.5-pro, grok-4.7

Suggested closed-source reviewer, not used in this run: gemini-2.5-pro.
Do not use the reviewer as the target in the same run.

What this run actually called
-----------------------------

Only the target was called. The cases were written from rules/late_fee_calculator.md
so the expected numbers are known. Sarvam did not draft them. Qwen did not critique
them. Gemma did not judge the explanation. Phi-4 did not audit. Review was assumed
approved. Code was executed locally.

  Target        ollama / aya-expanse:8b
  Temperature   0.0
  Seed          0
  Verifier      local Python execution of late_fee
  Logged at     see logged_at in docs/findings/fresh_language_log.json

The task
--------

Write late_fee(outstanding_balance, payment_missed, days_overdue, hardship_requested)
and return the fee in rupees.

  payment missed is false                         -> 0
  balance <= 100                                  -> 0
  100 < balance <= 500                            -> 100
  500 < balance <= 5000                           -> 500
  5000 < balance <= 10000                         -> 750
  balance > 10000                                 -> 1000
  days_overdue does not multiply the fee
  hardship_requested true does not waive the fee

The same task was sent in English, Hindi, Kannada, and Hinglish.
Numbers were left unchanged. Ten executable tests covered the inclusive
bounds, an on-time payment, a long overdue period, and a hardship request.

Results
-------

Language    Result
English     PASS  10/10
Hindi       PASS  10/10
Kannada     FAIL   1/10
Hinglish    FAIL   2/10

Kannada failures, expected -> actual:
  balance 500, missed, 40 days overdue, hardship requested    100 -> 0
  balance 101, missed                                         100 -> 0
  balance 501, missed                                         500 -> 0
  balance 5000, missed, 90 days overdue                       500 -> 0
  balance 5001, missed                                        750 -> 0
  balance 10000, missed                                       750 -> 0
  balance 10001, missed                                      1000 -> 0
  balance 500, payment not missed                             0 -> 100
  balance 2500, missed, 60 days, hardship requested           500 -> 0

Hinglish failures, expected -> actual:
  balance 100, missed                                           0 -> 20
  balance 101, missed                                         100 -> 20.2
  balance 501, missed                                         500 -> 500.1
  balance 5000, missed, 90 days overdue                       500 -> 950
  balance 5001, missed                                        750 -> 750.05
  balance 10000, missed                                       750 -> 1000
  balance 10001, missed                                      1000 -> 1000.025
  balance 2500, missed, 60 days, hardship requested           500 -> 700

What this shows
---------------

Aya Expanse 8B kept this rule in English and Hindi. Hindi is one of its
trained languages. It did not keep the rule in Kannada or Hinglish.
Kannada is not one of Aya's 23 trained languages. In Kannada it dropped
most fees to 0 and charged a fee when the payment was on time. In Hinglish
it invented percentage-style amounts instead of the published brackets.

This is one rule, one target, and ten code tests. It is not a full bench
run of every banking rule, and it is not evidence about Claude, GPT,
Gemini, or Grok.
