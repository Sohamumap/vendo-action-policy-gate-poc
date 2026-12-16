# Action policy gate for AI-generated automations

**An independent proof of concept for Vendo, built by Soham Umap ([Narrator Systems](https://narrator.systems)).**

> I am not affiliated with Vendo. I read your public site and launch post, worked out a problem I think you are likely to face as you grow, and built a small working answer to it. Everything here runs on made-up sample data. Nothing comes from your systems.

## What I understand you do

Vendo lets teams describe a workflow in plain language and has AI build and run the automation across their business tools.

## The problem I think you face

When an AI writes the automation, nobody reviewed each step the way an engineer would. A plain-language ask like 'clean up old deals' can turn into a delete of 340 records, and an intern's workflow can quietly write to systems they only have read access to. Teams want the speed, but an admin needs a clear rule for which generated steps run alone and which wait for a person.

## What this proof of concept does

- Classifies every generated step as read, write, external (send, pay, share) or destructive, and treats unknown actions and bulk writes over 50 records as destructive.
- Checks each step against the triggering user's own systems and highest allowed kind of action, so an automation never has more power than the person who asked for it.
- Reads a small JSON policy file an admin controls: systems that automations can never touch, and kinds of step that always need a human.
- Returns approved, paused for approval or blocked for the whole automation, with a reason on every step.

## How it works

```mermaid
flowchart TD
    U[User asks in plain language] --> G[AI generates automation steps]
    G --> C[Classify each step: read / write / external / destructive]
    C --> B{System blocked by policy?}
    B -->|yes| X[BLOCK]
    B -->|no| P{User has access to system?}
    P -->|no| X
    P -->|yes| L{Step above user's max kind?}
    L -->|yes| A[NEEDS APPROVAL]
    L -->|no| D{Kind always needs a human?}
    D -->|yes| A
    D -->|no| R[RUN]
    X --> S[Automation blocked]
    A --> S2[Automation paused]
    R --> S3[Automation approved]
```

## Architecture

```mermaid
flowchart LR
    LLM[Automation generator] --> GATE[gate.review]
    POL[(policy.json, admin-owned)] --> GATE
    PERM[(User permissions)] --> GATE
    GATE -->|run| EXEC[Executor]
    GATE -->|approve?| HUM[Human approver]
    HUM --> EXEC
```

## Run it

Needs Python 3.10 or newer. No other packages are needed except `pytest` for the tests.

```bash
python3 demo.py          # runs the end-to-end demo on the sample data
python3 -m pytest -q     # runs the tests (5 passed)
```

## Demo output

```text
Weekly lead follow-up (maya): APPROVED
   1. crm.search     read        run             read
   2. sheets.append  write       run             write
   3. gmail.send     external    run             external
Clean up old deals (maya): PAUSED FOR APPROVAL
   1. crm.list       read        run             read
   2. crm.delete     destructive needs_approval  destructive step above maya's limit (external)
Intern sync (intern): PAUSED FOR APPROVAL
   1. crm.list       read        run             read
   2. sheets.update  destructive needs_approval  destructive step above intern's limit (read)
Bonus run (maya): BLOCKED
   1. payroll.pay    external    block           payroll is blocked for automations
```

## What's in the repo

| File | What it does |
|---|---|
| `gate.py` | Step classifier, policy check and summary |
| `data/policy.json` | Example admin policy |
| `data/automations.json` | Four generated automations |
| `demo.py` | Reviews all four and prints each verdict |
| `tests/` | Tests for classification, permissions and the policy |

## What I inferred, and the limits

I inferred this from Vendo's public description of building automations from plain language. I don't know how you represent a generated workflow or permissions today; the verb table is a stand-in for whatever action metadata your connectors carry.

This is a starting point, sized to show the approach in an afternoon's read, not a finished product. In a real engagement I would build it against your actual stack, data and edge cases.

## Work with me

I'm Soham Umap, founder of [Narrator Systems](https://narrator.systems). I build practical AI agents and automation, and I'd be glad to take this further with your team, whether that means hardening this idea, building something adjacent, or a written review of where your product could improve.

- Website: [narrator.systems](https://narrator.systems)
- GitHub: [@Sohamumap](https://github.com/Sohamumap)
