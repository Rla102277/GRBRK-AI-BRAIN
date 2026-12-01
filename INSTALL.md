# Install GRBRK AI BRAIN on macOS

## One command

Review [Install-GRBRK.command](Install-GRBRK.command), then paste this into Terminal:

```bash
curl -fL https://raw.githubusercontent.com/Rla102277/GRBRK-AI-BRAIN/main/Install-GRBRK.command -o ~/Downloads/Install-GRBRK.command && chmod +x ~/Downloads/Install-GRBRK.command && open -a Terminal ~/Downloads/Install-GRBRK.command
```

For subsequent launches, double-click the downloaded executable in Finder. macOS may require approval. The installer asks before installing Homebrew, Git, Python 3.12, Node (if needed), Obsidian and Cursor. Homebrew may request administrator approval or command-line tools. Existing applications are retained. It clones the repository or fast-forwards a clean existing checkout, then runs the Brain installer.

Open `~/Brain/Personal` and `~/Brain/Enterprise` as separate Obsidian vaults and separate Cursor workspaces. Restart Cursor to load MCP configuration. Review local vault data and corporate policy before enabling AI or enterprise services. ADO authentication and configuration are manual; no automatic push. Keep actual vault data out of this public repository.

If installation fails, inspect the Terminal output. Do not rerun over customized Brain tooling without backing it up. Homebrew requires a supported macOS version. The launcher has not been end-to-end tested on a Mac.
