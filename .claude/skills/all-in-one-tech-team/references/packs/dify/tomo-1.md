# Pack dify — Dify (LangGenius) · tomo 1 de 1

Texto de terceros, sin cambios salvo el destino de los enlaces entre `.md` (ahora anclas).
Se lee solo la sección que hace falta: la tabla dice en qué línea empieza cada una.

| Sección | Línea |
|---|---|
| [difyctl](#sk-difyctl) | 16 |
| [backend-code-review](#sk-backend-code-review) | 678 |
| [dify-openspec](#sk-dify-openspec) | 733 |
| [e2e-cucumber-playwright](#sk-e2e-cucumber-playwright) | 763 |
| [frontend-data-fetching](#sk-frontend-data-fetching) | 1010 |
| [frontend-testing](#sk-frontend-testing) | 1170 |
| [how-to-write-component](#sk-how-to-write-component) | 1196 |

<a id="sk-difyctl"></a>
## ▓ dify / difyctl (sub-skill)

Grupo: —. En el repo: `skills/difyctl`.

| Parte | Línea |
|---|---|
| [SKILL.md](#sk-difyctl--skill-md) | 37 |
| [references/build-workflow/build.md](#sk-difyctl--references-build-workflow-build-md) | 83 |
| [references/build-workflow/change.md](#sk-difyctl--references-build-workflow-change-md) | 163 |
| [references/build-workflow/dsl.md](#sk-difyctl--references-build-workflow-dsl-md) | 210 |
| [references/build-workflow/handover.md](#sk-difyctl--references-build-workflow-handover-md) | 253 |
| [references/build-workflow/plan.md](#sk-difyctl--references-build-workflow-plan-md) | 306 |
| [references/build-workflow/spec.md](#sk-difyctl--references-build-workflow-spec-md) | 368 |
| [references/build-workflow.md](#sk-difyctl--references-build-workflow-md) | 436 |
| [references/mcp.md](#sk-difyctl--references-mcp-md) | 475 |
| [references/operations.md](#sk-difyctl--references-operations-md) | 505 |
| [references/plugins.md](#sk-difyctl--references-plugins-md) | 539 |
| [references/setup.md](#sk-difyctl--references-setup-md) | 583 |
| [references/workspace-skills.md](#sk-difyctl--references-workspace-skills-md) | 624 |

<a id="sk-difyctl--skill-md"></a>
### ═══ difyctl · SKILL.md ═══

---
name: difyctl
description: 'Operate a Dify server, through the dify_* MCP tools when they are available and through difyctl otherwise: find and run any operation, and build, test, publish and change Workflow and Chatflow apps. Use when the task involves Dify apps, a Dify server, the dify_find / dify_read / dify_write tools, or difyctl.'
---

# difyctl

## Pick one way in

1. When you have tools named `dify_find`, `dify_read` and `dify_write`, read [`references/mcp.md`](#sk-difyctl--references-mcp-md) first. To build or change a Workflow or Chatflow app, then read [`references/build-workflow.md`](#sk-difyctl--references-build-workflow-md). Skip the rest of this file.
2. Otherwise use difyctl and read on.
3. With both available, use difyctl: it reaches every operation and handles files on this machine.
4. Stay on one way for the whole task. Logins and job ids do not carry across.

difyctl talks to a Dify server. Business commands are not built in: the server publishes a catalog of operations, and each one is a command you discover at run time.

Always pass `--json`. Help and errors are text on a terminal and JSON in a pipe; `--json` (or `DIFY_OUTPUT=json`) forces JSON. Results and streams are always JSON.

Commands whose effect is destructive can't be undone and have no confirmation prompt. Check effect in help and confirm with the human first. Also confirm a server operation that shows no effect.

## Finding what the CLI can do

An operation id is dotted, `run.console_app.chat`, and is typed as words: `difyctl run console_app chat`. Ids come from the server and can change, so look them up instead of assuming them.

Four views under `help`, covering local commands and server operations as one tree:

1. `difyctl help --json`: the map. Start here.
2. `difyctl help <namespace> --json`: everything under one namespace (`difyctl help get`). The bare namespace, `difyctl get --json`, prints the same.
3. `difyctl help <words> --json`: search by plain words (`difyctl help upload file`), top 20 entries plus `total`. Widen the words when nothing fits.
4. `difyctl help <id> --json`: one descriptor, dotted or spaced id. For an operation: `input` (JSON Schema), `bind`, `kind`, `effect`, `examples` and `pins` (values difyctl fills in, currently `workspace_id`). `<command> --help` prints the same.

`--all` adds operations the server marks internal. `--full` on the bare `help` prints every descriptor; rarely needed.

Not logged in, or the server unreachable, gives the local commands plus one line on stderr.

## Where to read next

- Read [`references/setup.md`](#sk-difyctl--references-setup-md) to check login or log in, switching server or workspace, or running in a sandbox or CI.
- Read [`references/operations.md`](#sk-difyctl--references-operations-md) before running any operation: flags, inputs, files, results, hints, errors and exit codes.
- Read [`references/build-workflow.md`](#sk-difyctl--references-build-workflow-md) when asked to create, change, test or publish a Workflow or Chatflow app.
- Read [`references/plugins.md`](#sk-difyctl--references-plugins-md) to find tools, models and knowledge bases before building, when a plugin, model, tool or credential is missing, or when the human asks to install or remove a plugin.
- Read [`references/workspace-skills.md`](#sk-difyctl--references-workspace-skills-md) to list, read, create, change, roll back or publish a workspace skill.

<a id="sk-difyctl--references-build-workflow-build-md"></a>
### ═══ difyctl · references/build-workflow/build.md ═══

# Build phase

Start only when the human approved the plan and chose how to build. `<mode>` is `workflow` for a Workflow app and `advanced_chat` for a Chatflow app.

## Before the first slice

When you change an existing app, skip creating it and the skeleton slice. Start from the current draft.

Otherwise create the app once, and write its `app_id` into `plan.md`:

```bash
difyctl create console_app <mode> --name "<name>" --json
```

Build this one app; never make copies.

## Each slice

1. Export the draft. Keep `draft_hash`. Save `data` as `app.yml` on the first slice.

   ```bash
   difyctl export console_app dsl --app-id <app_id> --json
   ```

2. Write the slice's nodes and edges into `app.yml` from the node table. Make no new decisions. Read [dsl.md](#sk-difyctl--references-build-workflow-dsl-md).
3. Check the YAML. Fix every `error` by its `loc` and check again until `valid` is true.

   ```bash
   jq -Rs '{yaml_content: .}' difyctl/<app-slug>/app.yml |
     difyctl check console_app dsl --app-id <app_id> --input @- --json
   ```

4. Import over the draft. Always send the YAML through stdin.

   ```bash
   jq -Rs '{yaml_content: .}' difyctl/<app-slug>/app.yml |
     difyctl import console_app dsl --app-id <app_id> --mode yaml-content --draft-hash <draft_hash> --input @- --json
   ```

   - `completed`: go on. Export again before the next import; the hash changed.
   - `completed-with-warnings`: stop and read `warnings`.
   - `pending`: the DSL version differs from the server's. Show the human both versions. On a yes, run `difyctl confirm console_app dsl_import --import-id <id> --json`.
   - `dsl_invalid`: fix the issues in `details` by `loc`.
   - `draft_changed` (409, also on `confirm`): someone else edited the draft since your export. Export again, show the human the difference, and never overwrite it.
   - Any other failure: stop and show the human the message.

5. Test each new node alone. It reuses the last full run's values; override them with `--inputs`, keyed `#<node_id>.<var>#`. Give a file variable a local file with `--files '{"<variable>": "<path>"}'`.

   ```bash
   difyctl test node <mode> --app-id <app_id> --node-id <node_id> --inputs '{"#<node_id>.<var>#": "<value>"}' --json
   ```

6. Run the whole draft on the slice's acceptance cases; check each by its check type. Chatflow also takes `--query "<message>"`. Leave out `--inputs` when the start node has no variables.

   ```bash
   difyctl test console_app <mode> --app-id <app_id> --inputs '{"<var>": "<value>"}' --json
   ```

7. Review the slice against the plan, and the YAML against the node table.
8. Tick the slice in `plan.md` with its run ids. A new session resumes at the first unticked slice.

## When something fails

Find the node that failed and what it received:

```bash
difyctl get run node --app-id <app_id> --run-id <run_id> --json
```

A fix that changes the plan or spec follows the next section.

## Changes to the plan or spec

Never build a change first and report it later; ask as the rules in `build-workflow.md` say. On a yes, update the plan (and the spec, if it changes), then the YAML. Log it under "Changes during build" with when the human approved it.

The build phase never publishes.

<a id="sk-difyctl--references-build-workflow-change-md"></a>
### ═══ difyctl · references/build-workflow/change.md ═══

# Change an existing app

Use this path when the app already exists. It reuses the four phases.

1. Find the app and confirm with the human that it is the right one:

   ```bash
   difyctl get console_app --name <name> --json
   ```

   If the app is missing, its Service API may be off (see Limits in `build-workflow.md`). Ask the human for its id.

2. Export first.
   - List the versions. Note the `id` of the row with `current: true`: that is the live version.
   - Export that version and save it as `difyctl/<app-slug>/live.yml`. This is the live baseline.
   - Export the draft separately and keep its `draft_hash`. An export without `--workflow-id` returns the draft, not the live version.

   ```bash
   difyctl get console_app version --app-id <app_id> --json
   difyctl export console_app dsl --app-id <app_id> --workflow-id <version_id> --json | jq -r .data > difyctl/<app-slug>/live.yml
   difyctl export console_app dsl --app-id <app_id> --json
   ```

   If the draft differs from the live version, show the human the difference. Ask which one to start from. If the human picks live, import `live.yml` over the draft with the draft's `draft_hash`. Check the result as in [build.md](#sk-difyctl--references-build-workflow-build-md).

   ```bash
   jq -Rs '{yaml_content: .}' difyctl/<app-slug>/live.yml |
     difyctl import console_app dsl --app-id <app_id> --mode yaml-content --draft-hash <draft_hash> --input @- --json
   ```

   Publishing replaces the live version, so that version id is the one to go back to. To go back, copy it into the draft, then publish:

   ```bash
   difyctl restore console_app version --app-id <app_id> --version-id <version_id> --json
   difyctl publish console_app --app-id <app_id> --json
   ```

   If restore fails, export the draft for a fresh `draft_hash`, import `live.yml` over the draft instead, then publish.

3. If `difyctl/<app-slug>/` has no `spec.md`, the app was built elsewhere. Rebuild a baseline spec from the export: the graph, the requirements you can infer, the inputs and outputs. The human confirms it.
4. Write the change as a "Change" section in the spec: new, changed and removed requirements and cases. Existing cases become regression cases.
5. Plan only the nodes that change, in slices as usual. After you edit the export, run `difyctl check console_app dsl` on it before every import, as in [build.md](#sk-difyctl--references-build-workflow-build-md).
6. At the end, run every old case again. Then hand over as usual.

<a id="sk-difyctl--references-build-workflow-dsl-md"></a>
### ═══ difyctl · references/build-workflow/dsl.md ═══

# App DSL

Start from an export of the app's draft. A new Workflow app's export is empty. A new Chatflow's is `start` → `llm` (no model, so `resource_unavailable`) → `answer` (`{{#llm.text#}}`). Keep the export's `version`, `kind`, `features`, `environment_variables` and `conversation_variables`.

## Where things go

- `app.mode` is `workflow` for a Workflow app and `advanced-chat` for a Chatflow app.
- `workflow.graph.nodes[]`: `{id, type: custom, data: {type, title, version, ...}, position: {x, y}}`. The rest of `data`, and `version`, come from `difyctl describe node_type --node-type <type>`.
- `workflow.graph.edges[]`: `{id, source, target, sourceHandle, targetHandle: target}`. `sourceHandle` is `source`, except on branch nodes:
  - if-else: each case's `case_id`, plus `false` for else;
  - question classifier: each class's `id`;
  - human input: each `user_actions` id, plus `__timeout`;
  - `error_strategy: fail-branch` adds a `fail-branch` handle for failure. Success still leaves by the node's usual handles: `source`, or the branch handles above.
- Give every branch an edge, including `false` and `__timeout`.
- End node output names must be unique across all End nodes.
- A node id is any unique string. Never change the id of an existing node.
- Read another node's output as `{{#<node_id>.<var>#}}` in text, and `[<node_id>, <var>]` in a `value_selector`.
- An LLM node's `model` is the `node_model` of a row from `difyctl get model --model-type llm`, as the plan names it.
- A knowledge-retrieval node starts from a row's `node_data` in `difyctl get knowledge_base`.
- Never put secret values in the DSL.
- Don't use `datasource` or `knowledge-index` nodes. They belong to knowledge pipelines.
- An import over an existing app copies the YAML's `app.name`, description and icon onto the app.
- Import fills empty containers, such as Start `variables` and tool parameter maps. It never fills in a model, classes or a prompt.

## Tool node

- Start from the tool's `node_data` in `difyctl get tool`. Put it in the node's `data` as it is.
- Keep `tool_node_version: "2"`. Every value in `tool_parameters` and `tool_configurations` stays `{type, value}`.
- Fill every `null` value: `{type: constant, value: …}`, `{type: mixed, value: "{{#node_id.var#}}"}`, or `{type: variable, value: [node_id, var]}`.
- Leave out `credential_id`; the workspace's default credential is used.

## The check

`difyctl check console_app dsl` and the import run the same check. Each issue has a `code`, a `severity`, a `node_id`, a `loc` that points to the field, and a `message`.

- An `error` stops the import. Fix it by its `loc`.
- A `warning` does not stop the import, but the release check fails on it. Fix it, or report it to the human:
  - `resource_unavailable`: a model, tool or plugin the workspace lacks. Runs fail on it.
  - `branch_unconnected`: a branch with no edge. A run that takes it stops there.

<a id="sk-difyctl--references-build-workflow-handover-md"></a>
### ═══ difyctl · references/build-workflow/handover.md ═══

# Hand-over phase

Start when every slice in `plan.md` is ticked. `<mode>` is `workflow` or `advanced_chat`.

1. Run every acceptance case in the spec on the draft. Report pass or fail per requirement and per case, with your reasoning for each `judged` case.
2. Check the release, after the acceptance run so `tested` covers the current draft:

   ```bash
   difyctl check console_app release --app-id <app_id> --json
   ```

   Fix every item in `issues`. If `tested` fails, run the draft again. Go on only when `ready` is true.

3. Stop at the human gate. Show in plain words: the `changes` against the published version, the `checks`, the acceptance results, the "Changes during build" list, and anything still open.
4. On a yes, publish. Show any `warning` in the result. Then confirm the row whose `id` is the result's `version_id` shows `current: true`:

   ```bash
   difyctl publish console_app --app-id <app_id> --json
   difyctl get console_app version --app-id <app_id> --json
   ```

5. Settle access. A new app starts with the web app and the Service API on. Ask the human about each one. `--enabled=false` turns a setting off.
   - Web app. When it stays on, give the human the `url` from the result.

     ```bash
     difyctl set webapp <mode> --app-id <app_id> --enabled --json
     ```

   - Service API (needs an admin). Warn the human first what turning it off costs (see Limits in `build-workflow.md`), and note the app id. If the human wants it off, record that and turn it off after the smoke test in step 6: `difyctl run` fails with `service_api_disabled` while it is off.

     ```bash
     difyctl set service_api --app-id <app_id> --enabled --json
     ```

   - Who may open the web app (Enterprise): `public`, `private_all` or `sso_verified`. Picking members or groups (`private`) is done in the Dify console. `difyctl run` obeys this too, so the logged-in account must be allowed for the smoke test. `public` exits 4 with `webapp_public_access_disabled` when the server disables public web apps; offer the human `private_all` or `sso_verified`.

     ```bash
     difyctl set webapp_access --app-id <app_id> --access-mode <access_mode> --json
     ```

6. Smoke test the live app with one acceptance case. Chatflow also takes `--query "<message>"`.

   ```bash
   difyctl run console_app <mode> --app-id <app_id> --inputs '{"<var>": "<value>"}' --json
   ```

   Then, if the human chose to turn the Service API off in step 5, turn it off now with `--enabled=false`.

7. Close. Mark `plan.md` as published with the `version_id`, the date and the url. Give the human a short summary that lists every change from the spec and plan, and when the human approved it.

<a id="sk-difyctl--references-build-workflow-plan-md"></a>
### ═══ difyctl · references/build-workflow/plan.md ═══

# Plan phase

Start only when the human has approved `spec.md`. The plan phase ends when the human approves `difyctl/<app-slug>/plan.md` and chooses how to build.

## How to plan

1. Turn each spec step into nodes. Use only node types `difyctl get node_type` lists. Read each type's schema, defaults and `version` with `difyctl describe node_type --node-type <type>`.
2. Settle every config in full, so the build only changes format:
   - LLM: model, prompt text and outputs.
   - If-else: conditions, and where each branch goes.
   - Tool: the row from `difyctl get tool --provider <id>`, and a value for every parameter. Never guess one.
   - Human input: the form, the actions, the timeout, and where each action and `__timeout` goes.
   - Code: the code itself.
   - Variable references, written as `{{#node_id.var#}}`.
3. Draw the node-level Mermaid graph with real node ids, every edge, and a label on every branch.
4. Cut the build into slices. Each slice is small and connected, and imports and runs on its own. Slice 1 is the skeleton: start → end (Chatflow: start → answer; set the starter `llm` node's model or remove it and rewrite `answer`) with the final inputs and outputs.
5. Map the tests: a `difyctl test node <mode>` call with inputs for each new node, and a full draft run (`difyctl test console_app <mode>`) at the end of each slice on the cases it can pass. `<mode>` is `workflow` or `advanced_chat`.
6. Check coverage. Every requirement maps to a node and a test. Every resource is confirmed, and each chosen plugin is installed and configured. An open resource blocks approval.
7. Ask the human to review the plan, and to choose how to build:
   - you build it alone; or
   - one fresh subagent per slice, one after another, given the slice text, the file paths and the `app_id`. A reviewer subagent checks each slice. Never run two on one app at once: their imports collide on the draft hash.

## Template

Copy this into `plan.md` and fill it in.

````markdown
# <App name>: plan

App: <name>. Mode: <workflow or advanced_chat>. `app_id`: <filled in at build>. Spec: spec.md.

## Node graph

```mermaid
flowchart LR
  start --> classify
  classify -- order --> order_llm --> answer
  classify -- other --> answer
```

## Node table

| Id        | Type | Version | Title       | Config                                               | Inputs used       | Outputs | Covers |
| --------- | ---- | ------- | ----------- | ---------------------------------------------------- | ----------------- | ------- | ------ |
| order_llm | llm  | 1       | Order reply | model: <provider>/<model>; system prompt: "<prompt>" | `{{#sys.query#}}` | text    | R1     |

## Slices

- [ ] Slice 2: add `classify`, `order_llm`. Covers R1. Node tests: `order_llm` with query "Où est ma commande ?". Full run: A1. Runs: <run ids>

## Test map

- A1: `test console_app advanced_chat`, query "Où est ma commande ?", judged.

## Changes during build

- <what changed>: <why>. Cost if wrong: <cost>. Approved: <when>.
````

<a id="sk-difyctl--references-build-workflow-spec-md"></a>
### ═══ difyctl · references/build-workflow/spec.md ═══

# Spec phase

The spec phase ends when the human approves `difyctl/<app-slug>/spec.md`. Don't plan before that.

## How to run the spec talk

1. Start from intent: what the app is for, who uses it, what a good result looks like. Ask one question at a time, with choices where you can.
2. Choose the mode early and say why. Workflow: one run, inputs to outputs. Chatflow: a conversation with memory.
3. As you talk, keep two things:
   - **Requirements.** Each condition or feature the human states becomes `R<n>`, in their words, typed `feature` (something the app does), `rule` (a condition or limit) or `failure` (what happens when something goes wrong).
   - **Process graph.** A Mermaid graph of business steps, not nodes.
4. Walk 3 to 6 realistic cases through the graph with the human. Include edge cases: empty input, a tool failing, an answer too long.
5. Collect resources: models, tools and plugins, knowledge bases, credentials.
   - For each step that calls an outside service or needs a model, search first: `difyctl get tool --query <service>`, `difyctl get model --model-type llm`, `difyctl get knowledge_base --query <words>`, then `difyctl get marketplace plugin --query <service>`.
   - Show the human a short list per step, ranked by the tool rule in `build-workflow.md`: name, brief, publisher type, install count, installed and configured or not.
   - If the best option needs something from the human (an API key, an install, a knowledge base to upload), ask for it.
   - Record the human's choice and the options shown. Write an unknown item as open; never guess a name.
6. Before you ask for approval, read the requirements back and ask "anything missing?". Each requirement needs a graph step and at least one acceptance case. Raise any gap with the human.
7. Write the spec, check it against itself, and ask the human to review it.

Acceptance check types: `exact` (the output must match), `contains` (given text or a pattern), `judged` (you grade against the case's rubric and show your reasoning).

## Template

Copy this into `spec.md` and fill it in.

````markdown
# <App name>: spec

## Goal

<What it does, for whom, what success looks like.>

## Mode

<Workflow or Chatflow>, because <why>.

## Requirements

- R1 (feature): Reply in the language the customer wrote in. Step: Answer.

## Inputs and outputs

- <name>: <type>, <required or optional>, e.g. <example>.

## Process

```mermaid
flowchart LR
  A[Read the question] --> B[Find the answer] --> C[Reply]
```

## Acceptance cases

- A1: Customer asks in French. Inputs: query "Où est ma commande ?". Expected: French, gives the status. Check: judged, French and under 80 words. Covers R1.

## Resources

- <need>: <choice>. Shown: <options>. <confirmed or open>, provided by <who>.

## Out of scope and open questions

- <item>
````

<a id="sk-difyctl--references-build-workflow-md"></a>
### ═══ difyctl · references/build-workflow.md ═══

# Build a Workflow or Chatflow app

Four phases. Each ends with a gate; never skip one, even for a small app.

1. **Spec**: agree what the app must do. Gate: the human approves `spec.md`.
2. **Plan**: decide every node and config. Gate: the human approves `plan.md` and chooses how to build.
3. **Build**: create the app and build it slice by slice. Gate: each slice passes its tests and review.
4. **Hand over**: final checks, then publish and open access. Gate: the human says yes to going live.

## Rules

- Keep the working files in `difyctl/<app-slug>/` in the current folder: `spec.md`, `plan.md`, `app.yml`, and `live.yml` when changing an existing app.
- Requirement ids (`R1`, `R2`, …) from the spec run through the plan, the build and the final report.
- One writer per draft at a time.
- Nothing goes live without the human's yes.
- **Report problems; never work around them.** When something blocks the agreed design, stop and tell the human what you found and the options. Examples: a tool that isn't configured, a missing credential or plugin, a requirement a node can't meet, a check you can't pass. Never swap in a substitute on your own: an HTTP Request or Code node in place of a tool, prompt text in place of a knowledge base, a dropped or weakened requirement.
- **Every change from the approved spec or plan needs the human's yes before you build it.** List each one: what changes, why, and what it costs. "Use defaults" or "go" approves only the options you already showed with your recommendation. It never approves a substitute you didn't show.
- **Prefer an existing tool; the human picks.** For each outside service or model, rank the options: an installed and configured tool, then an official or partner plugin, then a workflow tool. HTTP Request or Code comes last. A missing key is not a reason to pick HTTP Request or Code: ask the human for it.

## Read next

- [`build-workflow/change.md`](#sk-difyctl--references-build-workflow-change-md): read first when the app already exists.
- [`build-workflow/spec.md`](#sk-difyctl--references-build-workflow-spec-md): read in the spec phase.
- [`build-workflow/plan.md`](#sk-difyctl--references-build-workflow-plan-md): read in the plan phase.
- [`build-workflow/build.md`](#sk-difyctl--references-build-workflow-build-md): read in the build phase.
- [`build-workflow/handover.md`](#sk-difyctl--references-build-workflow-handover-md): read when the build is done.
- [`build-workflow/dsl.md`](#sk-difyctl--references-build-workflow-dsl-md): read when writing or reading app YAML.
- Read [`plugins.md`](#sk-difyctl--references-plugins-md) in the spec phase to find tools, models and knowledge bases, and when a plugin, model, tool or credential is missing.

## Limits

- A draft run paused on a human-input node can't be resumed over difyctl.
- Trigger-started workflows (webhook, schedule, plugin) can't be run once published; test the draft instead. The test `inputs` stand in for the event: for a webhook, `{"webhook_data": {"headers": {...}, "query_params": {...}, "body": {...}}}`; for a plugin trigger, the event's fields; a schedule trigger needs none.
- Loop and iteration nodes can't be tested alone; use a full draft run.
- With an app's Service API off, difyctl can't find, describe, export (exit 4), test, run or publish it; only import works. An admin turns it on with `difyctl set service_api --app-id <app_id> --enabled`.

<a id="sk-difyctl--references-mcp-md"></a>
### ═══ difyctl · references/mcp.md ═══

# Dify through MCP tools

Read this when the tools `dify_find`, `dify_read`, `dify_write` and `dify_destructive` are available.

The server sent its usage rules when the tools connected, in its instructions and in each tool's description. Follow them. They match the server's version, so this page does not repeat them.

The fifth tool, `dify_skill`, returns this skill. You already have it, so you do not need to call it.

## What this page adds

- **Login.** The host holds the token. You cannot log in, log out or switch server. When the server refuses the login, the host reports the Dify connection as unauthorized instead of returning a tool result. Ask the human to reconnect Dify in the host with a new token.
- **Reach.** An operation that `dify_find` does not list is not available to this login. A personal token acts as its owner, within the workspaces and apps chosen for it. Find apps with `get.console_app`: it needs no workspace and lists every app the login may use. The workspace list shows the login's workspaces and may be empty; app operations still work. Workspace access is needed for plugins, model providers and tool credentials; see Plugin providers for what these tools cannot do there. A workspace token can list and run apps, and cannot answer a human-input pause. When the task needs more, ask the human to reconnect with a personal access token.
- **Plugin providers.** A plugin's provider or plugin id holds `/` (such as `langgenius/openai/openai`), and these tools refuse a `/` in a value that goes into the path: the call fails with "the input is not usable" and nothing runs. So every `model_provider` and `model` operation that takes `provider`, `describe.tool_provider`, the `tool_provider` credential operations, and `delete.plugin` do not work for plugins. Installing plugins works. Ask the human to set up the credentials, change model settings, or remove the plugin in Dify; never ask for the credential values in the chat.
- **Hints.** A hint this login cannot call is removed from the result. When a paused run has no form hint, call `wait.job` once more. If it is still paused with no form hint, this login cannot answer the form: tell the human what the note says.
- **Errors.** `forbidden` (its message may say `personal_access_token_not_supported`): this login may not do that; tell the human and do not retry. `private_app_access_denied`: the app's web access is private and leaves this login out. The hint names the operation that changes it: ask the human whether to let this login in, then call it. A draft test needs no web access. `too_many_requests`: wait the seconds in the "Retry after" line, or a minute when there is none. `job_not_found`: the job expired (after a day by default), or belongs to another login; run again. A result above the server's limit (40,000 characters by default) comes back cut, followed by a note. The operation ran: do not call it again to get the rest, which a repeat will not return. Narrow the request with `limit`, a filter, or a more specific operation.
- **Runs.** Run or test an app with the operation `dify_find` shows for it. It answers a job, which may come back before the run ends. Keep calling `wait.job` until the status is `succeeded`, `failed` or `stopped`, or `paused` (see Hints). One call waits at most 10 seconds, its default. Do not call the run again: that runs the app twice. A run with the same `idempotency_key` returns the same job, also when it failed (for example as not confirmed): to run again, use a new key. Chat, agent and completion apps cannot be run over MCP yet, and their run operations are not listed. Tell the human to run them with difyctl or in Dify.
- **Files.** Local files go beside the call. Call `prepare.upload`, run the returned command for your shell, then put the returned id in the operation's file field; for an app's file variable that is `"files": {"<variable name>": "<id>"}` on the run or test operation. `prepare.upload` also answers in `app_file_max_bytes` the largest file an app takes by type: check the file's size before sending. For a folder, pass `"folder": true`: the command zips the folder's contents and sends the zip. A file result comes back as `{"file": {"id", "download_url"}}`: pass the id to another operation, or save it at once with `curl -fsSL -o <name> "<download_url>"`. Keep the id, not the link; the link lasts minutes. A URL in `inputs` still works.

## Build

The build pages write difyctl commands. Over these tools, each command is one operation:

- A command's words are the operation's id and its flags are the input: `difyctl get console_app version --app-id <app_id>` is operation `get.console_app.version` with input `{"app_id": "<app_id>"}`. Call it with the tool `dify_find` names for it.
- Pass `workspace_id` wherever an operation takes it. difyctl fills it in for you; these tools do not.
- A local path becomes an upload id: send the file with `prepare.upload` first (see Files). An app's file variable goes under `files`, not `inputs`.
- Runs and tests have the same names on both sides: `difyctl test console_app workflow` is `test.console_app.workflow`. Each answers a job (see Runs).

<a id="sk-difyctl--references-operations-md"></a>
### ═══ difyctl · references/operations.md ═══

# Running operations

`difyctl run console_app workflow --app-id <id> --inputs '{"a":1}'`. Each top-level field of `input` is a flag, dashes for underscores. Scalars take a value; objects, maps and lists of objects take a JSON literal or `@file.json`; lists of scalars repeat the flag. Fields named `input`, `stream`, `only`, `output`, `verbose`, `json` or `help` have no flag; pass them through `--input`.

`--input '{"a":1}'`, `--input @file.json` or `--input @-` (stdin) sends the whole body; field flags merge over it. A dotted id is a command with the dots as spaces: `run.console_app.workflow` is `difyctl run console_app workflow`.

Run an app with the op for its mode: `run console_app workflow`, `run console_app chat`, `run console_app advanced_chat`, `run console_app completion`. First `difyctl describe console_app --app-id <id> --json` and read `input_schema`; that is the shape of `inputs`. Local files go under `files`, keyed by the app's file variable name (`{"files":{"doc":"./r.pdf"}}` or a list of paths); files for the run itself under `attachments`; URLs straight into `inputs`.

## difyctl-only flags

`--stream` prints each event of a streaming op as one JSON line instead of folding them. `--only <event>` filters streamed events (repeatable). `--output <path>` saves a file-kind response; the default is the current directory under the server's filename, or `<op-id>.<ext>`. The default never replaces an existing file: it exits 2, and you pass `--output` to choose the path (an `--output` path is replaced). `--verbose` adds the raw server response to errors. A flag the operation's kind does not support exits 2.

## Reading results

Streaming ops fold to `{status, text, outputs?, total_tokens?, message_id?, conversation_id?, run_id?, error?, hints}`. `text.answer` is the reply; `text.by_source` appears only while `status` is `incomplete`. `status` is `ended`, `failed` (exit 1), `suspended` (a form is waiting; follow `hints`) or `incomplete` (stream broke early; exit 0, so check `status`). Any response may carry `hints: [{summary, op, input, form?}]`, the server's next steps: next page, confirm step, reply op, form submit. Errors can carry them too, at `error.server.hints`. Fill any `null` in `input` and pass it back with `difyctl <op, dots as spaces> --input '<input>'`.

After `submit.run.form`, run its `get.run.event` hint to follow the run; repeat if it suspends again.

To stop a run that is running or waiting on a form, use its `run_id` from the folded result.

Workflow and advanced-chat runs stop with `difyctl stop run --app-id <app_id> --run-id <run_id>`.
Chat, agent-chat and completion replies stop with `difyctl stop task --app-id <app_id> --task-id <task_id>`, with `task_id` from the stream's events.

## Errors and exit codes

Stderr envelope: `{"error":{"code","message","hint"?,"details"?,"schema"?,"http_status"?,"server"?}}`. `code` is difyctl's (`server_error` for server rejections); the server's code is `error.server.code` (e.g. `dsl_invalid`). `details`: `[{loc,msg}]`.

Exit: 2 bad input caught locally (incl. near-miss command); 1 server rejection or other failure; 4 not logged in (incl. unknown word while logged out), 401, 403 (a domain `error.server.code` such as `webapp_public_access_disabled`, `service_api_disabled` or `plugin_install_forbidden` is not a login problem: read the code and its hint); 6 catalog unavailable or `unknown_op`; 7 rate limited.

PowerShell: use `--input @file.json`, and `$env:VAR='v'; difyctl ...`.

<a id="sk-difyctl--references-plugins-md"></a>
### ═══ difyctl · references/plugins.md ═══

# Plugins, models and credentials

## Find tools, models and knowledge bases

1. `difyctl get tool --query <service>` lists tools the workspace can use: built-in and plugin tools, workflows published as tools, API tools and MCP tools. Each row has `configured` and a ready `node_data`.
2. `difyctl get model --model-type llm` lists models across providers (`--provider <id>` for one). Use one whose `status` is `active`. Paste the row's `node_model` as the LLM node's `model` block; don't build it by hand.
3. For knowledge bases: `difyctl get knowledge_base --query <words>`. A knowledge-retrieval node needs a row's `node_data`.
4. Nothing fits: `difyctl get marketplace plugin --query <service> --category tool` (or `--category model`).
5. When building an app, rank the options by the tool rule in [build-workflow.md](#sk-difyctl--references-build-workflow-md).

## Missing plugins after an import

1. `difyctl check console_app dependency --app-id <app_id>` lists what the app needs and lacks. Its hint is a ready `install.plugin` call with every missing marketplace plugin.
2. Plugins from GitHub or a package file can't be installed with difyctl. Tell the human to install them in the console.

## Find and install

1. `difyctl get marketplace plugin --query <words>` searches the marketplace. Each hit has `identifier` (the versioned id to install) and `installed`.
2. Confirm with the human before installing. Then `difyctl install plugin --identifiers <identifier>`.
3. Install finishes in the background. Run the `describe.plugin.task` hint until `status` is `success` or `failed`. On `failed`, show the human each plugin's `message`. If `all_installed` is true there is no task; follow the provider hint.
4. On success the hint names the provider to set up: `describe.model_provider` or `describe.tool_provider`.

`get.plugin` lists installed plugins; `provides` gives their provider ids.

## Credentials

Over MCP tools these steps fail for a plugin's provider: see Plugin providers in [`mcp.md`](#sk-difyctl--references-mcp-md).

1. `difyctl describe model_provider --provider <id>` (or `describe tool_provider`) shows `credential_form` and the saved `credentials` (names only).
2. Ask the human for each form value. Never invent one, never print it, never write it into the working folder.
3. Pass the values on stdin: `difyctl create model_provider credential --provider <id> --credentials @-` (for tools, `difyctl create tool_provider credential --provider <id> --credentials @-`), then write the JSON object to stdin.
4. Rejected (model 422, tool 400): nothing saved; show the message, ask again.
5. Model providers only: if a credential is already active, the hint offers `set` to replace it. `active: false` with no hint means the model has saved credentials but none in use: ask the human to pick one in the console.
6. A tool provider whose `credential_types` lacks `api-key` uses OAuth. Ask the human to authorize it in the console.

Self-hosted or OpenAI-compatible models: `create model credential` with `--provider <id>`, `--model`, `--model-type` and `--credentials @-`.

## Remove

Only when the human asks: `delete.plugin`. Removing a plugin breaks apps that use it; say so first. Uninstalling also deletes the plugin's saved credentials.

<a id="sk-difyctl--references-setup-md"></a>
### ═══ difyctl · references/setup.md ═══

# Login and environment

## Log in

`login` uses the device flow: it prints a URL and a code, the human approves in a browser, and difyctl stores a token. One login at a time. A new login replaces the old one, and it replaces the code the human is looking at.

**Check first.** Run `difyctl login --resume`. If it prints an `email`, you are logged in: skip login. If it fails with `not_logged_in`, log in.

**Server.** Always pass `--server <url>`; `login` fails with `usage_missing_arg` without it. If the human has not named a server, ask which one. Never guess one.

Log in only this way:

1. `difyctl login --server <url> --no-browser --no-wait`. It saves a pending login and prints `verification_uri`, `user_code` and `expires_in` (seconds), then exits.
2. Give the human the URL and the code. Ask them to reply when they have approved. Then end your turn. Do not poll, do not sleep, and do not start a background job.
3. When the human replies, run `difyctl login --resume` once. If it prints the account `email`, you are logged in. If it prints `status: pending`, tell the human it is not approved yet and end your turn again.
4. If the code expires or the human denies it, `--resume` fails. Start again from step 1.

Never run `login` without `--no-wait`. It blocks until the human approves.

A script that already has a token skips login: set `DIFY_SERVER` and `DIFY_TOKEN`. (v1's `DIFY_HOST` is not read.)

`--no-browser` prints the URL instead of opening one; always pass it as an agent. `--insecure` skips TLS verification and allows `http://` (local dev only).

## Sandboxes and machines without a keyring

The token goes to the OS keyring by default. On Linux without a DBus session, difyctl uses a file instead, because the keyring there is lost when the session ends. In a sandbox, a container or a headless VM, the keyring can still be lost between sessions. There:

- Add `--no-keyring` to `login`, so the token goes to a file. Pass it on the `--no-wait` call; `--resume` remembers it.
- Leave `DIFY_CONFIG_DIR` unset unless the default folder is lost between sessions (macOS `~/.config/difyctl`, Linux `${XDG_CONFIG_HOME:-~/.config}/difyctl`, Windows `%APPDATA%\difyctl`). If you set it, put it on every command (`DIFY_CONFIG_DIR=<dir> difyctl ...`): an `export` does not carry over when each command runs in a new shell. The pending login from `--no-wait` lives there too, so `--resume` needs the same value. A `not_logged_in` error names the folder it checked.

## Workspace

`difyctl get workspace` lists your workspaces. `difyctl use workspace <id>` pins one on this device; later commands fill `workspace_id` from it. The pin is difyctl's own: it does not change the workspace open in the web console. `difyctl describe workspace` with no id shows the pinned workspace. `DIFY_WORKSPACE_ID` overrides the pin for one call.

## Files

`DIFY_CONFIG_DIR` holds login, tokens and catalog. `DIFY_CACHE_DIR` is unused.

<a id="sk-difyctl--references-workspace-skills-md"></a>
### ═══ difyctl · references/workspace-skills.md ═══

# Workspace skills

A workspace skill is a folder with a `SKILL.md` at its root, plus any files it uses. Skills have a draft and published versions. Import writes the draft. Agents use only what is published.

## Find a skill

1. `difyctl get skill` lists the skills in the workspace.
2. `difyctl describe skill --skill-id <skill_id>` shows one skill. Keep its `draft_hash`. `latest_version` is null while the skill has never been published.
3. `difyctl get skill version --skill-id <skill_id>` lists the published versions.

## Create a skill

1. Put the skill in a folder with `SKILL.md` at its root. `name` and `description` in its frontmatter are required.
2. `difyctl import skill --files <dir>`
3. `difyctl publish skill --skill-id <skill_id>`. Import never publishes. Use the `skill_id` from the import result.

A name already taken gives 409 `skill_name_conflict`. Its hint is an import with `--skill-id` set to the skill that has the name. Use it only if the human wants to replace that skill. If another import took the name a moment earlier, the server does not know that skill's id, so the hint is `difyctl get skill --keyword <name>` instead. Take the id from that list.

## Change a skill

1. `difyctl describe skill --skill-id <skill_id>` and keep `draft_hash`.
2. `difyctl export skill --skill-id <skill_id> --output <name>.zip` saves the draft as a zip.
3. Unzip into a new, empty folder: `unzip -q <name>.zip -d <dir>`, or `python3 -m zipfile -e <name>.zip <dir>`, or on Windows `tar -xf <name>.zip -C <dir>`.
4. Edit the files in the folder.
5. `difyctl import skill --files <dir> --skill-id <skill_id> --draft-hash <draft_hash>`
6. `difyctl publish skill --skill-id <skill_id>`

Leaving out `--draft-hash` on an overwrite skips the conflict check, so the import replaces whatever the draft holds now.

The folder replaces the whole draft. A file you leave out of the folder is deleted from the draft.

If step 5 gives 409, someone changed or published the skill since you took the hash. Run steps 1 to 4 again and redo your edits on the new export.

## Read what is live

Export the published version, not the draft: `difyctl export skill --skill-id <skill_id> --version-id <version_id>`. Take `<version_id>` from `latest_version.id` in the `describe skill` result.

## Roll back

1. Pick the version with `difyctl get skill version --skill-id <skill_id>`.
2. Export it with `--version-id`, unzip it, and import the folder with `--skill-id` and the current `--draft-hash`.
3. Publish.

## Rules

- `name` in `SKILL.md` must equal the name of the skill you overwrite. A different name gives 400.
- Import takes a folder, never a zip.
- `.DS_Store`, `Thumbs.db`, `desktop.ini` and `__MACOSX` entries are dropped.
- `draft_hash` has one-second resolution. Two edits in the same second are not told apart.
- A folder over the server's file count or size limit gives 413 and the message names the limit. Don't assume the numbers; trim the folder to fit what the message says.

<a id="sk-backend-code-review"></a>
## ▓ dify / backend-code-review (sub-skill)

Grupo: para desarrollar el propio Dify. En el repo: `.agents/skills/backend-code-review`.

| Parte | Línea |
|---|---|
| [SKILL.md](#sk-backend-code-review--skill-md) | 687 |

<a id="sk-backend-code-review--skill-md"></a>
### ═══ backend-code-review · SKILL.md ═══

---
name: backend-code-review
description: Use only when the user explicitly requests a review or audit of backend code under `api/`. Supports pending-change, file-focused, and pasted-diff reviews. Do not use for implementation-only requests, diagnosis without review intent, frontend code, or backend code outside `api/`.
---

# Backend Code Review

Review the requested scope for concrete, reproducible defects. The nearest `AGENTS.md` owns package facts and commands; this skill owns the review workflow and routes to the shared backend guides in `docs/`.

## Evidence First

1. Establish the requested review scope and inspect the relevant diff or files.
2. Read the changed lines, their behavior owner, nearby tests, and local docstrings or comments that define contracts.
3. Trace callers, persistence boundaries, authorization, generated schemas, or external I/O only when they decide correctness.
4. Report only findings tied to an observable failure, violated contract, security boundary, data integrity risk, or demonstrated maintenance problem.

## Rule Routing

Read only the guidance matched by the diff:

- Models or migrations: [Database schema][db-schema]
- Controllers, application services, ports, adapters, the composition root, import-boundary contracts, libraries, or model behavior: [Backend architecture][architecture]
- Controller API request, query, and response schemas or OpenAPI/Zod contracts: [API schema guide][api-schema]
- Table access outside a repository that implements a consumer-owned port: [Repositories][repositories]
- SQLAlchemy sessions, queries, transactions, CRUD, concurrency, or raw SQL: [SQLAlchemy][sqlalchemy]

When no guide applies, review correctness, security, behavior changes, and test evidence directly. Check current official documentation only when local code and contracts do not settle framework or library behavior.

## Severity And Output

- **P0**: security or privacy exposure, data loss, or a production-wide outage.
- **P1**: user-visible regression, broken authorization or tenant isolation, invalid public contract, or failed primary workflow.
- **P2**: concrete correctness, performance, maintainability, or test defect likely to cause incorrect behavior.
- **P3**: minor actionable cleanup; omit unless the user explicitly requested a thorough audit (automated GitHub PR reviews follow `.github/instructions/code-review.instructions.md`, which uses the RADAR summary block and omits `P3`).

Lead with findings ordered by severity. Include a tight file and line reference, the failing contract or reproduction path, impact, and a concrete fix direction. If there are no findings, say `No issues found.` and state any material verification gap. Do not add praise sections, speculative risks, or an unsolicited offer to implement fixes.

[architecture]: ../../../docs/BACKEND_ARCHITECTURE.md
[api-schema]: ../../../api/controllers/API_SCHEMA_GUIDE.md
[db-schema]: ../../../docs/BACKEND_DATABASE_SCHEMA.md
[repositories]: ../../../docs/BACKEND_REPOSITORIES.md
[sqlalchemy]: ../../../docs/BACKEND_SQLALCHEMY.md

<a id="sk-dify-openspec"></a>
## ▓ dify / dify-openspec (sub-skill)

Grupo: para desarrollar el propio Dify. En el repo: `.agents/skills/dify-openspec`.

| Parte | Línea |
|---|---|
| [SKILL.md](#sk-dify-openspec--skill-md) | 742 |

<a id="sk-dify-openspec--skill-md"></a>
### ═══ dify-openspec · SKILL.md ═══

---
name: dify-openspec
description: Use when proposing, implementing, or verifying observable behavior changes in Dify capabilities covered by OpenSpec, or when editing OpenSpec artifacts. Do not require an OpenSpec change for implementation-only refactors.
---

# Dify OpenSpec

- Follow `openspec/config.yaml` and the nearest `AGENTS.md`. Use English for artifacts. Read the relevant canonical requirements in `openspec/specs/` before planning.
- Record proposed behavior changes in `openspec/changes/<id>/`; use `openspec new change <id>`, `openspec status --change <id>`, and `openspec instructions <artifact> --change <id>` to follow the repository's configured workflow. Use upstream OpenSpec skills when available; this repository guide also works without globally installed skills.
- Specify **component behavior**, not implementation details: describe observable inputs, outputs, state transitions, invariants, defaults, limits, failures, and compatibility rules—not URLs, route paths, HTTP verbs/status codes, class/function/table/queue names, storage backends, or internal timing/batching constants. Only specs whose explicit purpose is a caller-facing wire or CLI protocol (such as `openapi-*` or `cli-*`) document concrete transport interfaces; keep architectural choices and migration details in `design.md`.
- Review the behavior delta and acceptance scenarios before implementing. Write observable outcomes, including meaningful failures and compatibility cases. Product reviews behavior; affected owners review technical and compatibility decisions.
- Prefix Markdown scenarios that specify Enterprise Edition (EE)-only behavior (such as Web App access modes, Enterprise Web App authentication, SSO, Enterprise per-app permissions, or RBAC-gated features) with `EE - ` (for example, `#### Scenario: EE - Permission check denies unauthorized users on restricted Web Apps`) so Community and Enterprise behavior stay clearly separated.
- For acceptance scenarios, follow `e2e/AGENTS.md` and the nearest feature guide. Author fenced `gherkin` blocks inside `openspec/specs/` or proposed deltas as appropriate; never edit or commit generated feature files.
- Organize each `gherkin` block under `#### Executable Scenario` (or `#### Executable Scenarios`) inside the exact `### Requirement:` it verifies, with a complete `Feature` and its tags. Split a `Feature` or add a separate requirement when scenarios verify distinct behaviors—OpenSpec archives at the requirement-block boundary, so bundling unrelated scenarios under one requirement lets `REMOVED` drop them, and omitting existing `gherkin` blocks in `MODIFIED` overwrites them. Use a longer fence (such as four backticks) if Gherkin doc strings contain ```` ``` ````, and do not duplicate executable steps as Markdown `#### Scenario:` bullets.
- Cucumber automatically extracts Gherkin only from canonical specs under `openspec/specs/<capability>/spec.md`, so verify proposed delta scenarios explicitly before treating a change as accepted.
- For Agent V2 acceptance scenarios, also follow `e2e/features/agent-v2/AGENTS.md`.
- Run `openspec validate <id> --strict` and targeted behavioral checks. A CLI validation pass is not acceptance evidence. Archive completed changes only after verification; keep canonical specs aligned with implemented behavior. A correction documenting existing verified behavior can update the canonical spec directly.

<a id="sk-e2e-cucumber-playwright"></a>
## ▓ dify / e2e-cucumber-playwright (sub-skill)

Grupo: para desarrollar el propio Dify. En el repo: `.agents/skills/e2e-cucumber-playwright`.
No vienen en la skill (se bajan del repo fijado, ver `PROCEDENCIA.md`): `agents/`.

| Parte | Línea |
|---|---|
| [SKILL.md](#sk-e2e-cucumber-playwright--skill-md) | 775 |
| [references/cucumber-best-practices.md](#sk-e2e-cucumber-playwright--references-cucumber-best-practices-md) | 812 |
| [references/playwright-best-practices.md](#sk-e2e-cucumber-playwright--references-playwright-best-practices-md) | 910 |

<a id="sk-e2e-cucumber-playwright--skill-md"></a>
### ═══ e2e-cucumber-playwright · SKILL.md ═══

---
name: e2e-cucumber-playwright
description: Use when writing, changing, or reviewing Cucumber and Playwright tests under `e2e/`, including feature files, step definitions, support code, scenario tags, locators, and assertions. Do not use for Vitest, React Testing Library, backend tests, or generic browser automation outside the E2E suite.
---

# E2E Cucumber And Playwright

`e2e/AGENTS.md` owns the suite architecture, lifecycle, commands, tags, generated-client boundaries, fixtures, and cleanup contracts. Read the nearest feature-scoped `AGENTS.md` when one exists. This skill adds no parallel package policy.

Cucumber owns scenario and hook execution and reporting. Playwright provides browser automation, contexts, pages, locators, actions, assertions, request, and tracing APIs; protocol exceptions remain with the package-defined owner. Their timeout domains remain separate, and importing from `@playwright/test` does not make Playwright Test runner configuration, fixtures, or retries applicable to this suite.

## Topic Routing

Read only the bundled reference required by the change:

- Locator, assertion, isolation, or waiting decisions: [`references/playwright-best-practices.md`][playwright]
- Scenario wording, step granularity, expressions, World state, hook visibility, or tag design: [`references/cucumber-best-practices.md`][cucumber]

Check current official Playwright or Cucumber documentation before introducing a framework pattern that local code and references do not already establish.

## Workflow

1. Add E2E coverage only for a critical user journey with a cross-boundary outcome that cheaper owner-level tests do not already prove.
2. Identify the user-visible behavior and its feature owner. Start from real product defaults and actor roles; setup may establish preconditions but must not manufacture the opposite state to make the scenario meaningful.
3. Read the target scenario, matching step definitions, and lifecycle files only when session or shared state matters.
4. Reuse an existing step when wording and behavior match; add one coherent scenario or step when they do not.
5. Keep browser actions and assertions at the public user boundary; keep setup, seed, polling, and cleanup at their package-defined owners.
6. For changes, run the narrowest tagged scenario and package checks documented in `e2e/AGENTS.md`; broaden only for shared hooks, tags, or support changes.

For review requests, lead with reproducible correctness failures, flake sources, or demonstrated architecture drift. Report the behavior verified and any external-runtime, browser, or environment gap.

[cucumber]: #sk-e2e-cucumber-playwright--references-cucumber-best-practices-md
[playwright]: #sk-e2e-cucumber-playwright--references-playwright-best-practices-md

<a id="sk-e2e-cucumber-playwright--references-cucumber-best-practices-md"></a>
### ═══ e2e-cucumber-playwright · references/cucumber-best-practices.md ═══

# Cucumber Best Practices

Use this reference when writing or reviewing Gherkin scenarios, step definitions, parameter expressions, and step reuse.

Official sources:

- https://cucumber.io/docs/bdd/better-gherkin
- https://cucumber.io/docs/gherkin/reference
- https://cucumber.io/docs/gherkin/step-organization
- https://cucumber.io/docs/cucumber/state
- https://cucumber.io/docs/cucumber/cucumber-expressions
- https://github.com/cucumber/cucumber-js/blob/main/docs/support_files/world.md

## What Matters Most

### 1. Treat scenarios as executable specifications

Cucumber scenarios should usually describe behavior declaratively, not reproduce an interaction script.

Apply it like this:

- write what the user does and what should happen
- avoid UI-internal wording such as selector details, DOM structure, or component names
- keep language concrete enough that the scenario reads like living documentation

Procedural detail is appropriate when the interaction mechanism is the behavior under test, such as keyboard navigation, focus movement, or a required multi-actor sequence.

### 2. Keep scenarios focused

A scenario should prove one business rule or coherent outcome. Cucumber's three-to-five-step recommendation is a review heuristic, not a hard limit: when a scenario is longer, check for multiple outcomes, incidental setup, or UI procedure that can move behind a domain step.

Use `Given` for initial context, `When` for the event, and `Then` for the expected outcome. Restarting those phases is a prompt to review the narrative, not an automatic failure. Avoid hidden dependencies on another scenario's side effects.

Use `Rule` when several examples illustrate one named business rule. Use a short `Background` only for shared context the reader needs to understand; do not hide fixture preparation, runtime readiness, or long setup there.

### 3. Reuse steps, but only when behavior really matches

Good reuse reduces duplication. Bad reuse hides meaning.

Prefer reuse when:

- the user action is genuinely the same
- the expected outcome is genuinely the same
- the wording stays natural across features
- the parameter is a real product domain value such as a named surface, mode, resource, or status

Write a new step when:

- the behavior is materially different
- reusing the old wording would make the scenario misleading
- a supposedly generic step would become an implementation-detail wrapper

Do not optimize for a low step count by making vague steps. Optimize for a small set of truthful, domain-owned steps.

Step definitions share one global matching namespace regardless of their directory. Organize them by domain capability and avoid feature-coupled glue or expressions broad enough to overlap unrelated behavior.

### 4. Prefer Cucumber Expressions

Use Cucumber Expressions for parameters unless regex is clearly necessary.

Common examples:

- `{string}` for labels, names, and visible text
- `{int}` for counts
- `{float}` for decimal values
- `{word}` only when the value is truly a single token

Keep expressions readable. If a step needs complicated parsing logic, first ask whether the scenario wording should be simpler.

Use regex for a bounded natural-language alternative only when it keeps Gherkin readable, for example `/(Web app|Backend service API)/`. Avoid broad regexes that accept unowned language.

### 5. Keep step definitions thin and meaningful

Step definitions are glue between Gherkin and automation, not a second abstraction language. A step should express one coherent domain action or outcome; it may call several implementation helpers when that keeps UI mechanics out of the specification.

Cucumber creates a new World for each scenario. Keep scenario state there rather than in module globals. Cucumber.js supports a `world` proxy for arrow functions, but this suite consistently uses typed `async function (this: DifyWorld, ...)` so ownership and TypeScript discovery remain explicit.

Hooks are invisible to feature readers. Keep them for low-level browser lifecycle, cleanup, and diagnostics; express business-relevant context in Gherkin.

### 6. Use tags intentionally

Tags may communicate stable capability grouping, selection, fixture dependency, or conditional-hook intent. A tag changes runtime behavior only when a runner, seed profile, or hook owns that meaning.

## Review Questions

- Does the scenario read like a real example of product behavior?
- Does it prove one outcome, or combine several independent phases?
- Are the steps behavior-oriented instead of implementation-oriented?
- Is procedural wording necessary to the behavior being tested?
- Is a reused step still truthful in this feature?
- Could a new expression overlap an existing step in the global namespace?
- Would `Rule` clarify the business rule, or would `Background` hide important setup?
- Is a new tag documenting real behavior, or inventing semantics that the suite does not implement?
- Would a new reader understand the outcome without opening the step-definition file?

<a id="sk-e2e-cucumber-playwright--references-playwright-best-practices-md"></a>
### ═══ e2e-cucumber-playwright · references/playwright-best-practices.md ═══

# Playwright Best Practices

Use this reference when writing or reviewing locator, assertion, isolation, or synchronization logic.

Official sources:

- https://playwright.dev/docs/best-practices
- https://playwright.dev/docs/locators
- https://playwright.dev/docs/actionability
- https://playwright.dev/docs/test-assertions
- https://playwright.dev/docs/test-timeouts
- https://playwright.dev/docs/browser-contexts
- https://playwright.dev/docs/events
- https://playwright.dev/docs/trace-viewer

## What Matters Most

### 1. Keep scenarios isolated

Playwright's model is built around clean browser contexts so one test does not leak into another.

Apply it like this:

- do not depend on another scenario having run first
- keep scenario state in the runner's scenario-owned context rather than module globals
- model special authentication or session setup through explicit per-scenario fixtures rather than shared mutable state

### 2. Select locators by user contract

Prefer built-in locators that match how the target is exposed to users:

- interactive controls: role and accessible name
- form controls: associated label; use placeholder when it is the relevant stable contract, especially when no label exists
- non-interactive content: visible text or the relevant text alternative
- elements without a meaningful user-facing contract: an intentional test id

This is a semantic choice, not a fixed ranking. Do not add incorrect roles or accessible names solely to satisfy a locator. When the product element should have user-facing semantics, fix that contract instead.

Avoid raw CSS/XPath selectors unless no stable user-facing contract exists and adding one is not practical.

Locators are strict for single-element actions. Scope to a stable region or use `filter({ has, hasText })` to make the intended target unique. Treat `.first()`, `.last()`, or `.nth()` as a review signal: the positional choice should be intentional and stable, not merely silence ambiguity.

### 3. Use web-first assertions with the right timeout owner

Playwright assertions auto-wait and retry. Prefer them over manual state inspection.

Prefer:

- `await expect(page).toHaveURL(...)`
- `await expect(locator).toBeVisible()`
- `await expect(locator).toBeHidden()`
- `await expect(locator).toBeEnabled()`
- `await expect(locator).toHaveText(...)`

Avoid:

- `expect(await locator.isVisible()).toBe(true)`
- custom polling loops for DOM state
- `waitForTimeout` as synchronization

If a condition genuinely needs custom retry logic, use Playwright's polling/assertion tools deliberately and keep that choice local and explicit.

Use `expect.poll` for non-DOM truth such as API state, backend eventual consistency, generated resources, or captured browser events. For DOM state, use locator assertions so Playwright can apply actionability and web-first retry semantics.

Cucumber step and hook timeouts, Playwright locator/action timeouts, and Playwright assertion timeouts are separate budgets. `browserContext.setDefaultTimeout()` does not change the default five-second assertion timeout. Put an explicit longer assertion timeout only on the readiness owner that needs it; do not raise an outer timeout to mask a shorter inner failure.

### 4. Let actions wait for actionability

Locator actions already wait for the element to be actionable. Do not preface every click/fill with extra timing logic unless the action needs a specific visible/ready assertion for clarity.

Good pattern:

- assert a meaningful visible state when that is part of the behavior
- then click/fill/select via locator APIs

Bad pattern:

- stack arbitrary waits before every action
- wait on unstable implementation details instead of the visible state the user cares about
- use `force: true` to bypass a real hit-target, overlay, or disabled-state failure

When synchronizing on a one-shot popup, download, request, or response, create the wait before triggering the action, then await the event. A scenario-owned listener may instead capture events for a later assertion. Do not use `networkidle` as an application-readiness assertion; wait for the user-visible state or owned backend contract.

### 5. Match debugging to the active harness

Playwright supports traces, screenshots, page snapshots, and browser logs. Configure artifact capture in Cucumber hooks instead of adding parallel diagnostics to individual scenarios. If tracing is introduced, use `browserContext.tracing`; Playwright Test options such as `trace: 'on-first-retry'`, projects, workers, fixtures, reporters, and retries do not configure this harness.

## Review Questions

- Would this locator survive DOM refactors that do not change user-visible behavior?
- Is a positional locator expressing product order, or hiding an ambiguous match?
- Is this assertion using Playwright's retrying semantics?
- Does an explicit timeout belong to the condition that is actually slow?
- Was an event wait registered before the action that emits it?
- Does this code preserve per-scenario isolation?
- Is a new abstraction really needed, or does it bypass the runner's scenario-owned context and lifecycle?

<a id="sk-frontend-data-fetching"></a>
## ▓ dify / frontend-data-fetching (sub-skill)

Grupo: para desarrollar el propio Dify. En el repo: `.agents/skills/frontend-data-fetching`.

| Parte | Línea |
|---|---|
| [SKILL.md](#sk-frontend-data-fetching--skill-md) | 1019 |

<a id="sk-frontend-data-fetching--skill-md"></a>
### ═══ frontend-data-fetching · SKILL.md ═══

---
name: frontend-data-fetching
description: Use when writing, migrating, or reviewing frontend API calls, TanStack Query hooks (useQuery, useSuspenseQuery, useInfiniteQuery, useMutation), queryOptions/infiniteOptions, consoleQuery/consoleClient, webAppQuery/webAppClient, marketplaceQuery, cache policies, query invalidation, prefetching/hydration, or SSE streaming under web/. Do not use for backend api/ work, pure UI or component-ownership decisions without data/cache boundaries, Vitest/RTL test strategy alone (use frontend-testing), or E2E Cucumber/Playwright tests.
---

# Frontend Data Fetching

Single entry point for Web data fetching, mutations, cache policies, invalidation, runtime defaults, and error toasts. Read [Console service][console-readme], [Toast policy][toasts], [Repository tooling][tooling], and [Component data][component-data] for domain-specific rules without duplicating them here.

## Client And Transport Selection

| Surface | Query & Key Factory | Imperative / Stream Client | Notes |
| --- | --- | --- | --- |
| Console (`web/service/console`) | `consoleQuery` | `consoleClient` | Shares policies in `web/service/console/policies/` and background domain invalidation |
| WebApp (`web/service/webapp`) | `webAppQuery` | `webAppClient` | Pass `context` (`address` / `authSession`) so [WebApp query][webapp-query] scopes keys automatically |
| Marketplace (`web/service/marketplace`) | `marketplaceQuery` | `marketplaceClient` | Uses `createTanstackQueryUtils`; observe `dify/marketplace-boundary` |
| SSE streams (`web/service/event-stream`) | — | `streamEvents` / `streamGeneratorEvents` | Wrap a generated client call; pass `isPublicAPI: true` for public WebApp streams |

- **Never** add handwritten REST helpers (`fetch`, `XMLHttpRequest`), HTTP client value imports (Axios, Ky, Undici), handwritten DTO mirrors, or direct edits to generated contracts (`@dify/contracts/*`). Fix backend schemas and regenerate contracts instead.
- For WebApp queries, let `withWebAppQueryScope` append `context.address` and `context.authSession`; do not hand-build scoped key arrays.

```tsx
// ✅ Scoped WebApp query via context (key prefix preserved for invalidation)
const profile = useQuery(
  webAppQuery.account.profile.get.queryOptions({
    context: { authSession },
    meta: { errorToast: false },
  }),
)

// ❌ Hand-concatenating queryKey arrays
const profile = useQuery(
  webAppQuery.account.profile.get.queryOptions({
    queryKey: [...webAppQuery.account.profile.get.queryKey(), authSession],
    context: { authSession },
  }),
)
```

```ts
// ✅ SSE streaming through event-stream + generated client
streamEvents(
  (options) =>
    consoleClient.workspaces.current.skills.bySkillId.assist.messages.post(
      { params: { skill_id: skillId }, body },
      options,
    ),
  { onData, onError, onCompleted, getAbortController },
)
```

## Queries, `skipToken`, And Prefetch

- **Options factories over pass-through hooks:** Pass `consoleQuery.*.queryOptions(...)` or `infiniteOptions(...)` directly to `useQuery`, `useSuspenseQuery`, `useInfiniteQuery`, `useSuspenseInfiniteQuery`, or `atomWithQuery`. Extract an options helper only when composing query policy (pagination cursors, shared `select`, freshness, or retry); do not add thin `useGet*` forwarding hooks.
- **Conditional queries:** Branch the entire `input` with `skipToken` when required arguments are absent. Add `enabled` only for an independent condition, never by coercing missing IDs to `''` or placing `skipToken` inside a partial payload. Skipped options carry a dedicated key and stay disabled even if defaults set `enabled: true`; never pass `skipToken` options to `queryClient.query()`.
- **Entity-scoped placeholder data:** Use [`keepPreviousDataForKey`][query-placeholder] instead of bare `keepPreviousData` when a paginated or filtered query can switch entities (`appId`, `datasetId`), guard pagination/action triggers against `isPlaceholderData`, and wrap filter or page updates in `startTransition`.
- **Intent prefetching:** Use [`usePrefetchOnIntent`][prefetch-on-intent] for sustained hover/focus route prefetching (150ms default debounce, silent `errorToast: false` when unobserved). **Never prefetch GET endpoints with server-side side effects** (e.g., read receipts such as `mark_console_read`).
- **RSC / Layout prefetch & hydration:** Routes and layouts own prefetching via `getQueryClient()` ([QueryClient factory][query-client]), `queryClient.query(...)`, and `<HydrationBoundary state={dehydrate(queryClient)}>` around matching-key client consumers. See [Component data][component-data] for SSR auth gates, Jotai `atomWithQuery`, and workspace-switch isolation.

```ts
// ✅ Branch whole input with skipToken; add enabled only for independent flags
const precheckQuery = useQuery(
  consoleQuery.enterprise.appDeploy.deploymentService.precheckWorkflowDeployment.queryOptions({
    input: appId ? { params: { app_id: appId, workflow_id: workflowId } } : skipToken,
    retry: false,
  }),
)

// ❌ Placeholder empty string + enabled, or thin pass-through wrapper hook
const useAppDetail = (appId?: string) =>
  useQuery(
    consoleQuery.apps.byAppId.get.queryOptions({
      input: { params: { app_id: appId ?? '' } },
      enabled: Boolean(appId),
    }),
  )
```

## Type Inference First

Enforced by `dify/no-query-data-type-parameters`:

- **Never** pass explicit generic type parameters (`<T>`) to `useQuery`, `useSuspenseQuery`, `useInfiniteQuery`, `useSuspenseInfiniteQuery`, `useMutation`, `queryClient.getQueryData`, or `queryClient.setQueryData` (including aliases, `ReactQuery.*`, and `context.client.*`). Pass `DataTag`-typed keys/options from `consoleQuery`, `webAppQuery`, `marketplaceQuery`, or `queryOptions()`.
- **Multi-query prefix boundary:** `setQueriesData` and `getQueriesData` are excluded because partial prefix keys (`consoleQuery.datasets.get.key({ type: 'query' })`) have no single `DataTag`. Type their updater parameter (`(list: DatasetListResponse | undefined) => ...`) or pass `<T>` to `setQueriesData<T>`. Only suppress `dify/no-query-data-type-parameters` inline with a concrete reason when a `getQueryData`/`setQueryData` key is genuinely untagged.

```ts
// Multi-query prefix write (excluded from dify/no-query-data-type-parameters)
queryClient.setQueriesData<DatasetListResponse>(
  { queryKey: consoleQuery.datasets.get.key({ type: 'query' }) },
  (list) => list,
)
```

## Mutation Policies And Invalidation

### Callback Composition

Both `consoleQuery` and `webAppQuery` wrap `createPolicyQueryUtils` ([Mutation policies][mutation-policies]), so policy `onMutate`, `onSuccess`, `onError`, and `onSettled` callbacks run alongside caller callbacks passed to `mutationOptions(...)`. Enforced by `dify/no-mutation-policy-bypass`:

- Pass caller callbacks to `mutationOptions({ onSuccess })`, never by spreading `...mutationOptions()` into `useMutation` and overwriting callbacks, and never call `options.onSuccess?.(...)` manually.
- Keep cache updates out of `mutate(vars, { onSuccess })`, which skips if the component unmounts.

### Safe Policy Invalidation And Optimistic Writes

Enforced by `dify/prefer-invalidate-query-keys` across `web/` (excluding tests, mocks, stories, `web/service/query-invalidation.ts`, and `web/service/console/mutation-invalidation.ts`):

- **Never** call `client.invalidateQueries(...)` directly (or via destructured alias); use [`invalidateQueryKeys`][query-invalidation], which cancels in-flight first loads and unobserved fetches first so pre-write responses cannot overwrite writes.
- Pass supported options (`exact`, `predicate`, `refetchType`, `cancelRefetch`, `throwOnError`) to `invalidateQueryKeys` (`refetchType: 'none'` and `cancelRefetch: false` preserve in-flight fetches without cancelling them); rare unsupported filter options require `// oxlint-disable-next-line dify/prefer-invalidate-query-keys -- <reason>`.
- **Optimistic writes:** Before direct cache writes (`setQueryData`, `setQueriesData`), `await client.cancelQueries(...)` on matching keys, guard against stale/concurrent mutations (e.g., `client.isMutating({ mutationKey }) === 1` or [optimistic sequence][optimistic-sequence] ledgers), **restore only the field(s) owned by the failed action** on rollback (never clobber unrelated status flags), and remove artificial UI debounce in front of optimistic controls.

### Where Invalidation Lives

1. **Procedure policy** (`web/service/console/policies/<domain>.ts` or [WebApp query][webapp-query]): Write a policy only when callers must `await` the primary source (e.g., reopening an edit form immediately), write the response directly into cache (e.g., revealing a one-time secret), or coordinate optimistic writes (see [Console service][console-readme]).
2. **Automatic domain fallback for `consoleQuery`** ([Mutation invalidation][mutation-invalidation] + [Invalidation policies][invalidation-policies]): Every successful console write refreshes active queries of its own domain in the background once sibling domain mutations settle, and removes/skips deleted `by<Id>.delete` entity queries.
   - Cross-domain impact -> declare `meta: { alsoInvalidate: ['...'] }`.
   - Changes no cached data or owner reconciles cache (e.g., autosave) -> set `meta: { invalidate: false }` (or a predicate `(variables) => boolean`).
   - Read sent as `POST` (preview, estimate, validate, test, download) -> list in `READ_ONLY_POSTS` (`meta: { invalidate: false, readOnly: true }`) so it neither refreshes nor delays sibling writes.
   - Query kept current by its own stream/owner -> set `meta: { invalidateAfterWrites: false }` on its `queryOptions` policy.
   - Covered by `web/service/console/__tests__/mutation-coverage.spec.ts`. (`webAppQuery` and `marketplaceQuery` do not use the console fallback and rely on explicit policies.)
3. **Call-site invalidation**: Only for user-driven refresh/retry buttons, error recovery not handled by a policy, or non-mutation events (SSE completion, async job updates).

## Runtime And Error Toast Contract

- **Freshness defaults ([QueryClient factory][query-client]):** Default `staleTime` is **5 minutes**. Put procedure-wide overrides (`staleTime: 0`, `gcTime: 0`, `staleTime: Infinity`, `refetchOnMount`) in [Freshness policies][freshness-policies] instead of repeating them at call sites; override at a call site only when that screen differs.
- **Microtask notification scheduler:** In non-test browser environments (`NODE_ENV !== 'test'`), `getQueryClient()` configures `notifyManager.setScheduler(queueMicrotask)` so form resets and immediate cache reads do not flash a frame of stale values; tests retain the default macrotask scheduler to avoid `act()` noise. Server requests get a fresh `QueryClient` and dehydrate `pending` queries with errors unredacted.
- **Query error recovery:** Route and subtree error boundaries ([ErrorBoundary][error-boundary], App Router `error.tsx`) wire `useQueryErrorResetBoundary()` + `<QueryErrorResetBoundary>` so Retry clears failed query state instead of remounting a cached error.
- **Global error toasts ([Error toasts][error-toasts], [Toast policy][toasts]):** `QueryCache` and `MutationCache` report request errors once; the transport layer shows no toasts.
  - Failed queries auto-toast only when `meta.errorMessage` is set or the error is explained by `requestErrors` / the server, deduplicated per query + message for **10 seconds**. Set `meta: { errorToast: false }` when the component renders its own error boundary or inline error.
  - Failed mutations auto-toast once; set `meta: { errorMessage }` for fallback text on uncataloged codes, or `meta: { errorToast: false }` when the form/flow presents the failure itself. Never add a duplicate toast in `onError` or `catch`.
  - Direct imperative calls (`consoleClient` / `webAppClient` outside Query) have no automatic toast: prefer `useMutation`, or report caught failures via `reportRequestError(error, fallback)`.

[component-data]: #sk-how-to-write-component--references-data-md
[console-readme]: ../../../web/service/console/README.md
[error-boundary]: ../../../web/app/components/base/error-boundary/index.tsx
[error-toasts]: ../../../web/app/query-error-toast.ts
[freshness-policies]: ../../../web/service/console/policies/freshness.ts
[invalidation-policies]: ../../../web/service/console/policies/invalidation.ts
[mutation-invalidation]: ../../../web/service/console/mutation-invalidation.ts
[mutation-policies]: ../../../web/service/mutation-policies.ts
[optimistic-sequence]: ../../../web/service/optimistic-sequence.ts
[prefetch-on-intent]: ../../../web/hooks/use-prefetch-on-intent.ts
[query-client]: ../../../web/app/get-query-client.ts
[query-invalidation]: ../../../web/service/query-invalidation.ts
[query-placeholder]: ../../../web/service/query-placeholder.ts
[toasts]: ../../../web/docs/toasts.md
[tooling]: ../../../packages/tooling/README.md
[webapp-query]: ../../../web/service/webapp/webapp-query.ts

<a id="sk-frontend-testing"></a>
## ▓ dify / frontend-testing (sub-skill)

Grupo: para desarrollar el propio Dify. En el repo: `.agents/skills/frontend-testing`.

| Parte | Línea |
|---|---|
| [SKILL.md](#sk-frontend-testing--skill-md) | 1179 |

<a id="sk-frontend-testing--skill-md"></a>
### ═══ frontend-testing · SKILL.md ═══

---
name: frontend-testing
description: Use when writing or changing Vitest or React Testing Library tests under `web/` or `packages/dify-ui/`, or when the user explicitly requests frontend test strategy, including evaluation of an existing strategy. Do not use for frontend code-review-only requests, general testability discussion, Python tests, or Cucumber/Playwright E2E.
---

# Frontend Testing

Read the testing policy for the package that owns the changed tests:

- `web/`: `web/docs/test.md` owns Web test boundaries, environments, and commands.
- `packages/dify-ui/`: `packages/dify-ui-docs/content/contributing/testing/index.mdx` owns primitive test boundaries, environments, accessibility/visual testing, and commands.

This skill adds no parallel policy or check sequence. Follow the selected owner's requirements, including its validation commands. Recommend deleting low-value tests as readily as adding missing behavior coverage, and report the contract verified and any material verification gap.

<a id="sk-how-to-write-component"></a>
## ▓ dify / how-to-write-component (sub-skill)

Grupo: para desarrollar el propio Dify. En el repo: `.agents/skills/how-to-write-component`.

| Parte | Línea |
|---|---|
| [SKILL.md](#sk-how-to-write-component--skill-md) | 1210 |
| [references/data.md](#sk-how-to-write-component--references-data-md) | 1249 |
| [references/interactions.md](#sk-how-to-write-component--references-interactions-md) | 1311 |
| [references/ownership.md](#sk-how-to-write-component--references-ownership-md) | 1346 |
| [references/runtime.md](#sk-how-to-write-component--references-runtime-md) | 1397 |
| [references/state.md](#sk-how-to-write-component--references-state-md) | 1429 |

<a id="sk-how-to-write-component--skill-md"></a>
### ═══ how-to-write-component · SKILL.md ═══

---
name: how-to-write-component
description: Use when implementing or refactoring React/TypeScript components and the task requires decisions about component ownership, feature boundaries, state, data flow, effects, or interaction ownership. Do not use for review-only requests, test-only work, copy-only edits, or styling-only changes.
---

# How To Write A Component

Use this skill to route component architecture decisions to its bundled references. Read only the references required by the current change.

## Topic Routing

- Component moves, module boundaries, props, types, or owner placement: read [`references/ownership.md`][ownership].
- Dify UI wrappers or primitive state styling: read the package's [Public API authoring] and [Styling] contracts.
- Jotai, form drafts, route identity, URL state, or persistence: read [`references/state.md`][state].
- Generated contracts, nullable API data, Jotai Query atoms, SSR, auth, or workspace state: read [`references/data.md`][data]. For TanStack Query hooks, generated clients, cache policies, invalidation, or SSE streaming, use the [`frontend-data-fetching`][frontend-data-fetching] skill.
- Hotkeys, focus, dialogs, menus, popovers, or other secondary surfaces: read [`references/interactions.md`][interactions] and the overlay guide it references when applicable. Also read [`references/state.md`][state] when the surface owns a draft or other local session state.
- Effects, navigation, memoization, preloading, or render cost: read [`references/runtime.md`][runtime].

## Scope And Verification

Identify the behavior owner, state lifetime, and public contract from the nearby implementation and relevant references. Keep the change within that vertical slice unless the contract requires changes elsewhere. Verify the changed behavior and complete the owning package's required checks. For Web, read `web/docs/test.md` for test work and `web/docs/lint.md` for static checks. Dify UI verification is owned by `packages/dify-ui-docs/content/contributing/testing/index.mdx`.

## Tailwind CSS

- Write canonical Tailwind v4 classes; prefer canonical utilities over equivalent arbitrary values.
- Common forms include `w-105` instead of `w-[420px]`, `px-2.25` instead of `px-[9px]`, `bg-linear-to-b` instead of `bg-gradient-to-b`, `wrap-break-word` instead of `break-words`, and `field-sizing-content` instead of `[field-sizing:content]`.

[Public API authoring]: ../../../packages/dify-ui-docs/content/contributing/authoring/index.mdx
[Styling]: ../../../packages/dify-ui-docs/content/guides/styling/index.mdx
[data]: #sk-how-to-write-component--references-data-md
[frontend-data-fetching]: #sk-frontend-data-fetching--skill-md
[interactions]: #sk-how-to-write-component--references-interactions-md
[ownership]: #sk-how-to-write-component--references-ownership-md
[runtime]: #sk-how-to-write-component--references-runtime-md
[state]: #sk-how-to-write-component--references-state-md

<a id="sk-how-to-write-component--references-data-md"></a>
### ═══ how-to-write-component · references/data.md ═══

# Component Data And Queries

Read this document when a component consumes generated contracts, nullable API values, TanStack Query atoms, SSR boundaries, authentication, or workspace state. For client selection, Query hook rules, type inference, mutation policy composition, invalidation, runtime defaults, and SSE streaming, follow the [`frontend-data-fetching`][frontend-data-fetching] skill.

## Generated Contracts

- Treat generated contracts as authoritative at API, query, mutation, cache, and service boundaries. Enterprise APIs use `packages/contracts/generated/enterprise/*`.
- Backend Pydantic and OpenAPI schemas own API shape. Follow the generated `{ params, query?, body? }` input shape; when it is wrong, fix the backend schema and regenerate `packages/contracts/generated/*`.
- Do not hand-write DTO mirrors, widen generated fields or enums, edit generated output, or add a parallel frontend status layer unless it models product state absent from the API.
- Check deprecated markers, schema shape, and the actual consumer before assuming that a generated operation is ready to use.
- When a ready generated operation exists for the changed call, migrate deprecated operations and remove the replaced layer instead of adding compatibility wrappers.
- Normalize only at real boundaries such as user input, search, URL params, filenames, DOM IDs, or a required legacy adapter.
- Preserve `null`, `undefined`, and intentional empty strings until the final boundary. Do not use `value || undefined` when an empty string means clearing a field.
- Build required values in the branch that proves them. Do not use truthiness filters, non-null assertions, or placeholders to conceal missing required input or discard valid `0`, `false`, or empty-string values.

## Queries

- Follow [`frontend-data-fetching`][frontend-data-fetching] for direct `queryOptions()` / `infiniteOptions()` usage, `skipToken` branching, and call-site type inference.
- If query input comes from atom state, keep it in `atomWithQuery`; do not unwrap the atom in a component solely to call `useQuery`.
- Return generated `queryOptions()`, `infiniteOptions()`, or `mutationOptions()` directly from TanStack Query atoms. Pass supported options into the generated call instead of spreading into a parallel object.
- For the same logical request, preserve key, input, operation, and result contracts. Reuse exact options only when
  transport, context, and cache policy are shared; imperative and observer freshness may differ. Do not extract a helper
  merely to reuse input construction.
- Use entity-scoped `keepPreviousDataForKey` (never bare `keepPreviousData` across entity switches), guard pagination/action triggers against `isPlaceholderData`, and wrap filter/page updates in `startTransition`.

## Mutations And Cache

- Shared mutation policies in `consoleQuery` and `webAppQuery` are composed via `createPolicyQueryUtils`: pass caller callbacks into `mutationOptions({ onSuccess })` instead of spreading and overriding callbacks. Follow [`frontend-data-fetching`][frontend-data-fetching] and [Console service][console-readme] for policy ownership and invalidation rules.
- A mutation callback is not a reason to show a toast. Show one only for a result the user cannot see where they acted; a control that displays its new value, or a dialog that closes onto the updated list, is already the feedback. Do not report a failure that another layer already reports.
- Prefer `mutate(...)`. Use `mutateAsync(...)` only when Promise composition is required, and catch awaited failures.
- Preserve intentional empty values and current list/detail ownership when updating data. Do not add optimistic updates without a verified owner contract.

## Prefetch And Hidden Surfaces

- Prefetch expensive secondary content from the trigger or menu-open event when it benefits the visible path. Do not mount hidden subscribers solely to warm the cache.
- Use `usePrefetchOnIntent` for sustained hover/focus route prefetching; never prefetch GET endpoints with server-side side effects.
- Use `query` or `infiniteQuery` for imperative access. `staleTime` defines cache acceptance (`0` treats data as stale; a finite value accepts that freshness window; `Infinity` accepts data until invalidation; `'static'` accepts available data even after invalidation). `select` projects the return value without replacing cached query-function data, imperative queries default to no retries when `retry` is not configured, and observer-only `enabled` does not prevent an imperative call.
- `await` blocks, `return` transfers the Promise, and `void` discards its value without handling rejection. Handle
  rejection before discarding a potentially rejecting Promise; use `.catch(noop)` only for intentional silence or
  feedback owned elsewhere. Hard server gates await the query and preserve rejection.

## SSR, Authentication, And Workspace

- Static configuration owns path-invariant routing. Request-dependent authentication, setup, role, and tenant decisions belong to SSR or runtime decision boundaries.
- Distinguish soft SSR cache warming from authoritative decisions. Prefetched or placeholder data must not grant access or represent successful availability.
- Enforce authentication and authorization at each server action or API boundary; a client guard does not protect server execution. Keep request-specific mutable state scoped to its request, and partition shared sensitive caches by authoritative identity.
- Treat Server Components as query prefetch-and-dehydrate owners by default. Do not render or pass an imperative query
  result when a browser observer can revalidate the same data unless ownership and freshness explicitly prevent drift.
- Non-blocking RSC streaming requires pending-query dehydration without redacting Next.js server errors, a
  `HydrationBoundary` around the same-key client consumer, and Suspense when that content must be server-rendered.
- Never reuse tenant-scoped state after switching workspaces. Discard it at the switch boundary or isolate it by workspace identity.
- Trace the current switch flow before choosing cache handling: server switch plus full reload is a tenant boundary, not ordinary CRUD invalidation. Include workspace identity in varying query keys when no full-reload boundary applies, and trace the backend contract before interchanging `workspace_id` and `tenant_id`.
- Do not make product or authorization decisions from bootstrap defaults. Wait for authoritative data, or render an explicit loading or error state.
- Preserve an existing client fallback until server API-unavailable behavior has an explicit owner.
- Keep loading and Suspense behavior inside the feature that owns the request. Do not add fake global data merely to bypass that boundary.

[console-readme]: ../../../../web/service/console/README.md
[frontend-data-fetching]: #sk-frontend-data-fetching--skill-md

<a id="sk-how-to-write-component--references-interactions-md"></a>
### ═══ how-to-write-component · references/interactions.md ═══

# Component Interactions And Overlays

Read this document when a change involves application hotkeys, focus, dialogs, menus, popovers, or other secondary surfaces. Overlay primitive selection and layering are owned by the [overlay contract].

## Focus And Semantics

- Preserve a visible focus indicator on the final focusable element. Styled Dify UI controls usually provide it; headless anatomy parts and direct trigger exports may not.
- Native buttons, links, custom trigger renderers, clickable rows, icon controls, and menu-like items must retain their correct native semantics and accessible name.
- Do not hide an outline without an equivalent visible `focus-visible` treatment. Follow an existing Dify UI pattern rather than inventing a call-site style.

## Keyboard Commands

- Keep widget navigation, dialog dismissal, and editor commands in their local primitive or owner.
- For Web application commands, follow [Keyboard commands]. Keep registration and business behavior with the feature owner; do not introduce a second command framework.

## Secondary Surfaces

- Follow the [overlay contract] for primitive choice and shared mechanics. The nearest consumer `AGENTS.md` owns application-specific composite reuse policy.
- Compose Root, Trigger, and content at the entry that owns the business behavior, so the whole anatomy is visible there. A shared layer exports content and state parts; it does not take a trigger prop or wrap the Root and hide the content it renders. The caller owns slots, offsets, and alignment.
- Keep menu and dialog surfaces as siblings when a menu command opens a dialog. Mount the dialog outside popup content.
- A dialog that items of a collection open has one Root owned by the collection. Items keep only the surfaces anchored to themselves.
- A shared dialog module exports its content. Session state lives inside that content and resets when it unmounts, not through a `key`.
- Use the [overlay contract] to determine content lifetime and preserve the Root's closing lifecycle. Follow [state ownership] for draft placement and semantic identity; portal placement alone does not locate the state owner.
- Place query subscriptions and mutation observers at the owner whose lifetime matches when they should run. Mounted-session work may belong inside content; work that must start or stop exactly with `open` needs an explicit open-state condition.
- Data inside a surface follows its owner's mount, not the `open` flag. A query declared in popup content under a Suspense boundary takes the content lifetime; a result the surface displays stays with its owner until that owner unmounts.
- Anything read while a surface closes, such as the return-focus target, must come from an owner that outlives the close. The element that opened the surface may unmount with its data, and a per-call mutation callback is dropped when its component unmounts.
- Prefer primitive-owned open state unless another owner must observe or coordinate it. Analytics callbacks and local cleanup alone do not require a controlled root.

[overlay contract]: ../../../../packages/dify-ui-docs/content/guides/overlays/index.mdx
[Keyboard commands]: ../../../../web/docs/hotkeys.md
[state ownership]: #sk-how-to-write-component--references-state-md

<a id="sk-how-to-write-component--references-ownership-md"></a>
### ═══ how-to-write-component · references/ownership.md ═══

# Component Ownership And Modules

Read this document when adding, moving, splitting, or refactoring React components or feature modules.

## Vertical Modules

- Organize code by product workflow, route, or behavior owner. Keep components, hooks, local types, atoms, query helpers, tests, and small utilities beside the code that changes with them.
- Name page and tab folders after the current route, tab, or user-visible surface. Do not preserve stale parent groupings that no longer own multiple surfaces.
- Split a growing page or tab by product or visual owners. Keep the feature root for its public entrypoint and genuinely cross-owner coordination.
- Import other features only through explicit public entrypoints. Avoid barrels that merely re-export secondary owners.
- A feature's public API is its root-level files (`@/features/<name>/<file>`); deeper paths are internal. Shared platform features and `app/components/base` must not depend on product features. `dify/feature-boundary` enforces this contract; see `packages/tooling/README.md`.
- Promote code outside a feature only when multiple verticals use the same stable contract. Possible future reuse is not sufficient.

## Component Ownership

- Put state, data access, loading, empty, error, and handlers in the lowest owner that uses them and whose mounted lifetime matches the required persistence.
- Keep coordination in a parent only when it needs one consistent snapshot, the value must intentionally survive the local owner's unmount, or the parent coordinates submission, shared selection, batch behavior, navigation, or cross-section loading and errors.
- Repeated TanStack Query hooks for the same key and input in Client Component siblings under one QueryClient are
  acceptable; shared cache is not a reason to hoist. Separate Server Component QueryClients do not share it, so
  request-level deduplication needs an identified request-local cache or verified framework or transport owner.
- Pass stable domain identity across boundaries. Do not pass raw server data together with separately derived flags for the same concept.
- Revisit prop forwarding when intermediate components obscure the behavior owner; keep clear data flow rather than introducing shared state merely to avoid passing props.
- Do not replace prop drilling with one large view-model hook. Move each query, derived value, and handler to the concrete owner that consumes it.
- Keep source selection, defaults, validation, dirty checks, and payload shaping beside the workflow that owns submission.

## Boundaries

- Prefer reusing or extending the component that already owns an interaction over rebuilding that behavior in a parallel component.
- State-heavy wizards, drawers, modals, and secondary workflows can form a small vertical surface with an entrypoint, optional feature-local state, and shallow owners matching real visual regions.
- The entrypoint owns route integration, provider wiring, placement, and open-state coordination. A content or session owner keeps state scoped to that mounted surface.
- Judge hook lifetime by the component that declares the hook and the primitive's mount contract, not only by where its rendered controls appear in JSX.
- Separate hidden dialogs, dropdowns, and popovers into small local owners when their content obscures the parent flow.
- Keep cohesive forms, menu bodies, and one-off helpers local unless they have their own state, reuse, or semantic boundary.
- Extract components or hooks when they clarify ownership or hide a cohesive implementation; keep logic local when extraction only shortens the file or relocates the same coordination.
- Avoid wrapper components and wrapper DOM that only rename props, pass children through, or hide the real primitive. A wrapper must own behavior, validation, state, accessibility, layout, or library integration.
- Keep feature workflows out of shared components: do not encode one feature through many boolean props or import its copy, routes, and API contracts into a generic component. Do not pass pre-rendered fragments merely to avoid assigning the behavior to its owner.
- Loading states for page sections, cards, lists, tables, forms, and drawers should use skeletons scoped to the loaded content. Reserve spinners for small inline busy indicators.

## Components And Types

- Choose component declaration and export forms from the actual component contract, framework requirements, and enforced package rules. Existing style is context, not authority; do not rewrite unaffected code solely to normalize `function`, arrow-function, named-export, or default-export forms.
- Use API-generated or API-returned types at component boundaries. Keep one-off UI refinements and conversions beside their owner.
- Derive prop types from their source instead of writing them by hand. A prop that lands on a primitive part is typed from that part, not from a neighbouring part.
- Name props and converted data after their domain/API role, preserving traceability to the original contract.
- Preserve domain value types for selections. Do not widen enums, unions, booleans, numbers, objects, or nullable values to `string` before a real boundary requires it.
- Avoid generic `common.tsx` buckets and aliases that only rename another type. Name files, values, and public types after their domain role.
- Put fallback and invariant checks in the lowest component that already renders that state. Do not extract helpers whose only purpose is hiding missing display data.

<a id="sk-how-to-write-component--references-runtime-md"></a>
### ═══ how-to-write-component · references/runtime.md ═══

# Component Effects, Navigation, And Runtime Cost

Read this document when a change introduces Effects, navigation side effects, memoization, preloading, or render-cost optimizations.

## Effects And React Compiler Purity

- Keep render pure and React Compiler-safe: do not read or write `ref.current` during render (`react/refs`), do not mutate props, state, hook return values, or render-captured objects/arrays (`react/immutability`), and do not reassign module-scope variables during render (`react/globals`).
- Call hooks unconditionally at the top level with static identifiers (`react/hooks`) and render components with JSX instead of calling them as functions (`react/capitalized-calls`).
- Extract JSX-returning inner helper functions (`renderHeader()`, `renderBody()`) into standalone React components (`dify/prefer-react-component`) so props are explicit and React Compiler can optimize them independently.
- Avoid inline object/array/function literals as default prop values (`react/no-object-type-as-default-prop`) and avoid constructing fresh Context `value` objects on every render (`react/jsx-no-constructed-context-values`).
- Keep manual `useMemo`/`useCallback` dependencies aligned with captured reactive values (`react/preserve-manual-memoization`, `react/memo-dependencies`) or drop redundant manual memoization.
- Use Effects only to synchronize with a named external system such as a browser API, subscription, timer, analytics integration, non-React widget, or imperative DOM API, with exact reactive dependencies (`react/exhaustive-effect-dependencies`).
- Do not use Effects to transform render state, handle user actions, copy query data, reset state from props, or fetch data owned by framework APIs or TanStack Query.
- Initialize query-backed form sessions after their defaults are available instead of copying data through Effects. Use a stable semantic identity key when the represented identity changes; use the intended surface lifecycle for per-session reset.

## Navigation

- Use `Link` for ordinary navigation.
- Use router APIs for command-flow side effects such as mutation success, guarded redirects, or form submission.
- Keep shareable navigation state in the URL rather than hidden component state.

## Runtime Cost

- Move changing state to the smallest consumer before considering memoization. Stable parent content can be lifted and passed as children.
- Avoid `memo`, `useMemo`, and `useCallback` unless identity or computation has a demonstrated consumer or measurable cost.
- Start independent remote work together and await it near the branch that consumes it. Avoid introducing request waterfalls.
- Load heavy optional surfaces on demand when they sit behind a dialog, tab, command, or feature activation.
- Use narrow selectors or field-level atoms for broad stores and subscriptions. Do not optimize simple primitive expressions merely for stylistic consistency.

<a id="sk-how-to-write-component--references-state-md"></a>
### ═══ how-to-write-component · references/state.md ═══

# Component State And URL Ownership

Read this document when a change involves Jotai, form drafts, route identity, shared client state, or local persistence.

## Choose The Owner

- Keep synchronous state local when one component owns it: dialog and menu state, confirmations, field drafts, and local selections usually belong to the component or DOM.
- Use feature-scoped Jotai when siblings need one source of truth, values drive other atoms, or a scoped workflow must preserve state across hidden or unmounted steps.
- Keep server and cache state in TanStack Query. Use existing feature stores for complex, high-frequency interaction state such as workflow canvas drag, resize, and runtime panels.
- Use feature-owned storage only for low-frequency client preferences, dismissed notices, and UI defaults. Live application state does not belong in local storage.

## Forms And Sessions

- Follow the [form contract] for field controlledness and the [overlay contract] for Root/content mounting and state lifetime. These primitive contracts also apply when reviewing a consumer.
- Choose the Web draft owner from the required lifetime. Keep mounted-session drafts in the content owner; start with the lowest shared React owner when another component needs the draft or it must survive unmounting. Use feature-scoped atoms only when their coordination or persistence contract is needed.
- For query-backed defaults, establish the form session after the required defaults are available. `defaultValue` initializes the current mount; a stable semantic identity key may create a fresh snapshot when the represented identity changes. Do not use a generated key as a routine reset command.
- Keep validation, source priority, fallback behavior, dirty checks, and payload assembly in the workflow that owns submission.
- Derive booleans, disabled flags, default tabs, and loading labels from current state. Do not mirror one value into competing prop, default, and local sources; controlled state alone is not a competing-source defect.
- Do not use local state to fake server data or generated contract fields, or connect a feature mock shell to an unrelated API before its actual contract is confirmed.

## Route And URL State

- Treat `useParams`, route arguments, and `nuqs` as the owners of URL identity and updates.
- Hydrate a primitive atom at the route or surface boundary only when query atoms or shared derived atoms require route identity. Keep URL writes in route and query-state APIs.
- Within one route-owned feature, choose one route-identity source. Do not hydrate route identity into atoms while also threading the same ID through multiple component layers.
- Put shareable filters, tabs, selected panels, pagination, and search state in the URL. Keep one-shot navigation signals and transient UI state out of persistent subscriptions.

## Jotai And Query

- A Jotai-backed feature may keep one feature-local state module ordered by dependency: types and constants, primitives, query atoms, query-data derivations, business facts, commands, mutations, submission orchestration, and provider exports.
- Use `atomWithQuery` or `atomWithMutation` for async work driven by atom state. Do not hand-roll loading, error, or in-flight state for atom-orchestrated work.
- Use field-specific derived atoms for query results. `jotai-tanstack-query` does not provide TanStack Query tracked properties, so reading a whole query atom subscribes to the entire observer result.
- Leave query and mutation atoms unscoped so they retain the shared QueryClient cache. Scope resettable primitives and hydration tuples; scope a derived atom only when all dependencies should be private to the surface.
- Use non-null lazy primitives for values always hydrated by a scope provider. Name derived atoms as business facts and write atoms as user or workflow commands.
- Keep independent dialog lifecycles separate. A scoped open-state atom is acceptable only when composed sibling surfaces would otherwise pass confusing lifecycle props through unrelated owners.

## Persistence

- Use feature-owned storage modules built on `createLocalStorageState`; callers should not scatter direct storage access or raw keys.
- Persist high-frequency interaction state only on commit or after updates settle.
- Do not add ad hoc global event listeners for shared state. Centralize subscriptions through the owning atom, store, or subscription hook.

[form contract]: ../../../../packages/dify-ui-docs/content/guides/forms/index.mdx
[overlay contract]: ../../../../packages/dify-ui-docs/content/guides/overlays/index.mdx

