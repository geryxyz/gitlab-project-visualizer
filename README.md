# GitLab Project Visualizer

A Python application that turns activity from a GitLab repository into **graphs that instructors can explore in yEd Graph Editor**.

It currently runs from a command line (PowerShell on Windows). You do not need to write Python code to generate a graph: enter your GitLab connection details, choose a project ID, and run a command.

**Purpose:** help instructors understand project structure and activity over time. **It does not grade students.**

## What can it show?

| View | What you will see | What it helps you understand |
| --- | --- | --- |
| **Relationship graph** | Project, GitLab members, commits, and recorded Git authors connected by edges | How the repository's recorded entities relate to one another |
| **Activity timeline** | Project → Week 1 → Week 2 → …, with individual commits connected to their weeks | Which weeks have more or fewer recorded commits, without reading a count in every box |

You can export either graph as **GraphML**. The `--yed-style` option adds colors, labels, and starting positions so it is easier to view immediately in yEd.

**Important:** Git commit authors are **not automatically identified as GitLab user accounts**, and a lack of commits does not necessarily mean a lack of work.

---

## 1. First-time setup (Windows PowerShell)

### What you need

- **Python 3.14** installed on your computer.
- The **GitLab Project Visualizer** repository downloaded or cloned onto your computer.
- An account on the GitLab server that contains the projects you are authorized to inspect.
- A **GitLab personal access token** with appropriate read permissions (for example, `read_api`, if available).
- **yEd Graph Editor** to open and arrange the exported graphs: <https://yed.yworks.com/>.

The examples below assume the project is in `C:\Users\YOUR_NAME\gitlab-project-visualizer`. If yours is stored elsewhere, navigate to that folder instead.

### Step 1 — Open the project folder

Open PowerShell and run:

```powershell
cd "$HOME\gitlab-project-visualizer"
```

You should be in the folder containing `pyproject.toml`, `README.md`, `src`, and `tests`.

### Step 2 — Create a virtual environment (first time only)

```powershell
py -3.14 -m venv .venv
```

This creates a `.venv` folder so the project's Python packages stay separate from your other Python projects.

### Step 3 — Activate the environment

```powershell
.\.venv\Scripts\Activate.ps1
```

When activated, PowerShell usually displays `(.venv)` at the beginning of the prompt.

**Every time you open a new PowerShell window**, return to the project folder and activate `.venv` again. You do not need to recreate it.

### Step 4 — Install the application (first time, or after dependency changes)

```powershell
pip install -e ".[dev]"
```

Check that the command-line application is available:

```powershell
gitlab-visualizer --version
gitlab-visualizer --help
```

The `--help` command lists all supported commands. No GitLab token is needed to display help or generate sample graphs.

---

## 2. Connect to GitLab

Do these steps **in the same PowerShell window** in which you will run the application.

### Step 1 — Set the GitLab server address

For the university GitLab instance used during development:

```powershell
$env:GITLAB_URL = "https://git-okt.sed.inf.szte.hu"
```

Use the **server address**, not a specific project address. If your course uses a different GitLab server, enter that server's base URL instead.

### Step 2 — Enter your personal access token securely

```powershell
$secureToken = Read-Host "Enter GitLab token" -AsSecureString
$env:GITLAB_TOKEN = [System.Net.NetworkCredential]::new("", $secureToken).Password
Remove-Variable secureToken
```

When asked, paste your token and press Enter. PowerShell will not display the token while you enter it.

**Never** paste your token into source code, the README, Git commits, or screenshots. Only access projects for which you have permission to process the data.

### Step 3 — Test the connection

```powershell
gitlab-visualizer whoami
```

Example output (your values will be different):

```text
Connected to GitLab successfully!
Username: example_student
User ID: 123
```

To test the separate GraphQL connection:

```powershell
gitlab-visualizer graphql-whoami
```

**Note:** `$env:GITLAB_URL` and `$env:GITLAB_TOKEN` are temporary. If you close PowerShell, you will normally need to set them again in the new session.

---

## 3. Quick start: generate your first graphs

### Option A — Try the app without GitLab access

These commands use fictional sample data, so they are useful for testing your installation:

```powershell
gitlab-visualizer demo-graph
gitlab-visualizer demo-timeline
```

They create these files in your **current project folder**:

- `demo.graphml` — sample relationship graph.
- `timeline.graphml` — sample activity timeline.

Open either `.graphml` file in yEd. See [Section 5](#5-open-and-style-the-graphs-in-yed) for display instructions.

### Option B — Generate a relationship graph using real GitLab data

**Step 1: Find a project ID.**

```powershell
gitlab-visualizer projects
```

Example output (illustrative, not real project data):

```text
Found 2 projects:
[123] example-student/course-project
[456] course/example-project
```

The number in square brackets is the **project ID**. In the next examples, replace `123` with your own accessible project's ID.

**Step 2: Inspect the project (optional).**

```powershell
gitlab-visualizer inspect-project 123
```

This shows the number of members and commits returned, plus a few recent commit IDs and dates. It does **not** create a graph.

**Step 3: Generate a styled relationship graph.**

```powershell
gitlab-visualizer real-graph 123 --max-commits 15 --yed-style --output relationship.graphml
```

What the parts mean:

| Part of the command | Meaning |
| --- | --- |
| `real-graph` | Build a project relationship graph from live GitLab data |
| `123` | Numeric GitLab project ID — **replace this** |
| `--max-commits 15` | Display up to 15 commits (allowed range: 1–30; default: 10) |
| `--yed-style` | Embed colors, readable labels, shapes, and starting positions for yEd |
| `--output relationship.graphml` | Save the result with this filename in the current folder |

Example output (counts vary by project):

```text
Real GitLab graph generated successfully!
Project ID: 123
Members retrieved: 3
Commits retrieved: 40
Commits displayed: 15
Graph nodes: ...
Graph edges: ...
Saved to: relationship.graphml
```

**Step 4: Open `relationship.graphml` in yEd.** It contains the project, GitLab members, recorded Git author identities, and selected commits. Edges describe membership, recorded authorship, and commit-to-project relationships.

> A recorded Git author is **unverified**. Names and email signatures in Git commits are not proof that the author corresponds to a particular GitLab account or student.

### Option C — Generate a weekly activity timeline

**Step 1: Decide on the course date range.**

For example, suppose the period you want to inspect is **1 October 2026 to 8 December 2026**.

**Step 2: Generate a styled timeline.**

```powershell
gitlab-visualizer real-timeline 123 --start-date 2026-10-01 --end-date 2026-12-08 --yed-style --output activity-timeline.graphml
```

Replace `123` with your project ID and change the dates to match the actual course period.

| Part of the command | Meaning |
| --- | --- |
| `real-timeline` | Build a weekly activity graph from real GitLab commits |
| `123` | Numeric project ID |
| `--start-date 2026-10-01` | First day of Week 1 (**required**) |
| `--end-date 2026-12-08` | Last day to include (optional) |
| `--yed-style` | Include ready-to-view styling for yEd |
| `--output activity-timeline.graphml` | Name of the saved GraphML file |

What the timeline represents:

```text
Project --> Week 1 ----------> Week 2 ----------> Week 3
               |                                    |
               +-- Commit A                         +-- Commit D
               +-- Commit B                         +-- Commit E
               +-- Commit C
                         (Week 2: no commit nodes)
```

- **Every week** is a node, even if it has no recorded commits.
- **Every included commit** is another node, connected to the week in which it was authored.
- **More attached commit nodes** indicate a denser cluster of recorded activity.
- Week labels show the **week number and date range**, rather than a list of statistics.
- `commit_count` and dates remain saved as node attributes if an instructor wants to inspect the details.

Weeks are consecutive **seven-day periods beginning at your `--start-date`**, not necessarily Monday–Sunday calendar weeks. Dates are determined from each commit's `authored_date` after normalization to UTC.

If you omit `--end-date`, the graph ends in the week of the last qualifying commit (or the first week if there are no qualifying commits).

**Step 3: Open `activity-timeline.graphml` in yEd.** By default, the styled exporter positions weeks left-to-right and places their commit nodes underneath. You can refine this layout in yEd.

---

## 4. All commands at a glance

The commands below assume you have already activated `.venv`. Commands that read real GitLab data also need `GITLAB_URL` and `GITLAB_TOKEN`.

| Command | What it does | Creates a file? |
| --- | --- | --- |
| `gitlab-visualizer --help` | Show available commands and options | No |
| `gitlab-visualizer --version` | Show application version | No |
| `gitlab-visualizer whoami` | Verify REST authentication | No |
| `gitlab-visualizer graphql-whoami` | Verify GraphQL authentication | No |
| `gitlab-visualizer projects` | List accessible projects where you are a member | No |
| `gitlab-visualizer inspect-project 123` | Retrieve project members and commits, and print a short summary | No |
| `gitlab-visualizer demo-graph` | Generate a sample relationship graph | `demo.graphml` |
| `gitlab-visualizer demo-timeline` | Generate a sample timeline | `timeline.graphml` |
| `gitlab-visualizer real-graph 123` | Generate a real relationship graph | `real-project.graphml` |
| `gitlab-visualizer real-timeline 123 --start-date 2026-10-01` | Generate a real weekly timeline | `real-timeline.graphml` |

You can customize the sample graph filenames too:

```powershell
gitlab-visualizer demo-graph --output my-demo.graphml
gitlab-visualizer demo-timeline --output my-demo-timeline.graphml
```

For detailed instructions on any command, append `--help`:

```powershell
gitlab-visualizer real-graph --help
gitlab-visualizer real-timeline --help
```

**Tip:** The output filename is relative to the folder where you run the command. If the file seems missing, check your PowerShell location with `Get-Location`.

---

## 5. Open and style the graphs in yEd

Open **yEd Graph Editor**, choose **File → Open**, and select the generated `.graphml` file. There are three ways to view a graph:

### Recommended: automatically styled GraphML

Use `--yed-style` when generating a **real** graph:

```powershell
gitlab-visualizer real-graph 123 --yed-style --output relationship-styled.graphml
```

Or:

```powershell
gitlab-visualizer real-timeline 123 --start-date 2026-10-01 --end-date 2026-12-08 --yed-style --output timeline-styled.graphml
```

These files already contain node colors, labels, shapes, arrows, and **initial** positions. **You do not need to import a Properties Mapper preset** to see those basic styles.

For a clearer result, try **Layout → Hierarchical** in yEd. For the timeline, use a **left-to-right** orientation where available. A full automatic layout may rearrange the commit clusters, so inspect the result; yEd's partial/selection-based layout can help reorganize a crowded area without rearranging everything.

### Alternative: plain GraphML + reusable `.cnfx` presets

If you generate a graph **without** `--yed-style`, you can apply mappings yourself:

1. Open the plain `.graphml` file in yEd.
2. Select **Edit → Properties Mapper**.
3. Import a matching configuration from `presets/yed/`.
4. Apply the mappings; then run **Layout → Hierarchical** if needed.

Available presets:

```text
presets/yed/
  relationship-nodes.cnfx
  relationship-edges.cnfx
  timeline-nodes.cnfx
```

- `relationship-nodes.cnfx`: relationship node labels and category colors.
- `relationship-edges.cnfx`: relationship edge labels.
- `timeline-nodes.cnfx`: project, active-week, and inactive-week colors and labels.

**Note:** The original timeline `.cnfx` preset was made before we introduced individual timeline commit nodes. Its color mappings may not style those new commit nodes. For the most complete current timeline presentation, **prefer `--yed-style`**. Presets do not automatically run a layout algorithm.

### Plain GraphML without presets

You can also open a regular GraphML file and configure it manually using yEd's Properties Mapper. This is useful for experimentation, but it requires more setup.

### Colors used by the styled exporter

| Node type | Color | Meaning |
| --- | --- | --- |
| Project | Light blue `#BBD7F0` | Repository being analyzed |
| GitLab member | Light green `#C5E8D5` | Account with project membership |
| Git author | Light amber `#F7DEAD` | Recorded, **unverified** author signature |
| Commit | Light gray `#E5E7EB` | Individual repository commit |
| Active week | Light green `#C5E8D5` | At least one included commit |
| Inactive week | Light amber `#F7DEAD` | No included commits |
| Timeline commit | Light gray `#E5E7EB` | An individual commit linked to its week |

Colors describe categories and recorded activity — **not grades or performance**.

---

## 6. Common problems and quick fixes

| Problem | What to check |
| --- | --- |
| `gitlab-visualizer` is not recognized | Activate `.venv` and run `pip install -e ".[dev]"` again. |
| `GITLAB_URL environment variable is missing` | Set `$env:GITLAB_URL` to the **GitLab server base URL**, not a project URL. |
| `GITLAB_TOKEN environment variable is missing` | Re-enter the token using the secure PowerShell commands in Section 2. |
| The token check returns `False` | The token is not set in the current PowerShell session. Re-enter it; do not print it. |
| GitLab responds with HTTP 401 | Check whether the token is valid, expired, or entered incorrectly. |
| GitLab responds with HTTP 403 or 404 | Check project permissions and the server/project ID. An inaccessible project might be reported as not found. |
| `projects` returns no projects | The account may not be a member of any projects returned by the membership filter. |
| The timeline has no commit nodes | Verify the course dates and remember that current commit retrieval uses the default branch. |
| yEd shows generic nodes with no labels | Use `--yed-style`, or apply an appropriate `.cnfx` configuration in **Properties Mapper**. |
| The timeline is crowded | Try a shorter date range or rearrange selected nodes in yEd. |
| You cannot find the exported file | Check `Get-Location` in PowerShell, or supply an explicit `--output` path. |

If a command fails, run its `--help` option to confirm arguments, and inspect the error message. **Do not share your access token or private student data when asking for help.**

---

## 7. Testing and development

Run automated tests from the project directory:

```powershell
pytest -q
```

For more detailed test output:

```powershell
pytest -v
```

The tests cover data models, GitLab API requests with simulated responses, pagination, graph building, timeline commit nodes, GraphML export, yEd XML styling, and consistency between plain and styled graphs. Most tests do not need a live GitLab connection.

The source code is organized as follows:

```text
src/gitlab_visualizer/
  cli.py           # Parses terminal commands and calls the application
  gitlab_client.py # REST and GraphQL access
  models.py        # Internal Project, Student, and Commit data models
  analysis.py      # Weekly grouping and the real timeline graph
  graph_builder.py # Relationship graphs and regular GraphML export
  yed_export.py    # Export GraphML with built-in yEd visual styles
  sample_data.py   # Synthetic example data

tests/             # Automated tests
presets/yed/       # Reusable yEd Properties Mapper configurations
```

Data is processed in memory; no database is required. The core graph functionality can still be used without a graphical interface.

---

## 8. Data privacy and limitations

- Only retrieve and process projects you are **authorized** to analyze.
- Generated `.graphml` files may contain project details, commit titles, author names, and other personal or confidential information. **Do not commit or publicly share them.**
- Ensure `.gitignore` excludes `*.graphml`. Before committing, inspect staged files with `git diff --cached --name-only`.
- The current REST commit collection uses the repository's **default branch**. Commits only on other branches may be missing.
- The program does **not** verify Git author identity against GitLab membership. A project member can also be an instructor or another non-student.
- A week with no commits is **not proof that no work occurred**; activity on other branches, code reviews, planning, and local work may not be reflected.
- Commit counts and graph density are descriptive. They should **not** be treated as measures of effort, code quality, or grades.
- The GraphQL client currently supports authenticated queries, but REST supplies the main project/member/commit data used for graph generation.

---

## 9. Development status and future ideas

Completed work:

- **Weeks 1–2:** Scope, requirements, and related work.
- **Weeks 3–4:** Project structure, dataclasses, initial graphs, and CLI.
- **Weeks 5–6:** GitLab REST/GraphQL communication, pagination, and API tests.
- **Weeks 7–8:** Real relationship/timeline graphs, author identity separation, and GraphML integration tests.
- **Weeks 9–10:** Reusable yEd presets, embedded yEd styling, and preliminary readability checks.
- **Additional refinement:** Individual commits are now connected directly to timeline week nodes, following supervisor feedback. This work is separate from the formal Weeks 11–12 milestone.

**Proposed, not implemented:** a local graphical user interface (possibly with Streamlit) to select projects and export visualizations without using PowerShell. This remains a future usability idea, not a feature described elsewhere in this guide.

The primary goal remains **clear and trustworthy graphs that support instructor interpretation rather than automatic student assessment**.
