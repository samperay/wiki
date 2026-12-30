# Technical interview resources

Build an interview answer around an engineering decision, the evidence behind it and the failure modes you tested.

!!! tip "How to use this section"
    Pick a technical question, answer it aloud and identify one assumption you can verify in a lab.

## Choose your next step

| I want to… | Open |
| --- | --- |
| Review private notes | [Career reflection (private)](career_transition_reflection_2026.md) |
| Explain technical work with confidence | [Communication & technical storytelling](communication.md) |
| Rehearse an SRE interview | [Senior SRE workbook with 105 questions](Sunil_Amperayani_SRE_v3.md) |
| Prepare for a technical interview | [Technical interview cheat sheet](../quick-reference/tech-interview-cheatsheet.md) |
| Review Kubernetes concepts | [Kubernetes architecture](../devops-platform/kubernetes/architecture.md) |

## Technical practice roadmap

### 1. Strengthen architecture judgment
- **Learn:** reliability, networking, Kubernetes, cloud design, and system trade-offs.
- **Integrate:** connect each concept to an existing system or automation project.
- **Operate:** deliberately introduce a failure, diagnose it, recover, and document the design decision.

### 2. Build evidence, not just certificates
For every meaningful project, capture **problem → architecture → implementation → failure test → outcome → trade-offs**. Link to code and a reproducible lab. A small, complete lab is more valuable than many unfinished tutorials.

### 3. Improve communication through technical work
Practice a three-minute explanation of a system you actually built. Describe context, the problem, your decision, and measurable impact. Use the [communication guide](communication.md) as a reusable template.

### 4. Test the design under pressure
Repeat the exercise with one dependency unavailable. Explain how the system detects the failure, limits its impact and recovers.

## Weekly reflection (copy into your notes)

- **Built or tested:**
- **Failure I investigated:**
- **Architecture trade-off I can now explain:**
- **Evidence of impact:**
- **One thing to try next week:**

!!! note "Where new material belongs"
    Keep worked examples reproducible with synthetic data. Store personal interview notes in the [private notebook](https://github.com/samperay/career-discussion).

[Explore the technical learning dashboard](../index.md)
