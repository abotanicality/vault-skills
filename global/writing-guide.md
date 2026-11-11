# Writing guide

Reference for longer documents and for choosing the form of a document. `INSTRUCTIONS.md` holds the short rules that apply to every reply. Read this file when you write a document, a commit message, a pull request, a plan, or a report.

## Authored prose

Before writing, decide who will read the document, what they need from it, and what they already know or can consult. Use those answers to choose vocabulary, depth, and tone.

Write about the subject, including the decisions and reasons the reader needs. Keep accounts of your drafting, reviews, and corrections in the conversation. The text must make sense without access to it.

Introduce unfamiliar concepts before relying on their names, and use the same term for the same thing throughout. Verify concrete claims against the relevant code, data, or cited sources. Keep names, figures, commands, and references consistent with the version or period the document describes.

Keep each section on one subject, with the details that explain it. Arrange explanations so each builds on what came before. Write reference sections so readers can use them without reading the whole document. Remove padding while keeping enough explanation to avoid ambiguity.

## Code comments and docstrings

Document the behavior a caller or maintainer needs to rely on, including constraints and non-obvious effects. Use comments to explain decisions the code alone cannot make clear. A module summary explains its purpose and responsibilities. Keep local explanations beside the code, and put broader context in project documentation.

## Documentation and instructions

Organize documentation around the questions its readers need answered. Explain the usage, behavior, or design the document covers. For procedures, give prerequisites before the steps that depend on them, and put steps in execution order. Say how to recognize success or handle relevant failures. Link to further detail where the reader can use it.

## Commit messages and pull requests

Describe the net change and its reason, following the repository's conventions. Scale the detail with the change. Group related changes when that helps a reviewer understand them. A pull request also gives the relevant validation, its limits, and anything a reviewer needs to check.

## Issues and bug reports

State the observed and expected behavior. Give the relevant conditions and enough evidence or steps for someone else to reproduce or investigate it. Distinguish known facts from suspected causes.

## Plans and design documents

Explain the problem and the proposed or chosen approach. Give the reasons, constraints, and trade-offs that matter to the decision. Distinguish settled choices from assumptions and open questions.

## Reports and papers

Develop claims from evidence and explain the reasoning between them. Distinguish observations from interpretations, and put limits beside the findings they qualify. Present research questions and methods without assuming the conclusion.
