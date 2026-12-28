# Legal and rights compliance policy

Status: maintainer policy, 2026-12-14. This is a conservative project rule, not a legal opinion, license grant, or certification of past content.

## Scope
- Independent, unofficial, non-commercial recreational Arma Reforger modding. No official affiliation, approval or endorsement. Use product names only for factual identification; no third-party logos without permission.
- Use lawfully licensed installations and documented public Workbench APIs, normal supported mod/plugin mechanisms and official distribution channels. Verify the actual installed version's terms, Steam terms and host permissions before live tests.
- Do not use Workbench or its output for commercial, occupational, vocational, training or other non-recreational purposes without applicable written permission. No resale, paid hosting service or monetization of this project's Workbench-generated content is authorized by this policy.
- Do not decompile, disassemble, patch, inject into or reverse engineer proprietary game or Tools binaries, files or services; do not bypass DRM, authentication, anti-cheat or other restrictions. Any proposed reliance on a mandatory statutory interoperability exception requires separate documented legal review before work starts; this policy does not waive statutory rights.
- Do not upload proprietary engine/game binaries, extracted assets, copied maps, full documentation dumps, game archives, unlicensed mods, private data or third-party code lacking permission. Prefer symbolic resource references resolved locally on a licensed host; do not publish exported catalogs containing unreviewed content or share proprietary documentation excerpts with AI providers without authorization.
- Third-party software, reference examples, AI-generated code and all contributions require independent provenance and license review. MIT notices must accompany copied substantial portions; upstream license labels do not license underlying proprietary game material.
- Keep Workbench-generated content and standalone tooling licensing separate as necessary. Do not apply a blanket MIT license before the owner confirms rights and a compatible scope. Public visibility is not an open-source license. Preserve existing file-specific permissions, if any, and GitHub's applicable terms.
- Tests require operator consent, a disposable authorized local project and ordinary licensed access. No account credentials, unrestricted remote access, public NET API exposure or automatic deployment. Redact personal data, IDs, secrets, file paths and proprietary excerpts before logs leave the host; share only the minimum necessary results.

## Mandatory pre-merge and release review (maintainer enforced; not an automated legal certification)
- [ ] Record sources, exact versions/commits, authorship, permission and license for every new third-party file, snippet, dependency, generated asset and diagram.
- [ ] Verify and preserve applicable copyright and license notices, including transitive dependencies and packaged files.
- [ ] Compare suspicious or AI-generated portions with identified upstream material; do not infer originality merely from names or a passing test.
- [ ] Inspect archive contents, images, Git history, release attachments and all relevant branch diffs; resolve any rights uncertainty before further distribution.
- [ ] Verify legitimate installation, recreational purpose, official API scope and EULA for native tests.
- [ ] Review logs and outbound content for personal data and confidential/proprietary material.
- [ ] Do not merge or publish unresolved material. Document evidence and maintainer approval. If infringing content is found, stop distribution, remove or replace it, and assess existing history/releases/forks and legal obligations.
- [ ] Recheck licenses and terms when dependencies or tool versions change.

## Open items from initial inventory
- Main branch has a release ZIP whose internal content/provenance has not been independently reviewed; no clearance is asserted.
- PR #4 includes a marker PNG; verify its origin and map imagery rights or replace it with an original schematic before merge. RHS dependencies must be locally resolved under their own terms, not copied into the repository.
- PR #1: verify Proton/Steam terms, source provenance and local documentation lookup scope; keep excerpts local unless authorized.
- PRs #3, #5 and #6: verify pinned upstream sources, dependency notices and any copied snippets. Native tests remain unverified.
- Complete source-by-source and history audit remains pending; no blanket project license chosen.

## Official references
- Workbench NET API: https://community.bistudio.com/wikidata/external-data/arma-reforger/EnfusionScriptAPIPublic/Page_NetApi.html
- Stable Tools EULA: https://store.steampowered.com/eula/1874910_eula_1
- Experimental Tools EULA: https://store.steampowered.com/eula/1890880_eula_0
- Reference correction checked 2026-12-17: the publisher FAQ distinguishes game, Tools and Workshop terms. This correction is not approval of any automation or remote workflow. The first prospective host test is limited to documented local NET API status and script validation on a consenting collaborator's licensed PC.
- Game EULA: https://reforger.armaplatform.com/eula
- Workshop terms: https://reforger.armaplatform.com/workshop-terms
- EULA FAQ: https://reforger.armaplatform.com/news/eula-faq
- Steam Subscriber Agreement: https://store.steampowered.com/subscriber_agreement/
- German Copyright Act §§ 69d, 69e, 69g: https://www.gesetze-im-internet.de/urhg/
- GitHub repository licensing: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository

Report suspected rights issues through GitHub using a minimal description without reproducing disputed material. The maintainer will review; no guarantee of legal compliance is made.
