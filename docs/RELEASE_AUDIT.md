> Public starter / 公开起始版：已提供核心代码和合成演示，原小说及生物数据未分发；历史测试保留原日期。

[English](RELEASE_AUDIT.md) | [简体中文](RELEASE_AUDIT.zh-CN.md) · [功能索引 / Docs index](INDEX.md)

# Release audit — 2026-12-02

## Inputs and source integrity

Both ZIPs were found locally and read. Original files and synced sources were not modified. Candidate was extracted from the prep into a separate workspace. Source code, story/statistic bytes and LICENSE remain identical to the prep. Historical documents carry a new reference-status notice; original body text is retained.

| Input | Compressed bytes | SHA-256 |
| --- | --- | --- |
| flyscriptorium.zip | 535848258 | 716fb70f95874fd5e58774d6c8e844f4d1cb5b6d70925de462df70c8fba34e39 |
| flyscriptorium-open-source-prep.zip | 215247 | 5612a8d4bf9d8c0dda90b76ec94e2a33e0067f245f7221211cf77de3f73fad67 |

## Git history check

Original archive contains two commits: `cff4fb13adedaeda00e3db26981e3beb4d7ccd21` (core) and HEAD `65ddb71f603a9086bc2163e1093b13327f065a6e` (film/docs/bridge). Original origin points to a local bare repository, not GitHub. Inspection of the reconstructed small-file working tree shows the four video files deleted relative to HEAD; `video/build.py` exists historically but is absent from the supplied working snapshot. It was not restored. The audit did not reconstruct excluded large output files as working-tree changes. The new candidate has no Git history and no local release commit/branch; original history is preserved in the input archive.

## License and data-source check

Existing MIT is preserved; no blanket license is imposed on novels, creative docs, third-party data or outputs. The ethics note only proposes CC BY-NC-SA for story text. Rights-holder confirmation remains a public-release gate. Official FlyWire guidelines identify public-release CC BY-NC 4.0; this does not settle aggregate-derived output rights. Several numeric sources (especially the Eon connection count) lack exact upstream evidence. See RIGHTS_AND_PROVENANCE.md for the full decision matrix.

## Privacy and secret check

Heuristic patterns for private keys, GitHub/API tokens, AWS access IDs and long quoted credential assignments scanned all 51 unique reachable historical Git blobs, 249 original files below 2 MB excluding .git, and candidate text. No pattern matches were found. Large original binary/media files were not scanned and are excluded. No entropy scanner or remote secret-scanning service was used; this is not proof of absence of credentials. Historical documentation retains generic machine-path examples; newly authored docs have no personal contact details. Service accepts local requests without authentication and must remain on loopback. Private security/conduct contact is not configured and must be established before public launch.

## File size and distribution check

Original ZIP expands to 542,931,864 bytes. It contains a 97,614,510-byte film, 96,249,457-byte generated network, additional video/audio and embedded repositories. Candidate excludes all those, .git, bundles, caches and fonts. Largest candidate source file is render/typewriter.py (63,953 bytes). ZIP packaging uses an explicit source-only filter, not the entire workspace. Generated fixtures used below are never included.

## Unit and graph checks

Environment: Windows, Python 3.14, NumPy 2.5.5, pytest 9.2.0 in a separate environment. From candidate root: `python -m pytest -q` gives **7 passed, 8 skipped** because out/book, events and decisions are absent. All six chapter DAGs passed the existing validator with expected chapter numbers. Python compilation passed. This does not certify Python 3.10 or cross-platform compatibility. No full network simulation, multi-seed comparison, video render or hardware benchmark was run.

## Additional bridge integration check

An isolated copy used original-archive fixtures out/book/微光成书.md, out/book.json and out/events.jsonl. These are old generated artifacts, not newly simulated evidence. The first restricted run could not start the service. After execution permissions changed, rerun reached **11 passed, 4 failed, 1 teardown error**: four export/manifest/card tests lacked the separate out/book_whalesong directory; cleanup hit Windows file-in-use (WinError 32) for a temporary service log. The four HTTP service tests passed along with seven core checks. The CLI does not create the missing Whalesong export. Therefore full bridge integration is **not green**; prior prep's broader test claim is not reproduced here. No test assertion or source was weakened to hide this.

## GitHub capability and push check

Connected login verified as nicolezkx1025. Accessible repository listing/search returned none; this does not prove no repositories exist. User authorized a new private flyscriptorium review repository. Connector has no creation tool. Attempting GitHub's creation page was rejected by the browser origin approval gate; no workaround was attempted. No repository, online issue, release, commit or branch was created or pushed. No actual repository URL can be supplied.

## Reviewable changes and remaining gates

Changes versus the prep are in the supplied CHANGES_FROM_PREP.md and REVIEW.diff. New collaboration docs/templates and 15 unpublished issue drafts are ready. Resolve creative rights/provenance and private contact before public launch. To resume upload, provide a user-created private repository URL accessible to the connection, or explicitly restore the denied browser access; destination authorization persists. Then inspect target contents and push on a fresh review branch without overwriting existing content.

## Bilingual update — 2026-12-06

Usage/collaboration documentation now has reciprocal English/Chinese links and a feature index. Historical test results above remain dated 2026-12-02; no new simulation or model test result is claimed. Target nicolezkx1025/flyscriptorium returned 404 today. GitHub creation-page access was denied by a saved browser permission setting; no online writes occurred. Private visibility and collaborators could not be verified.

## Naming revision / 作品命名更新 — 2026-12-06

The artwork title is now 微光成书 (A Book from Glimmers); 乘风书阁 remains the project display name. Copies of historical text use the updated title; original archives retain the original wording and artifact names. In the separate, unpublished engineering candidate, naming literals and generated manuscript paths were updated consistently in CLI, rendering, service and tests. No network or decision parameters changed. Local core checks: 7 passed, 8 skipped; Python compilation passed. Full bridge integration was not rerun. / 当前作品名为“微光成书”，项目名为“乘风书阁”。历史文本副本中的名称已按授权统一；原始归档的用词和产物名未改。未公开的工程候选同步更新CLI、渲染、服务与测试中的名称及书稿路径；未改网络或决策参数。基础测试7通过8跳过，编译通过，未重跑完整桥接集成。

## Public starter validation — 2026-12-06

Core fly source, existing mechanical renderer, synthetic examples and targeted tests are now included. Original novel, measured/aggregate biological datasets, service/export fixtures and large film/audio are excluded. Toy seed 7: 4096 units, 16384 background + 33408 structured edges, counts [737,0,0], about 230Hz winner rate (not biologically calibrated). 8 current tests pass; renderer generated GIF/PNG using Pillow 13.0.0, NumPy 2.5.5, Python 3.14.2 on Windows. Earlier 7-pass/8-skip results refer to the previous complete-engineering candidate, not this suite. Current code does not include bridge tests requiring excluded creative fixtures. No full-scale scientific experiment was run.
