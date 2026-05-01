# The Inhabited Writing Test

The final check. The one that cannot be automated.

---

## The Test

Read your draft paragraph by paragraph. For each paragraph, ask:

> *Does this feel as though a specific human being — with a specific history, a specific
> argument they have stress-tested against its own weaknesses, and specific stakes in being
> right — was present when it was written?*

If yes: the paragraph passes. Move to the next.

If no: the paragraph is **uninhabited**. It contains correct information arranged
in grammatically acceptable order, but no evidence that a particular person with
particular knowledge and a particular position chose these words.

---

## What Uninhabited Writing Looks Like

You can recognise it by its symptoms:

**Correct but bloodless.** Everything it says is true. None of it is surprising.
The paragraph could appear in any competent report on the subject.

**Generic structure.** Claim → supporting evidence → conclusion. No unexpected turn.
No moment where the writer's specific experience illuminates something the reader
didn't expect to find here.

**The position is implied, not stated.** The writer believes something — you can feel
it — but they never say it outright. They've arranged evidence to suggest a conclusion
they won't commit to.

**No detail that proves the writer was there.** The specific image, the specific number,
the specific failure, the specific conversation — these are what make writing inhabited.
Their absence makes it generic.

---

## What Inhabited Writing Looks Like

A paragraph written by a specific human has at least one of:

- A **concrete detail** that only someone with direct experience would choose
- A **stated position** — not "one might argue" but "this is wrong, and here is why"
- A **moment of surprise** — an analogy, a reversal, a fact that reframes the question
- **The writer's specific ignorance acknowledged** — what they don't know, and why it matters
- **A connection between two things** that no one else has connected in quite this way

---

## The Fix When a Paragraph Fails

1. Find the most generic sentence in the paragraph.
2. Ask: what is the specific thing I know about this that is not in this sentence?
3. Write that instead.

The specific thing might be:
- A number (not "many studies" but "eleven studies, all in Western clinical settings")
- A location (not "in urban areas" but "on Sukhumvit Road at 9am on a Tuesday")
- A failure (not "the approach has limitations" but "I tried this in 2019 and it destroyed the project")
- A contradiction (not "there are different views" but "I held the opposite view until last year")
- An admission (not "this is complex" but "I don't understand the mechanism — only the outcome")

---

## Why This Is the Final Test

The 11 prior levels of the writing diagnostic are mechanical. A sufficiently attentive
writer can run through them with a checklist. This test is not mechanical.

It asks whether you — the specific person who wrote this — are *in* the writing. Not your
generic professional self. Not your polished-for-publication self. The self with the
particular argument and the particular knowledge and the particular failure that no one
else has had.

That self is irreplaceable. It is what makes the difference between writing that informs
and writing that stays with the reader.

---

## For AI Agents

When generating content in the user's voice, apply this test before returning output:

1. Read the draft
2. Identify the most generic paragraph
3. Ask: what specific detail from the user's PERSONA_BLUEPRINT, Memory, or current
   context could make this paragraph inhabited?
4. Add that detail
5. Re-read — does it feel like this specific person wrote it?

If the answer is still no, flag it: `[INHABITED-TEST FAIL: paragraph 3 — needs specific detail]`
Do not return uninhabited writing as finished output.
