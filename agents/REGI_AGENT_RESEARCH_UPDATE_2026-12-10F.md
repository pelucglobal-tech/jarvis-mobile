# REGI · Research and improvement update · 10 December 2026

## Scope reviewed

This update combines selected public YouTube material, official platform documentation and the current REGI preview implementation. Video review is based on public descriptions and chapter information where available; it is not a claim that every video was watched in full.

## Sources reviewed

- Google Cloud Tech, **How Google engineers build AI agents in production (complete roadmap)**, 23 November 2026. Its Learn / Guard / Review / Score framework emphasizes persistent context, modular skills, deterministic safeguards, secret scanning, bounded retries, code review and evaluation of tool use, memory and multi-agent handoffs.
- Dr. Maryam Miradi, **End-to-End Agentic AI System Design in 20min: My 14-Layer Stack for Production AI Agents**, 13 September 2026. Useful architecture checklist: requirements, orchestration, agent boundaries, context, state, knowledge, actions, authority, runtime, recovery, evaluation, observability and controlled learning.
- AI Engineer, **Building Reliable AI Agents with Durable Execution**, 14 September 2026. Highlights checkpoints, resumability, cancellation and human approval in long-running workflows.
- AI Engineer, **Designing Long-Running AI Agents**, 5 December 2026. Covers context compaction, worker coordination, traces and failure modes in long-running work.
- Microsoft Learn, **Durable Task for AI agents**. Explains persistent state, automatic checkpoints and resuming after infrastructure failures.
- YouTube Help, **Best practices for kids & family content**. Requires age-appropriate, enriching, engaging and inspiring material; clear narratives and learning value; warns against confusing, misleading, unsafe or mass-generated content.
- YouTube Help, **Channel monetization policies**. Repetitive or mass-produced videos with little original educational, narrative or creative value may be ineligible for monetization.
- YouTube Help, **Content tab analytics tips** and **Measure key moments for audience retention**. Recommends comparing title/thumbnail promises with the opening, reviewing 30-second intros, top moments, spikes and dips.

## Decisions for REGI

1. Keep the two content lines independent: PELUC KIDS and Aula Digital con REGI.
2. Keep the existing owner authorization rules and the global €0-only constraint. No automatic provider fallback, paid credits, external publishing, purchases or third-party contact.
3. Treat each task as a record with an explicit state, success criteria, evidence, checkpoints and a clear next step.
4. Distinguish a local organizational queue from a real durable background queue. A local queue is not an autonomous worker, does not survive device loss, and does not synchronize devices.
5. Before marking a task complete, require a result and evidence appropriate to the task. For high-risk or external actions, require explicit owner approval.
6. For video production, require original value and editorial variation rather than repetitive templates. For PELUC KIDS, require age suitability, safe behavior, clear beginning-middle-end, factual accuracy and a meaningful takeaway.
7. For channel improvement, use YouTube Studio metrics: impressions/CTR, views, average view duration, first-30-second intro retention, top moments, spikes and dips. Do not invent performance data before a channel has analytics.

## Implemented in this update

The REGI preview now includes a **local task queue** in the Tasks view:
- Prepare a task for authorized review/execution.
- Pause or cancel its queue state.
- Show queue counts and each task's queue state.
- Append every queue-state change to the task's existing execution journal.

This is deliberately a manual local organizer. It does not execute tasks, run in the background, call external services, create a cloud queue or synchronize between devices.

## Next engineering stages

1. Add automated tests for task state transitions, backup/restore and malformed records.
2. Design a server-side durable queue only after confirming a genuinely free deployment/storage arrangement with no automatic billing or paid fallback.
3. Add a worker only for explicitly authorized, low-risk internal steps; use idempotency keys, bounded retries, checkpoints, cancellation and audit logs.
4. Add a human approval pause before any external action.
5. Add content-specific preflight checks and a post-publication analytics review only after the owner authorizes publishing and connects the relevant account.

## Cost and safety note

Cloudflare documents a free Workers allowance, but also documents paid usage and billing limits. A nominal free allowance is not proof that every associated feature is free or that an account cannot incur charges. Therefore this update does not enable new paid services, databases, Durable Objects, API credits or billing. The current preview remains a local-first prototype with existing integrations only.

## Verification status

- Preview JavaScript syntax checked after the task-queue change.
- Queue UI, controls and local-only disclaimer confirmed in the repository file.
- No GitHub Actions run was associated with this commit at verification time.
- No live mobile-browser test or successful Pages deployment was confirmed.
- Production root `index.html` was not changed.
