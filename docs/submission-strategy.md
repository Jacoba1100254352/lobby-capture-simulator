# Submission Strategy

## Regulation & Governance

The original article is *When Redirecting Lobbying Changes the Apparent Success of Reform*. The claim concerns the distribution of decision margins. The same reallocation can narrow or widen a reform's advantage depending on how many decisions the spending moves across a cutoff and how many are reversed. The contrast between the portfolio and the separate return assigned to it is the primary mechanism test. The public records constrain interpretation and support no causal calibration.

The named and anonymous Wiley layouts, local article layout and editable manuscript share one argument, reference list and set of generated exhibits. The historical package comparisons appear in supporting information. The [comment sample](../data/replication/comments/README.md) is a separate protocol and data inventory.

## Files for review

The [journal instructions](https://onlinelibrary.wiley.com/page/journal/17485991/homepage/forauthors.html) were available as indexed text on 28 December 2026 UTC. The site declined direct retrieval. Before live submission, re-check the Regulation & Governance author page and current portal. The indexed instructions allow several formats in different sections. The Word version follows the more specific directions for main text, double spacing, page numbering, front matter, references, tables with notes and a figure legend. The title page and supporting information stay separate.

* The editable main file and reviewer documents are under `dist/journal`. Only the anonymous packet and corresponding anonymized data belong with reviewers. The editorial title page, authorization records and attributed code archive stay separate.
* The paper has three tables and one figure. The figure source is `paper/exhibits/Figure_1_reform_effects.svg` and the separate line art is the corresponding PDF. The five supporting tables are numbered S1 through S5. The older six diagnostic plots and the full scenario catalog remain project diagnostics.
* The [inclusive counts](../reports/manuscript-word-counts.csv) include the abstract, main text, references, exhibit contents, captions and notes. Check the separately supplied supporting file as well as the conservative combined total. The preferred article range is 8,000 to 10,000 words and the normal upper limit is 11,000. The abstract limit is 150 words. Include five alphabetized keywords.
* The author must verify identity, affiliation, correspondence, postal and telephone details, acknowledgments, funding, conflicts, data rights and the [AI disclosure](https://www.wiley.com/publishing/article/ai-guidelines). The article describes Codex’s contribution to the argument and separates the simulator output from interpretation. Before submission the author must describe the sources, analyses and text personally checked, how they were checked and what was revised. Keep private details in the editorial workflow. An automated build supplies no human read-through or author certification.

## Builds and distribution

Use `make test`, `make paper-artifacts-check` and the [replication instructions](research/replication-README.md). The `paper-wiley`, `submission-package` and `blinded-review-package-check` targets exercise template and source-package builds. The Wiley template is a local dependency. Keep its files separate from the research archive. The legacy submission and blinded ZIPs are internal build packages that also include editorial or administrative files. They are unsuitable for forwarding wholesale.

The [claim table](../reports/article-claim-evidence.csv), [literature log](research/literature-comparison-2026-12-28.md) and [design record](research/switching-design.md) accompany the article. The release recorded in CITATION.cff predates the paired experiment. A current source commit supplies the inputs for local replication. Approval for contacting a reviewer, depositing an archive and submitting an article are separate decisions for the author.

## Backup Target

Backup journal target: **Interest Groups & Advocacy**.

Retargeting implications:

- Narrow the article around lobbying organizations, funders, and advocacy coalitions.
- Reduce the paper to a focused 7,500-9,000 word actor-centered manuscript.
- Keep no more than six keywords.
- Preserve the separate blinded review package and title page for double-anonymized review.
- Use Harvard-style author-date citations and endnotes rather than footnotes if the paper is moved to this venue.

## Conference Feedback Path

Preferred feedback route: Social Simulation Conference if the active call remains open; otherwise prepare the project for the next IC2S2, APSA, APPAM, or Social Simulation Conference cycle.

The conference version should lead with model architecture, validation design, and reproducibility rather than the full policy-theory argument.

## Why Not ACM First

The Congress Institutional Simulator paper uses ACM because it was framed for ACM Collective Intelligence as a computational framework for legislative design-space search. That paper's `acmart` setup uses anonymous review mode, ACM CCS concepts, ACM keywords, and ACM's author-year reference format. That is appropriate for a computing/collective-intelligence venue where the main contribution is a reusable computational framework for comparing institutional mechanisms.

The Lobby Capture Simulator has a different center of gravity. Its main contribution is a regulatory-governance mechanism argument about lobbying, money in politics, rulemaking, enforcement, dark money, public financing, and channel substitution. Regulation & Governance is therefore a better first target because the likely reviewers are closer to capture theory, public administration, regulation, transparency systems, and institutional reform.

ACM remains a plausible secondary path only if the manuscript is reframed as a computational-social-systems paper. That version would need:

- `acmart` rather than Wiley's `USG` class;
- ACM CCS concepts and required ACM metadata;
- `\Description{}` text for every figure;
- a methods-first contribution focused on simulation architecture, model reproducibility, and computational institutional design;
- a likely conference target such as ACM Collective Intelligence rather than a regulation/governance journal.

The practical reason not to use ACM now is that ACM's template is production infrastructure for ACM publications, not a general-purpose simulation-paper style. Using it for a Wiley journal would add the wrong metadata and review conventions while weakening the substantive journal fit.

## Source Links

- Local Deep Research venue report, not committed here: `deep-research-report_journal-conference.md`
- Congress Institutional Simulator ACM paper reference: `../Congress Institutional Simulator/paper/README.md`
- Wiley figure-preparation guidance: <https://authorservices-ppd.wiley.com/author-resources/Journal-Authors/Prepare/manuscript-preparation-guidelines.html/figure-preparation.html>
- Wiley LaTeX authoring template: <https://authors.wiley.com/author-resources/Journal-Authors/Prepare/latex-template.html>
- Wiley submission help and data-availability guidance: <https://authors.wiley.com/help/submitting-your-manuscript.html>
- Wiley publishing ethics and AI disclosure guidance: <https://authors.wiley.com/ethics-guidelines/index.html>
- Wiley template bundle used by `make wiley-template`: <https://authors.wiley.com/asset/WileyDesign.zip>
- ACM LaTeX article-preparation guidance: <https://authors.acm.org/proceedings/production-information/preparing-your-article-with-latex>
