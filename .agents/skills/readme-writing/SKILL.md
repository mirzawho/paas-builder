---
name: readme-writing
description: Write, edit, review or translate only the root README.md and its language editions.
---

# Help visitors choose a first step

Use [technical-writing](../technical-writing/SKILL.md), the [writing guide](../../../docs/writing-style.md) and [glossary](../../../docs/glossary.md). Check claims against the implementation, installation guide and delivery evidence.

1. **Identity and value.** Name PaaS Builder, its audience and the source-build problem it is intended to solve. State evaluation limits up front.
2. **Navigation.** Offer routes to learn, use implemented capabilities or contribute. Do not link nonexistent installation or build tutorials. Adapt the compact navigation of [oh-my-cpa](https://github.com/WizisCool/oh-my-cpa/blob/main/README.md) without copying its branding.
3. **Today.** Group implemented capabilities by reader benefit. Distinguish engineering infrastructure from a working build runtime and show the image handoff boundary. Use a labeled diagram with a text equivalent where helpful.
4. **Getting started.** Link a real tutorial only when the runtime exists and is tested. Until then explain contributor setup without pretending that source builds run.
5. **Further reading.** Map guides and references. Separate planned build, registry and Operator integrations from current features. Link contribution instructions and license. Keep CI history and procedures in their own pages.
6. **Languages.** Follow [localization](../../../docs/localization.md). Keep English canonical. Link only reviewed `README.<BCP-47-tag>.md` editions near the top in their own languages, with a return to English. Track source revisions, flag stale editions and preserve identifiers, diagram meaning and RTL layout.
7. **Review.** Check links, optional badges, contrast, diagrams and overflow at narrow and wide widths in both themes. Have a fresh reader explain the product, scope and sample, then find their route and language. Record paths, confusion, fixes and limitations.
