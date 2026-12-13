# Scope-decision register

December 10, 2026 submission candidate. Source: recovered proposal `C:/Users/diego/Downloads/p6a_proposal.tex`, SHA-256 `36be142f395d68eb287ee07956341346ce00e5082c30bb4986bda8f6cf9b7288`. Its identity as the submitted version still needs Diego's confirmation. The original December 10 matrix is updated below with supplied December 12 owner decisions. Unlinked broader approvals remain **not supplied**; individual owner decisions and implementation merges are not whole-team/instructor acceptance.

| Original commitment | Delivered evidence | Gap / recommended disposition | Decision owner | Approval link/date |
| --- | --- | --- | --- | --- |
| Tens of thousands of corners | 16,565 corners, 1,632 matches; pinned source, coverage tables | Disclose bounded corpus; confirm adequate project scope | Team/instructor, Diego coordinates | Not supplied |
| kloppy/lab canonical schema plus provider attributes | Actual 35-field corner_summary_batch_v1 documented in merged #42 | No verified equivalence; accept explicit provider-format deviation or supply mapping | Ebtesam/team/instructor | Not supplied |
| Chain duration and shot-location tables | Ordered chain/shot IDs, counts, xG and starter coordinates | IDs are not equivalent exports; document omitted export or separately implement before claiming | Diego/team | Not supplied |
| Context, reliability plots and disjoint profiles | Saved reliability/profile CSVs and chronological metrics | Opponent/score-state analyses and reliability figure not established; restrict claims | Asaad/team | Not supplied |
| >=80% coverage primary, k=2-8 train/validation, visible-player control | .5/k4 primary; .8/.9 evidence, retrospective supplementary k=2-8 and observed-total normalization | Primary protocol differs; historical approval/execution freeze missing; normalization does not control camera bias | Utkarsh/Asaad/team/instructor | Not supplied |
| At least five adequately supported team dossiers | Six eligible views in three paired fixtures; verified #37 handoff | Mohamed accepts paired packaging; broader acceptance unresolved; not five fixtures | Mohamed/Asaad/team | [Mohamed, December 12](https://github.com/ImpalaOcean/corner-scouting/pull/29#issuecomment-7665758592) |
| Target-zone maps and supported setup views | Historical distributions, uncertainty, source IDs, cutoff-safe CLI | Target-zone maps are not established in the reviewed dossier outputs; suitable pre-cutoff 360 evidence is unavailable. Mark unavailable rather than use retrospective centers | Mohamed/Utkarsh/team | Not supplied |
| Reader usefulness and dossier evaluation | Frozen blank instrument; hardened software in #33 | Joint approval and completed responses were not supplied in inspected PR evidence. Fixture-level scoring explicitly scoped out in draft protocol, not approved deviation | Mohamed/Asaad/team/instructor | Not supplied |
| Public code/reproduction and rights | README, Mo's scoped review, fixtures and evidence links | No top-level LICENSE found in the inspected repository; owner must decide license grant. Provider data terms still apply | Repository owner/team | Not supplied |
| Final authorship and course submission | Mohammed Hassan, Carleton University confirmed in linked owner review | Order and other affiliations/contributions unconfirmed; final approval and submission receipt absent | All authors/Diego | Not supplied |

Draft clarification (do not send automatically): "Our candidate delivers the evidence above with explicitly bounded claims. Please confirm which listed omissions/deviations are acceptable and which require additional work. No implementation merge is being treated as instructor acceptance."

## Pending questions and proposed disclosures

These recommendations extend the existing register above. None is accepted. Omission statements are limited to reviewed code, saved artifacts and supplied PR evidence; they are not an exhaustive search of private teammate work. Reader status was checked against current #29/#33 discussions, without opening private response records.

| Owner | Question for decision | Proposed disclosure, pending approval |
| --- | --- | --- |
| Team/instructor | Is this bounded corpus acceptable against the proposed scale? | The study covers 16,565 corners in 1,632 matches and does not meet the proposed tens-of-thousands target. |
| Ebtesam/team | Accept provider-format exports without verified kloppy/lab equivalence, or require a mapping? | The implemented 35-field contract preserves provider information; canonical-schema equivalence is unverified. |
| Diego/team | Accept dedicated duration and shot-location exports as undelivered in the current summary contract? | Source IDs support inspection but do not substitute for dedicated duration and shot-location tables. These are not fields of the current 35-field summary. |
| Asaad/team | Which remaining context/reliability work is required? | Reliability/profile CSVs are available and plotting is supported by the code. A saved reliability figure and opponent/score-state analyses are not established in the reviewed evidence. |
| Utkarsh/Asaad/team | Accept the spatial protocol differences and disclosed historical evidence gaps? | Primary analysis remains 50%-coverage/k=4; retrospective supplementary checks do not establish camera-bias control or historical prospective approval. |
| Mohamed/Asaad/team | Do three paired reports satisfy the five-team requirement? | Three fixture reports cover six eligible teams; acceptance of this packaging remains pending. |
| Mohamed/Utkarsh | Accept unavailable target-zone displays and prematch setup profiles? | Target-zone maps are not demonstrated by the reviewed dossier handoff; suitable pre-cutoff 360 setup evidence is unavailable. This does not establish provider-wide absence. |
| Mohamed/Asaad/team | Approve the reader protocol and exclusion of fixture-level scoring? | Completed reader usefulness and target-fixture predictive evaluation are not supplied in the inspected evidence. The draft protocol scopes out fixture-level scoring; acceptance remains pending. |
| Repository owner | What license, if any, should be granted? | No repository-wide license grant is specified in the inspected repository; applicable provider terms remain in force. |
| All authors/Diego | Confirm authorship/order/contributions, proposal identity and submission authorization? | Mohammed Hassan, Carleton University is confirmed. Remaining author details/order and final approval are pending. |

## December 12 supplied decisions and remaining gates

Both readers approved protocol v2/schema v4, but completed a joint AI-assisted session: independence requirement was not followed. Joint feedback is complete; independent reader evaluation must not be claimed. Mohamed accepts six views/three fixtures as dossier owner and chooses disclosure of R3/R7 limitations without rebuilding evaluated artifacts ([decision](https://github.com/ImpalaOcean/corner-scouting/pull/29#issuecomment-7665758592)). Utkarsh accepts .5-primary/retrospective k-selection from his side and signs off spatial wording ([review](https://github.com/ImpalaOcean/corner-scouting/pull/29#issuecomment-7665377503)); no all-team/instructor scope acceptance is inferred. His historical Discord/time claims remain author-reported. Author order, missing affiliations/contributions, full-team proposal deviations and final submission authorization remain unresolved. Earlier absence statements above are historical and superseded only to this stated extent.
