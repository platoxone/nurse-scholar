# V25 — verification results and beta decision

## Executed offline on 16 December 2026
The following Git blob IDs were verified against local test copies before execution:
- research_ai.py: 60fba978dfb35de40d84af395ec5797298a044ad
- tests/test_research_ai.py: e1738a230b4e3e169f606dfa089622b2418e884b
- workspace_storage.js: 2fbc343cdbc9ea6c26ff2810fe024cb48b286c31
- tests/test_workspace_storage.js: 239201c3c05eda07d754842708934b9123cc58cd

Results: 12 Python AI helper tests passed; six Node.js workspace storage tests passed. No credentials, cloud services or real data were used. The other 24 Python test methods have not been executed. A static inspection of index.html blob 9966a66a2a51c9b9feb96bc563764066a483053d found 135 HTML IDs, no duplicate IDs, no missing literal $('id') references and three inline script blocks. This was not a browser or JavaScript syntax test.

## Reproduce and complete offline checks
Download the development branch separately from the working V17 folder. Extract it and run from the new project directory:
    python verify_local.py

This runner is newly added and has not been executed end-to-end. It checks Python syntax, HTML IDs, the complete Python regression suite, inline JavaScript syntax and workspace tests. Node.js 22+ is needed for all checks. No deployment or credentials are required. Report failures before proceeding. The archive in the repository root is the old V17 package; use the development branch's code download, not that archive.

## Private beta release gates
| Gate | Status |
|---|---|
| AI helper unit tests | Passed (12) |
| Workspace storage unit tests | Passed (6) |
| Remaining Python tests and full syntax runner | Pending |
| Docker build, dependency review, Caddy validation | Pending |
| Private HTTPS access, firewall and smoke check | Pending |
| Disposable Supabase schema and two-account SQL tests | Pending |
| Desktop/mobile browser authentication and isolation | Pending |
| Statistics against independent known datasets | Pending |
| Word/PDF layout and accessibility review | Pending |
| Backup restoration, account deletion and operational review | Pending |
| Independent security and privacy approval | Pending |

No cloud host or Supabase project has been provisioned. An authorized administrator must manage external accounts, billing and credentials. Use fictional test data only; keep reviewer authentication and search exclusion intact. AI and payments remain disabled for initial staging. Do not invite real students or merge the draft pull request until the relevant acceptance checks pass. No public launch is authorized by these partial results.
