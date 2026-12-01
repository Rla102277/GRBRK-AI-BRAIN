# 1. Set up

About five minutes. You end up with two vaults, the `brain` command on your path, and Cursor and Obsidian pointed at the right folders.

## Step 1: install

From a checkout of this repository (full options in [INSTALL.md](../../INSTALL.md)):

```bash
mkdir -p ~/Code && cd ~/Code
git clone https://github.com/Rla102277/GRBRK-AI-BRAIN.git && cd GRBRK-AI-BRAIN
python3 scripts/install.py --dry-run     # read the plan
python3 scripts/install.py               # do it
```

It asks two questions:

- **"Let Cursor save new notes in the Personal vault?"** Say yes if you want `/capture` in Cursor to write notes for you. You can change it later. Enterprise stays read-only either way.
- **"Also install the IA skills flow?"** Say yes for the design, engineering, judgment and writing skills (see [guide 6](06-get-the-most.md#the-skills-flow)).

It finishes with a list of checks and writes `~/Brain/INSTALL-REPORT.md`.

## Step 2: put `brain` on your path

The installer puts the CLI in `~/Brain/.brain-venv`. Add it to your shell once:

```bash
echo 'export PATH="$HOME/Brain/.brain-venv/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc
brain --help
```

Windows PowerShell: `$env:Path = "$HOME\Brain\.brain-venv\Scripts;" + $env:Path` (add it to your profile to keep it).

Every command in these guides assumes `brain` works on its own. If your Brain lives somewhere other than `~/Brain`, add `--home /your/path` to every command or set `BRAIN_HOME`.

## Step 3: check the vaults exist

```bash
brain init
```

```json
{
  "home": "/Users/you/Brain",
  "vaults": [
    "Personal",
    "Enterprise"
  ]
}
```

`init` only adds missing template files, so it's always safe to run. Each vault has numbered folders:

| Personal | Enterprise |
| --- | --- |
| 00-Identity | 00-Context |
| 01-Prompts | 01-Approved-Prompts (promoted notes land here) |
| 02-Knowledge | 02-Architecture |
| 03-Frameworks | 03-Standards |
| 04-Agents | 04-Projects (where `capture` puts new notes) |
| 05-Ideas (where `capture` puts new notes) | 05-Data-Governance |
| 06-Projects | 06-AI-Governance |
| 07-Conversations | 07-Decision-Records |
| 08-Decisions | 08-Agents |
| 09-Templates | 09-Templates |

## Step 4: open them in Obsidian

1. Open Obsidian, choose **Open folder as vault**, pick `~/Brain/Personal`.
2. Do it again in a new window for `~/Brain/Enterprise`.
3. In each vault: Settings > Core plugins > turn on **Templates**. The templates folder is already set to `09-Templates`, so **Insert template** offers Note, Decision, Prompt and Specification.

## Step 5: open them in Cursor

Open each vault as its own Cursor window (File > Open Folder). Never open the parent `~/Brain` folder. Restart Cursor once.

In Settings > MCP, the `brain` server should be on in each window. Check it in the Personal window:

```text
Use the brain bootstrap tool and tell me which vault you're in and whether writes are on.
```

You should get back `{"vault": "Personal", "write_enabled": true}` (or `false` if you said no to capture).

## Step 6: your first search

```bash
brain search Personal Knowledge
```

```json
[
  {
    "path": "02-Knowledge/Index.md",
    "snippet": "# [Knowledge]\n"
  },
  ...
]
```

The `[ ]` brackets show where the match was. If you get results, you're set up. Next: [the Personal brain](02-personal-brain.md).
