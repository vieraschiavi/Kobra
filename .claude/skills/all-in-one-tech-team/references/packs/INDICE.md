# Índice de los packs (módulos 20 a 28)

Una fila por sub-skill, con su descripción original, el tomo y la línea donde empieza. Se lee
SOLO esa sección (Read con offset en esa línea). Rutas relativas a `references/packs/`.

## superpowers — Superpowers (Jesse Vincent)

| Sub-skill | Grupo | Para qué (descripción original) | Dónde |
|---|---|---|---|
| brainstorming | — | You MUST use this before any creative work - creating features, building components, adding functionality, modifying behavior, or planning anything new, in software or out of it (a talk, a business, a renovation). | `superpowers/tomo-1.md` línea 24 |
| diagnosing-superpowers | — | Use when a superpowers session went wrong and your human partner wants to know why — repeated work, ignored plans, stumbles, poor results, a skill that didn't fire, "it took too long", "why is it so expensive", "what is it doing" — or wa… | `superpowers/tomo-1.md` línea 686 |
| dispatching-parallel-agents | — | Use when facing 2+ independent tasks that can be worked on without shared state or sequential dependencies | `superpowers/tomo-1.md` línea 1670 |
| executing-plans | — | Use when executing an implementation plan in the current session as the implementer yourself — your human partner chose inline execution, or no subagent tool is available | `superpowers/tomo-1.md` línea 1850 |
| finishing-a-development-branch | — | Use when implementation is complete, all tests pass, and you need to decide how to integrate the work | `superpowers/tomo-1.md` línea 2187 |
| receiving-code-review | — | Use when receiving code review feedback, before implementing suggestions, especially if feedback seems unclear or technically questionable - requires technical rigor and verification, not performative agreement or blind implementation | `superpowers/tomo-1.md` línea 2425 |
| requesting-code-review | — | Use when completing tasks, implementing major features, or before merging to verify work meets requirements | `superpowers/tomo-1.md` línea 2643 |
| subagent-driven-development | — | Use when executing implementation plans with independent tasks in the current session | `superpowers/tomo-1.md` línea 2954 |
| systematic-debugging | — | Use when encountering any bug, test failure, or unexpected behavior, before proposing fixes | `superpowers/tomo-1.md` línea 4036 |
| test-driven-development | — | Use when implementing any feature or bugfix, before writing implementation code | `superpowers/tomo-1.md` línea 4754 |
| using-git-worktrees | — | Use when starting feature work that needs isolation from current workspace or before executing implementation plans - ensures an isolated workspace exists via native tools or git worktree fallback | `superpowers/tomo-1.md` línea 5300 |
| using-superpowers | — | Use when starting any conversation - establishes how to find and use skills, requiring skill invocation before ANY response including clarifying questions | `superpowers/tomo-1.md` línea 5480 |
| verification-before-completion | — | Use when about to claim work is complete, fixed, or passing, before committing or creating PRs - requires running verification commands and confirming output before making any success claims; evidence before assertions always | `superpowers/tomo-1.md` línea 5923 |
| writing-plans | — | Use when you have a spec or requirements for a multi-step task, before touching code | `superpowers/tomo-1.md` línea 6056 |
| writing-skills | — | Use when creating new skills, editing existing skills, or verifying skills work before deployment | `superpowers/tomo-1.md` línea 6273 |

## matt-pocock — Skills de Matt Pocock

| Sub-skill | Grupo | Para qué (descripción original) | Dónde |
|---|---|---|---|
| ask-matt | ingeniería | Ask which skill or flow fits your situation. A router over the skills in this repo. | `matt-pocock/tomo-1.md` línea 49 |
| code-review | ingeniería | Review the changes since a fixed point (commit, branch, tag, or merge-base) along two axes: Standards (does the code follow this repo's documented coding standards?) and Spec (does the code match what the originating issue/spec asked for… | `matt-pocock/tomo-1.md` línea 220 |
| codebase-design | ingeniería | Shared vocabulary for designing deep modules. Use when the user wants to design or improve a module's interface, find deepening opportunities, decide where a seam goes, make code more testable or AI-navigable, or when another skill needs… | `matt-pocock/tomo-1.md` línea 323 |
| diagnosing-bugs | ingeniería | Diagnosis loop for hard bugs and performance regressions. Use when the user says "diagnose"/"debug this", or reports something broken/throwing/failing/slow. | `matt-pocock/tomo-1.md` línea 542 |
| domain-modeling | ingeniería | Build and sharpen a project's domain model. Use when discussing codebase terminology, writing or editing a GLOSSARY.md, or recording or editing an ADR. | `matt-pocock/tomo-1.md` línea 695 |
| grill-with-docs | ingeniería | A relentless interview to sharpen a plan or design, which also creates docs (ADR's and glossary) as we go. | `matt-pocock/tomo-1.md` línea 904 |
| implement | ingeniería | Implement a piece of work based on a spec or set of tickets. | `matt-pocock/tomo-1.md` línea 925 |
| implement-spec | ingeniería | Implement the result of /to-spec and /to-tickets in code. | `matt-pocock/tomo-1.md` línea 956 |
| improve-codebase-architecture | ingeniería | Scan a codebase for deepening opportunities, present them as a visual HTML report, then grill through whichever one you pick. | `matt-pocock/tomo-1.md` línea 1012 |
| pr | ingeniería | Use when writing a PR body. | `matt-pocock/tomo-1.md` línea 1225 |
| prototype | ingeniería | Build a throwaway prototype to answer a design question. Use when the user wants to sanity-check whether a state model or logic feels right, or explore what a UI should look like. | `matt-pocock/tomo-1.md` línea 1417 |
| research | ingeniería | Investigate a question against high-trust primary sources and capture the findings as a Markdown file in the repo. Use when the user wants a topic researched, docs or API facts gathered, or reading legwork delegated to a background agent. | `matt-pocock/tomo-1.md` línea 1646 |
| retro | ingeniería | Conduct a retrospective on a coding session. | `matt-pocock/tomo-1.md` línea 1672 |
| setup-matt-pocock-skills | ingeniería | Configure this repo for the engineering skills: set up its issue tracker, triage label vocabulary, and domain doc layout. Run once before first use of the other engineering skills. | `matt-pocock/tomo-1.md` línea 1730 |
| tdd | ingeniería | Test-driven development. Use when the user wants to build features or fix bugs test-first, mentions "red-green-refactor", or wants integration tests. | `matt-pocock/tomo-1.md` línea 2083 |
| to-spec | ingeniería | Turn the current conversation into a spec and publish it to the project issue tracker: no interview, just synthesis of what you've already discussed. | `matt-pocock/tomo-1.md` línea 2281 |
| to-tickets | ingeniería | Break a plan, spec, or the current conversation into a set of tracer-bullet tickets, each declaring its blocking edges, published to the configured tracker (edges as text in one file per ticket locally, or native blocking links on a real… | `matt-pocock/tomo-1.md` línea 2370 |
| triage | ingeniería | Move issues and external PRs through a state machine of triage roles, categorise, verify, grill if needed, and write agent-ready briefs. | `matt-pocock/tomo-1.md` línea 2489 |
| wayfinder | ingeniería | Plan a huge chunk of work (more than one agent session can hold) as a shared map of decision tickets on your issue tracker, and resolve them one at a time until the way to the destination is clear. | `matt-pocock/tomo-1.md` línea 2937 |
| wizard | ingeniería | Generate an interactive bash wizard that walks a human through steps only they can perform. Use when provisioning infrastructure, setting up credentials or CI secrets, walking an unfamiliar third-party dashboard, or running a one-off mig… | `matt-pocock/tomo-1.md` línea 3079 |
| grill-me | productividad | A relentless interview to sharpen a plan or design. | `matt-pocock/tomo-1.md` línea 3138 |
| grilling | productividad | Grill the user relentlessly about a plan, decision, or idea. Use when the user wants to stress-test their thinking, or uses any 'grill' trigger phrases. | `matt-pocock/tomo-1.md` línea 3159 |
| handoff | productividad | Compact the current conversation into a handoff document for another agent to pick up. | `matt-pocock/tomo-1.md` línea 3203 |
| teach | productividad | Teach the user a new skill or concept, within this workspace. | `matt-pocock/tomo-1.md` línea 3235 |
| to-questionnaire | productividad | Turn a decision you can't fully answer into a questionnaire for someone else to fill in. | `matt-pocock/tomo-1.md` línea 3512 |
| wait-what | productividad | Stop. That last message did not land: re-pitch it. | `matt-pocock/tomo-1.md` línea 3580 |
| writing-for-agents | productividad | Writing documents for agents. Use when creating or editing skills, or modifying AGENTS.md or CLAUDE.md. | `matt-pocock/tomo-1.md` línea 3601 |
| git-guardrails-claude-code | varios | Set up Claude Code hooks to block dangerous git commands (push, reset --hard, clean, branch -D, etc.) before they execute. Use when user wants to prevent destructive git operations, add git safety hooks, or block git push/reset in Claude… | `matt-pocock/tomo-1.md` línea 3723 |
| migrate-to-shoehorn | varios | Migrate test files from `as` type assertions to @total-typescript/shoehorn. Use when user mentions shoehorn, wants to replace `as` in tests, or needs partial test data. | `matt-pocock/tomo-1.md` línea 3833 |
| scaffold-exercises | varios | Create exercise directory structures with sections, problems, solutions, and explainers that pass linting. Use when user wants to scaffold exercises, create exercise stubs, or set up a new course section. | `matt-pocock/tomo-1.md` línea 3965 |
| setup-pre-commit | varios | Set up Husky pre-commit hooks with lint-staged (Prettier), type checking, and tests in the current repo. Use when user wants to add pre-commit hooks, set up Husky, configure lint-staged, or add commit-time formatting/typechecking/testing. | `matt-pocock/tomo-1.md` línea 4085 |
| chief-of-staff | en desarrollo (el autor no las cerró) | Delegate the work to fresh subagents and remember what it taught you in a dated wiki, so the next session picks up the thread. | `matt-pocock/tomo-1.md` línea 4190 |
| claude-handoff | en desarrollo (el autor no las cerró) | Hand the current conversation off to a fresh background agent that picks up the work immediately. | `matt-pocock/tomo-1.md` línea 4259 |
| loop-me | en desarrollo (el autor no las cerró) | Grill me about specs for the workflows I want to build, within this workspace. | `matt-pocock/tomo-1.md` línea 4291 |
| perfect-docs | en desarrollo (el autor no las cerró) | The target state for a library's documentation site: quick starts, Learn, Guides and Reference, one home per fact, concepts taught in learning-graph order, every code example checked against the source, every export covered, rigorous cro… | `matt-pocock/tomo-1.md` línea 4337 |
| setup-ts-deep-modules | en desarrollo (el autor no las cerró) | Wire dependency-cruiser into a TypeScript repo so each package is a deep module, with implementation hidden in subfolders and reachable only through its entry-point files. User-invoked. | `matt-pocock/tomo-1.md` línea 4585 |
| software-factory | en desarrollo (el autor no las cerró) | Shared language for designing a software factory: the tasks it runs and the services it plugs into. | `matt-pocock/tomo-1.md` línea 4702 |
| writing-beats | en desarrollo (el autor no las cerró) | Writing, exploit; assemble raw material into a journey of beats, grounding each term before a beat leans on it. | `matt-pocock/tomo-1.md` línea 5256 |
| writing-fragments | en desarrollo (el autor no las cerró) | Writing, explore: mine raw fragments, no structure yet. | `matt-pocock/tomo-1.md` línea 5337 |
| writing-shape | en desarrollo (el autor no las cerró) | Writing, exploit: shape raw material into an article, paragraph by paragraph. | `matt-pocock/tomo-1.md` línea 5430 |

## marketing — Marketing Skills (Corey Haines)

| Sub-skill | Grupo | Para qué (descripción original) | Dónde |
|---|---|---|---|
| ab-testing | — | When the user wants to plan, run, or read A/B tests, or asks a judgement call on one: is the result real, can we stop, which version won, is this worth testing at all: sample size, duration, significance, hypotheses, and experiment backl… | `marketing/tomo-1.md` línea 14 |
| ad-creative | — | When the user wants to write or judge ad creative, or asks which ad, hook, or angle to run or kill: headlines, primary text, and variations for Google, Meta, LinkedIn, and TikTok, fresh angles when creative fatigues. Test hypotheses name… | `marketing/tomo-1.md` línea 955 |
| ads | — | When the user wants to plan, run, or fix paid ads on Google, Meta, and LinkedIn, or asks a judgement call on them: are ads worth it, which channel or budget split, why CPA rose, kill or keep a campaign. End with facts, hypotheses, and mi… | `marketing/tomo-1.md` línea 3825 |
| ai-seo | — | When the user wants to get cited and recommended in AI answers (ChatGPT, Perplexity, AI Overviews), or asks why AI cites a competitor, which content gets cited, or whether llms.txt or a page format is worth it: AEO, GEO, AI visibility, a… | `marketing/tomo-1.md` línea 6566 |
| analytics | — | When the user wants to set up or audit analytics, or asks whether a metric or number is calculated right, what to track, or how to name events: tracking plans, GA4, GTM, Mixpanel, PostHog, UTMs. Rate metrics divide matching closed window… | `marketing/tomo-1.md` línea 8866 |
| aso | — | When the user wants to audit or optimize an App Store or Google Play listing, or asks which title, keywords, or screenshots to pick or why downloads are low: subtitle, description, ratings, and comparing listings with competitors. | `marketing/tomo-2.md` línea 19 |
| attribution | — | When the user wants to work out which marketing drives revenue, or asks whether a channel is really working, which numbers to trust, or how to credit podcasts and dark social: attribution models, platforms that over-claim, MMM, increment… | `marketing/tomo-2.md` línea 1184 |
| churn-prevention | — | When the user wants to reduce churn, or asks why customers cancel, whether to offer a discount or pause: cancellation flows, exit surveys, save offers, dunning and failed-payment recovery. For win-back emails, see emails. For in-app upgr… | `marketing/tomo-2.md` línea 1957 |
| co-marketing | — | When the user wants co-marketing partners or joint campaigns, or asks whether a partner fits, a size mismatch matters, or how to split work and leads: integration partners, cross-promotion, co-branded content, joint webinars. For referra… | `marketing/tomo-2.md` línea 3147 |
| cold-email | — | When the user wants to write or run B2B cold outbound, or asks whether an opener, reason to reach out, or email works or why nobody replies: cold emails, follow-ups, sending domains, deliverability, LinkedIn, cadences. Send from secondar… | `marketing/tomo-2.md` línea 3576 |
| community-marketing | — | When the user wants to build or grow an online community, or asks whether a community is worth it, where to host it, or why members stay quiet: Discord, Slack, forums, participation, community-led growth, advocates. For referral programs… | `marketing/tomo-2.md` línea 5137 |
| competitor-profiling | — | When the user wants to research competitors into dated profiles, or asks what a rival charges, claims, or is doing, or whether a conclusion about them is fair: positioning, pricing, features, reviews, SEO, observed facts kept apart from… | `marketing/tomo-2.md` línea 5394 |
| competitors | — | When the user wants to create or audit comparison and alternative pages ('X vs Y', 'X alternative', 'best X alternatives'), or asks what a public page may say about a competitor: page formats, fair claims, and outdated pages. For researc… | `marketing/tomo-2.md` línea 6341 |
| content-strategy | — | When the user wants to plan content, or asks which topic or piece to prioritize, what to write about, or why posts bring no customers: topic clusters, editorial calendars, roadmaps tied to customers and search. For writing pieces, see co… | `marketing/tomo-2.md` línea 7155 |
| conversion-tracking | — | When the user wants to set up, audit, or fix conversion tracking to Google Ads, Meta, GA4, LinkedIn, and TikTok, or asks why conversions are missing or doubled: GTM, pixels, CAPI, Enhanced Conversions, offline imports. Fire on confirmed… | `marketing/tomo-2.md` línea 7900 |
| copy-editing | — | When the user wants to edit, tighten, proofread, or refresh existing copy, or asks whether to keep, cut, or change a line in it, without rewriting from scratch. Every edit removes AI tells: 'it's not X, it's Y' reveals, 'no X, no Y, no Z… | `marketing/tomo-3.md` línea 24 |
| copywriting | — | When the user wants to write or rewrite page copy (homepage, landing, pricing, feature), or asks which headline, promise, or message to lead with. Diagnoses the input first (blank brief, real voice, or point edit) and changes only what i… | `marketing/tomo-3.md` línea 1110 |
| cro | — | When the user wants more conversions from a page or form, or asks why a page isn't converting, what to change first, or whether to add or remove a field or element: landing and pricing pages, lead forms, or a URL shared for feedback. For… | `marketing/tomo-3.md` línea 2517 |
| customer-research | — | When the user wants to run or synthesize customer research, or asks what customer quotes, reviews, or feedback really mean, what is safe to conclude, and what to ask next: interviews, surveys, voice of customer, personas, JTBD, mining Re… | `marketing/tomo-3.md` línea 3409 |
| directory-submissions | — | When the user wants to list a product in startup, SaaS, AI, MCP, and review directories, or asks which directories are worth it or whether listings are working: Product Hunt, G2, Capterra, AlternativeTo, MCP registries, awesome lists, an… | `marketing/tomo-3.md` línea 4318 |
| emails | — | When the user wants to create or improve automated email sequences, or asks what to send, when, or whether an email or flow is working: welcome, onboarding, nurture, and win-back flows. No AI tells like 'it's not X, it's Y', 'no X, no Y,… | `marketing/tomo-3.md` línea 5759 |
| events | — | When the user wants to plan, run, sponsor, or speak at events, or asks whether an event or booth is worth the money: webinars, conferences, booths, meetups, show-up rates, and follow-up into pipeline. For launches, see launch. For joint… | `marketing/tomo-3.md` línea 7039 |
| free-tools | — | When the user wants to plan or build a free tool as marketing, or asks whether a tool idea is worth building or which one to pick: calculators, graders, generators, and other interactive tools for leads, SEO, and links. For downloadable… | `marketing/tomo-3.md` línea 7484 |
| image | — | When the user wants to create, generate, edit, or optimize marketing images, or asks which approach to take (generate, design, or photograph): blog heroes, social graphics, product mockups, banners, OG images. For ad images, see ad-creat… | `marketing/tomo-3.md` línea 7952 |
| influencer-marketing | — | When the user wants creator, influencer, or ambassador partnerships, or asks which creators fit, what to pay, which rights to buy, or whether a sponsorship worked: vetting, contracts, briefs, UGC, newsletter and podcast sponsorships, FTC… | `marketing/tomo-3.md` línea 8553 |
| launch | — | When the user wants to plan a product or feature launch, or asks whether it's ready, when to announce, or how to get noticed: Product Hunt, beta and early access, waitlists, release go-to-market, launch checklists, release notes. For mar… | `marketing/tomo-3.md` línea 9153 |
| lead-magnets | — | When the user wants to plan or improve a lead magnet, or asks what to give away for emails or how much to ask in return (gating, form fields): checklists, templates, ebooks, gated guides, content upgrades. For interactive tools, see free… | `marketing/tomo-3.md` línea 9763 |
| link-building | — | When the user wants backlinks and mentions that lift rankings and AI citations, or asks how to get sites to link, whether a link tactic is safe, or where to buy placements: link gaps, unlinked mentions, broken links, guest posts, link ma… | `marketing/tomo-3.md` línea 10707 |
| marketing-council | — | When the user wants several expert takes on a marketing decision, or asks what a famous marketer would say about it: a simulated board (Seth Godin, David Ogilvy, April Dunford, Byron Sharp, and more), each grounded in their documented fr… | `marketing/tomo-3.md` línea 11214 |
| marketing-ideas | — | When the user wants marketing ideas or growth tactics for a software product, or asks what to try to get attention or the next customers with little time or budget, or after the obvious channels. Draws on a library of 139 ideas. For a sp… | `marketing/tomo-3.md` línea 12015 |
| marketing-loops | — | When the user wants a recurring marketing job an AI agent runs on a cadence or trigger, or asks what a weekly or daily automated check should do, remember, and when it should stop: SEO and ads checks, churn watches, outbound triage. For… | `marketing/tomo-4.md` línea 19 |
| marketing-plan | — | When the user wants a full marketing or go-to-market plan for a client, an advised company, or their own product, or asks how to sequence or prioritize several initiatives with a fixed team and budget: channels, budget, team, goals acros… | `marketing/tomo-4.md` línea 1625 |
| marketing-psychology | — | When the user wants to apply psychology to marketing, or asks why buyers behave or value things as they do, or whether a persuasion tactic is honest: biases, mental models, anchoring, social proof, scarcity, loss aversion, framing. For a… | `marketing/tomo-4.md` línea 6394 |
| offers | — | When the user wants to design or improve the offer itself, or asks why it isn't selling or how to add urgency honestly: value stacking, bonuses, guarantees, scarcity, payment plans, upsells. Best for services, courses, coaching, and high… | `marketing/tomo-4.md` línea 6863 |
| onboarding | — | When the user wants better onboarding and activation, or asks why new users don't stick or what the first session should do: first-run experience, aha moments, checklists, empty states, time to value. For the signup flow itself, see sign… | `marketing/tomo-4.md` línea 8477 |
| paywalls | — | When the user wants to create or improve in-app paywalls and upgrade moments, or asks when or how hard to ask free users to pay (after they've seen value): upgrade screens, upsell modals, feature gates, limit-reached and trial-expired sc… | `marketing/tomo-4.md` línea 9146 |
| popups | — | When the user wants to create or improve popups, modals, slide-ins, sticky bars, and banners, or asks whether one will help or annoy and when to show it: exit intent, email capture, scroll and time triggers, announcements. For forms and… | `marketing/tomo-4.md` línea 9637 |
| pricing | — | When the user wants to set pricing and packaging, or asks what to charge, whether to raise prices, or how to move existing customers: tiers, value metrics, per-seat vs usage, freemium and trials, willingness to pay, pricing pages. For in… | `marketing/tomo-4.md` línea 10104 |
| product-marketing | — | When the user wants to create or update the product marketing context doc (.agents/product-marketing.md), or asks what belongs in it or whether positioning or ICP is clear enough: product, ICP, positioning, competitors, customer language… | `marketing/tomo-4.md` línea 10986 |
| programmatic-seo | — | When the user wants SEO pages at scale from templates and data, or asks whether a page set will rank or look thin: location, integration, comparison, directory, and '[X] for [Y]' pages, each useful rather than thin. For SEO audits, see s… | `marketing/tomo-4.md` línea 11428 |
| prospecting | — | When the user wants to find and qualify prospects for outbound, or asks who to target first, which signal to prioritize, or where to spot buyers with the problem: buying signals, enrichment, verification, account research. Verify emails… | `marketing/tomo-5.md` línea 13 |
| public-relations | — | When the user wants press and media coverage, or asks what to say to a reporter, whether a story is newsworthy, or how to handle a crisis: pitches, press releases, media lists, HARO, op-eds, podcast guest prep, newsjacking (public relati… | `marketing/tomo-5.md` línea 2015 |
| referrals | — | When the user wants referral and affiliate programs or word of mouth, or asks what to reward, how much to pay, or which loop to start with: refer-a-friend incentives, commissions and payouts, partner programs, 'made with' badges, review… | `marketing/tomo-5.md` línea 3810 |
| reverse-engineer-marketing | — | When the user wants to know how another company grew and what to copy, or asks what a competitor did and when: a dated log of their moves against their traffic from public data, archives, job posts, reviews, and their funnel, compared wi… | `marketing/tomo-5.md` línea 4827 |
| revops | — | When the user wants to design revenue operations, or asks when a lead is ready for sales or why sales and marketing disagree on lead quality: lifecycle stages, MQL and SQL, scoring, routing, handoff, pipeline stages, CRM automation. For… | `marketing/tomo-6.md` línea 18 |
| sales-enablement | — | When the user wants sales collateral, or asks what to give a champion or rep, or how to answer an objection or make the case: decks, one-pagers, objection handling, demo scripts, talk tracks, battle cards, proposals, win-loss. For public… | `marketing/tomo-6.md` línea 1511 |
| schema | — | When the user wants to add, fix, or validate schema markup (JSON-LD), or asks which type fits a page or whether some markup is allowed: product, review, recipe, FAQ, rich result eligibility (FAQ no longer earns Google rich results), Sear… | `marketing/tomo-6.md` línea 3225 |
| seo-audit | — | When the user wants to audit or diagnose SEO, or asks why traffic dropped, a page won't rank, or whether a setup like canonicals, hreflang, or redirects is right: technical SEO, indexing, Google updates, on-page and titles, Core Web Vita… | `marketing/tomo-6.md` línea 3827 |
| signup | — | When the user wants better signup, registration, and trial start flows, or asks which fields or steps to cut or whether to require a card: SSO and drop-off before an account exists. For what happens after signup, see onboarding. For lead… | `marketing/tomo-6.md` línea 5124 |
| site-architecture | — | When the user wants to plan or restructure a website, or asks which pages they need or where something belongs: hierarchy, navigation, URL structure, internal linking, website builders and migrations. Not XML sitemaps (see seo-audit). Fo… | `marketing/tomo-6.md` línea 5501 |
| sms | — | When the user wants SMS, MMS, or WhatsApp marketing, or asks whether texting is worth it or a message is allowed: abandoned cart, win-back, and promo texts, WhatsApp templates and windows, TCPA and A2P 10DLC compliance, SMS vs email. For… | `marketing/tomo-6.md` línea 6794 |
| social | — | When the user wants organic social content for LinkedIn, X, Instagram, TikTok, or Facebook, or asks what to post, which format to favor, or from which account: posts, threads, carousels, short-form video scripts, calendars, build-in-publ… | `marketing/tomo-6.md` línea 8244 |
| video | — | When the user wants to create video with AI tools or code, or asks which approach to use (screen recording, AI avatar, generated, or templated) or how to make videos repeatably: product demos, AI generation (Veo, Sora, HeyGen), programma… | `marketing/tomo-6.md` línea 10747 |

## ui-ux-pro-max — UI UX Pro Max (Next Level Builder)

| Sub-skill | Grupo | Para qué (descripción original) | Dónde |
|---|---|---|---|
| banner-design | — | Design banners for social media, ads, website heroes, creative assets, and print. Multiple art direction options with optional generated or supplied visuals. Actions: design, create, generate banner. Platforms: Facebook, Twitter/X, Linke… | `ui-ux-pro-max/tomo-1.md` línea 16 |
| brand | — | Brand voice, visual identity, messaging frameworks, asset management, brand consistency. Activate for branded content, tone of voice, marketing assets, brand compliance, style guides. | `ui-ux-pro-max/tomo-1.md` línea 297 |
| design | — | Comprehensive design skill: brand identity, design tokens, UI styling, logo generation (55 styles, Gemini, Atlas Cloud, MuAPI, or UberLLM AI), corporate identity program (50 deliverables, CIP mockups), HTML presentations (Chart.js), bann… | `ui-ux-pro-max/tomo-1.md` línea 2303 |
| design-system | — | Token architecture, component specifications, and slide generation. Three-layer tokens (primitive→semantic→component), CSS variables, spacing/typography scales, component specs, strategic slide creation. Use for design tokens, systematic… | `ui-ux-pro-max/tomo-1.md` línea 5043 |
| slides | — | Create strategic HTML presentations with Chart.js, design tokens, responsive layouts, copywriting formulas, and contextual slide strategies. | `ui-ux-pro-max/tomo-1.md` línea 6925 |
| ui-styling | — | Create beautiful, accessible user interfaces with shadcn/ui components (built on Radix UI + Tailwind), Tailwind CSS utility-first styling, and canvas-based visual designs. Use when building user interfaces, implementing design systems, c… | `ui-ux-pro-max/tomo-1.md` línea 7621 |
| ui-ux-pro-max | — | UI/UX design intelligence for web, mobile, and desktop. This skill should be used when designing, building, reviewing, or fixing interfaces, including pages, components, design systems, accessibility, interaction, responsive layout, typo… | `ui-ux-pro-max/tomo-1.md` línea 10915 |

## graphify — Graphify (Graphify Labs)

| Sub-skill | Grupo | Para qué (descripción original) | Dónde |
|---|---|---|---|
| graphify | — | Use for any question about a codebase, its architecture, file relationships, or project content — especially when graphify-out/ exists, where the existing graph should answer the question before any raw file search. Turns any input (code… | `graphify/tomo-1.md` línea 10 |

## rea — REA · Reverse Engineer Anything (morluto)

| Sub-skill | Grupo | Para qué (descripción original) | Dónde |
|---|---|---|---|
| reverse-engineer-anything | — | Reverse engineer native, managed, Electron/JavaScript, packaged, firmware, and browser targets with REA, and build agent environments (AgentEnv bundles) of web applications from a live instance or a capture, and of Linux desktop apps wit… | `rea/tomo-1.md` línea 16 |
| rea-analysis-optimization | para desarrollar el propio REA | Optimize REA providers and shared analysis workflows for agent context, latency, CPU, and memory while preserving correctness and Evidence. Use for analysis bottlenecks and cache or query design; CI/test-suite optimization belongs to rea… | `rea/tomo-1.md` línea 4357 |
| rea-artifact-format | para desarrollar el propio REA | Add or change a file format that inspect_artifact recognizes and extract_artifact extracts, such as a firmware image, ROM or compiled program container; not for provider-backed native analysis. | `rea/tomo-1.md` línea 4612 |
| rea-bug-fix | para desarrollar el propio REA | Fix a reproduced REA defect at its owning boundary; use when a tool, contract, recovery, lifecycle, or result is wrong, not for new features or suite-wide CI audits. | `rea/tomo-1.md` línea 4669 |
| rea-changelog-update | para desarrollar el propio REA | Prepare or rewrite REA release changelogs and GitHub release notes from pinned Git history, with verified contributor thanks and Release Please synchronization. | `rea/tomo-1.md` línea 4749 |
| rea-ci-tests-audit | para desarrollar el propio REA | Audit REA CI and test suites for correctness, fixture drift, false passes, and measured performance; use for suite or workflow investigations and efficiency changes, rather than ordinary feature testing or a single test failure. | `rea/tomo-1.md` línea 4889 |
| rea-tool-design | para desarrollar el propio REA | Audit, investigate, design, or change REA investigation tools, CLI/MCP contracts, provider capabilities, and Evidence semantics. | `rea/tomo-1.md` línea 5100 |

## dify — Dify (LangGenius)

| Sub-skill | Grupo | Para qué (descripción original) | Dónde |
|---|---|---|---|
| difyctl | — | Operate a Dify server, through the dify_* MCP tools when they are available and through difyctl otherwise: find and run any operation, and build, test, publish and change Workflow and Chatflow apps. Use when the task involves Dify apps,… | `dify/tomo-1.md` línea 16 |
| backend-code-review | para desarrollar el propio Dify | Use only when the user explicitly requests a review or audit of backend code under `api/`. Supports pending-change, file-focused, and pasted-diff reviews. Do not use for implementation-only requests, diagnosis without review intent, fron… | `dify/tomo-1.md` línea 678 |
| dify-openspec | para desarrollar el propio Dify | Use when proposing, implementing, or verifying observable behavior changes in Dify capabilities covered by OpenSpec, or when editing OpenSpec artifacts. Do not require an OpenSpec change for implementation-only refactors. | `dify/tomo-1.md` línea 733 |
| e2e-cucumber-playwright | para desarrollar el propio Dify | Use when writing, changing, or reviewing Cucumber and Playwright tests under `e2e/`, including feature files, step definitions, support code, scenario tags, locators, and assertions. Do not use for Vitest, React Testing Library, backend… | `dify/tomo-1.md` línea 763 |
| frontend-data-fetching | para desarrollar el propio Dify | Use when writing, migrating, or reviewing frontend API calls, TanStack Query hooks (useQuery, useSuspenseQuery, useInfiniteQuery, useMutation), queryOptions/infiniteOptions, consoleQuery/consoleClient, webAppQuery/webAppClient, marketpla… | `dify/tomo-1.md` línea 1010 |
| frontend-testing | para desarrollar el propio Dify | Use when writing or changing Vitest or React Testing Library tests under `web/` or `packages/dify-ui/`, or when the user explicitly requests frontend test strategy, including evaluation of an existing strategy. Do not use for frontend co… | `dify/tomo-1.md` línea 1170 |
| how-to-write-component | para desarrollar el propio Dify | Use when implementing or refactoring React/TypeScript components and the task requires decisions about component ownership, feature boundaries, state, data flow, effects, or interaction ownership. Do not use for review-only requests, tes… | `dify/tomo-1.md` línea 1196 |

## hyperframes — HyperFrames (HeyGen)

| Sub-skill | Grupo | Para qué (descripción original) | Dónde |
|---|---|---|---|
| figma | — | Bring Figma into a HyperFrames video - rendered assets, brand tokens, components, storyboard frames as reconstructed motion (frames read as states, not slides), shaders and connector-assisted motion. Use when the person asks to use a Fig… | `hyperframes/tomo-1.md` línea 13 |
| hyperframes | — | Read first to make, edit, animate or render any video with HyperFrames (HTML rendered to video), including launch films, explainers, music videos, charts, maps, vertical clips, title cards, captions and overlays. Holds the render contrac… | `hyperframes/tomo-1.md` línea 84 |
| hyperframes-cli | — | HyperFrames CLI - scaffold, check frames, edit timelines, preview, render, share and project history; read JSON and recover from failures. | `hyperframes/tomo-1.md` línea 5424 |
| hyperframes-registry | — | About 450 ready-made HyperFrames blocks and components installed as editable source - transitions, overlays, titles, kinetic type, captions, charts, map overlays, 3D, camera moves. Use it before hand-building any named visual (CRT scanli… | `hyperframes/tomo-1.md` línea 6889 |
| media-use | — | Get or make any media for a HyperFrames video - music, sound effects, images, icons, logos, voiceover, avatar and generated video, transcripts, cutouts, colour grades and looks - with HeyGen or free local tools, and mix placed audio. Als… | `hyperframes/tomo-2.md` línea 14 |
| remotion-to-hyperframes | — | Bring existing video code or footage into HyperFrames and verify it frame by frame against the original - Remotion first, also Motion Canvas, Lottie, Three.js, p5.js, canvas or plain HTML/CSS animation, or renders from Manim, After Effec… | `hyperframes/tomo-2.md` línea 3519 |
| reverse-any-video | — | Rebuild any video file as an editable HyperFrames project - motion graphics, talking heads, live action or AI-generated footage - checked against the original frame by frame. Use to reverse, recreate, remake, replicate or copy a video, o… | `hyperframes/tomo-2.md` línea 5544 |
| slideshow | — | Build a HyperFrames slideshow to present live - slides, fragment reveals, branching hotspots and presenter mode with speaker notes, served by `hyperframes present` - or turn an existing page into one. Use when the person wants a deck or… | `hyperframes/tomo-2.md` línea 5804 |
| style-sampling | — | Make a new episode in a proven video style - Collage Explainer, Finance Explainer, Animated Science Explainer, 3D Brand Explainer, 3D True Crime - on the person's topic. Use for "an episode of", "in the style of", "sample this style", 「用… | `hyperframes/tomo-2.md` línea 6903 |

## ai-studio — AI Studio (Scrolltide)

| Sub-skill | Grupo | Para qué (descripción original) | Dónde |
|---|---|---|---|
| scrolltide-ai-studio | — | Build scroll-driven websites (pinned scroll films, layered parallax scenes, paths that draw themselves, sideways reels) starting from the complete source of real Scrolltide builds, styled by Scrolltide's measured house style, and checked… | `ai-studio/tomo-1.md` línea 10 |

## Apoyo (no son sub-skills: las sub-skills lo enlazan)

- `marketing/tomo-7.md` línea 10 — Herramientas del pack Marketing: registro y guía de cada integración (API, MCP, CLI).
