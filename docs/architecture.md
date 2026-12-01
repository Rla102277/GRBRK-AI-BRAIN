# Architecture

~~~mermaid
flowchart LR
    P[Personal Markdown] --> F[Scoped FTS5 search]
    E[Enterprise Markdown] --> G[Scoped FTS5 search]
    F --> PM[Personal Brain MCP]
    G --> EM[Enterprise Brain MCP]
    P --> S[Portable SHA-256 snapshot]
    S --> H[Terminal approval]
    H --> E
    E --> A[Destination-specific terminal approval]
    A --> D[Azure DevOps draft PR]
    D --> R[Organization reviewer and branch policy]
~~~

Obsidian and Cursor open the same Markdown files within each vault. Azure DevOps Repos holds approved portable work products. Azure Boards tracks work, and the Wiki hosts team-owned documentation. The Enterprise Cursor workspace can query these systems through Microsoft's separately configured MCP server.

| Component | Responsibility |
| --- | --- |
| brain.core | Vault templates, scoped Markdown operations, FTS5, reflection and state |
| brain.governance | Portable snapshot policy, content integrity, local approval and copy |
| brain.ado | Entra token acquisition, private-project verification, single-file push and draft PR |
| brain.cursor | Workspace configuration and Azure DevOps example generation |
| brain.mcp_server | Fixed vault scope and local note tools via MCP stdio |
| brain.cli | Terminal commands, local review and external submission |
| src/brain/templates | Packaged vault assets, note templates, Cursor rules and commands |

Search uses a fresh in-memory FTS5 index per query. It skips the legacy queue, hidden paths, symlinks, non-UTF-8 and oversized files, and notes whose canonical frontmatter declares them restricted. Reflection identifies exact duplicate bodies and unclassified notes. Markdown remains the source of truth, and there is no on-disk search index.

Local state lives in the Brain home under .brain/state.sqlite3. The candidate table holds immutable snapshot bytes, first source path and current decision. Audit events contain UTC time, sequence, scope, action, candidate digest and, where relevant, repository context or PR receipt. The MCP audit response omits destination details. Use database-aware backups and treat the database as private as the source material. Local audit relies on filesystem permissions and can be modified by the account that owns it.

Approval of the snapshot and publication to Azure DevOps are separate operations. The Azure flow reads a target commit, records intent, pushes a single add on a deterministic branch, verifies the branch parent and remote blob, and opens a draft PR. A retry reuses an existing verified branch or existing PR. Concurrent operations on one local installation serialize using SQLite.
