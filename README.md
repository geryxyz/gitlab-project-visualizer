# GitLab Project Visualizer

A Python command-line application for transforming GitLab project activity into graphs that help instructors understand student software project development.

The project emphasizes **clear visualization of relationships and activity over time**, not automatic grading. Graphs are built with NetworkX, exported as GraphML, and explored in **yEd Graph Editor**.

## Features

- Read-only GitLab REST API access to the authenticated user, projects, project members, and repository commits.
- GitLab GraphQL client for authenticated queries and future exploration of additional relationships.
- Pagination and basic handling of missing authentication, HTTP errors, and unexpected responses.
- A **relationship graph** linking a project, its GitLab members, commits, and recorded Git author identities.
- A **weekly timeline graph** with commit counts, dates, and explicitly represented inactive weeks.
- Reusable **yEd Properties Mapper presets** (`.cnfx`) for relationship and timeline graphs.
- Optional **automatically styled GraphML** with built-in labels, colors, shapes, arrows, and initial node positions.
- Automated unit and integration tests using simulated GitLab responses.

## Architecture

| Module | Responsibility |
| --- | --- |
| `models.py` | In-memory dataclasses for projects, GitLab users, and commits |
| `gitlab_client.py` | REST and GraphQL communication |
| `analysis.py` | Weekly activity processing and timeline graph construction |
| `graph_builder.py` | Relationship graph construction and regular GraphML export |
| `yed_export.py` | GraphML export with embedded yEd graphics |
| `cli.py` | Command-line interface |
| `sample_data.py` | Synthetic development and demonstration data |

```text
GitLab REST / GraphQL
        |
        v
 Python dataclasses (in memory)
        |
        v
 Analysis / NetworkX graphs
        |
        +----> Plain GraphML ----> yEd + optional .cnfx presets
        |
        +----> Styled GraphML ---> yEd (visual styling embedded)
```

No database is required.

## Requirements and installation

- Python 3.14
- Network access to an authorized GitLab instance
- A GitLab personal access token with suitable read permissions, such as `read_api`
- yEd Graph Editor to inspect and arrange graphs

In Windows PowerShell, from the project directory:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

Check the installation:

```powershell
gitlab-visualizer --version
gitlab-visualizer --help
pytest -q
```

The project uses `requests` for GitLab HTTP requests, `networkx` for graphs, and `pytest` for tests. Python's standard-library XML tools are used to embed yEd styling; no extra package is required for that feature.

## GitLab configuration

Set the base URL of the GitLab server, **not an individual project URL**:

```powershell
$env:GITLAB_URL = "https://git-okt.sed.inf.szte.hu"
```

Enter your existing token without displaying it:

```powershell
$secureToken = Read-Host "Enter GitLab token" -AsSecureString
$env:GITLAB_TOKEN = [System.Net.NetworkCredential]::new("", $secureToken).Password
Remove-Variable secureToken
```

Check that it is set:

```powershell
-not [string]::IsNullOrWhiteSpace($env:GITLAB_TOKEN)
```

These environment variables are set for the current PowerShell session. **Never place a personal access token in source code or commit it to GitHub.** Only access and process project information you are authorized to use.

## CLI commands

| Command | Purpose |
| --- | --- |
| `gitlab-visualizer whoami` | Test REST authentication |
| `gitlab-visualizer graphql-whoami` | Test GraphQL authentication |
| `gitlab-visualizer projects` | List projects where the account is a member |
| `gitlab-visualizer inspect-project 123` | Inspect members and commits for project `123` |
| `gitlab-visualizer demo-graph` | Generate a sample relationship graph |
| `gitlab-visualizer demo-timeline` | Generate a sample weekly timeline |
| `gitlab-visualizer real-graph 123` | Generate a relationship graph from real GitLab data |
| `gitlab-visualizer real-timeline 123 --start-date 2026-10-01 --end-date 2026-12-06` | Generate a weekly activity timeline |

Replace `123` with the numeric ID of an accessible project; adjust dates to the relevant course period.

### Relationship graph

```powershell
gitlab-visualizer real-graph 123 --max-commits 15 --output relationship.graphml
```

The graph includes project, GitLab member, commit, and **unverified Git author** nodes, plus their relationships. The number of displayed commits defaults to 10 and can be set from 1 to 30. The current commits API request uses the repository's default branch.

Git commit author names and email addresses do **not** establish a verified GitLab account identity. Recorded author signatures remain separate from GitLab members, who may include instructors or other users.

### Weekly timeline

```powershell
gitlab-visualizer real-timeline 123 --start-date 2026-10-01 --end-date 2026-12-06 --output timeline.graphml
```

Weeks are consecutive seven-day periods relative to `--start-date`. Commit counts use `authored_date` normalized to UTC. Weeks with no recorded commits are included, and dates and counts are stored as node attributes. If `--end-date` is omitted, the timeline ends in the week of the latest qualifying commit (or the first week if there are none).

## yEd visualization options

There are **three ways** to view the same underlying graph.

| Approach | How to use it | Manual setup |
| --- | --- | --- |
| Plain GraphML | Generate without `--yed-style`, then open in yEd | Labels, colors, and layout may need configuration |
| Reusable `.cnfx` preset | Open plain GraphML and apply a Properties Mapper configuration | Import/apply mappings, then run a layout |
| Automatically styled GraphML | Generate with `--yed-style` and open in yEd | Colors, labels, and initial positions are embedded; layout refinement is optional |

### Preset files

```text
presets/yed/
  relationship-nodes.cnfx
  relationship-edges.cnfx
  timeline-nodes.cnfx
```

For **plain relationship GraphML**:

1. Open the `.graphml` file in yEd Graph Editor.
2. Open **Edit → Properties Mapper**.
3. Import and apply `relationship-nodes.cnfx`, then `relationship-edges.cnfx` if edge labels are useful.
4. Try **Layout → Hierarchical**, with a left-to-right orientation and sufficient spacing.

For **plain timeline GraphML**, import and apply `timeline-nodes.cnfx`, then try a left-to-right **Hierarchical** layout. Timeline edges generally do not need visible `next_week` labels.

The `.cnfx` presets define **property mappings**; they do not automatically execute yEd layout algorithms or save positions for every graph.

### Automatic GraphML styling

Generate a styled relationship graph:

```powershell
gitlab-visualizer real-graph 123 --max-commits 15 --yed-style --output relationship-styled.graphml
```

Generate a styled timeline:

```powershell
gitlab-visualizer real-timeline 123 --start-date 2026-10-01 --end-date 2026-12-06 --yed-style --output timeline-styled.graphml
```

The styled exporter embeds labels, colored shapes, directional arrows, and initial node positions using yEd's GraphML graphics extensions. It also retains the original graph attributes. For large graphs, run **Layout → Hierarchical** in yEd to improve edge routing and spacing; embedded initial positions are not a full automatic layout algorithm.

### Visual conventions

| Node type | Default color |
| --- | --- |
| Project | Light blue `#BBD7F0` |
| GitLab member | Light green `#C5E8D5` |
| Recorded Git author (unverified) | Light amber `#F7DEAD` |
| Commit | Light gray `#E5E7EB` |
| Active week (one or more commits) | Light green `#C5E8D5` |
| Inactive week (zero commits) | Light amber `#F7DEAD` |

Colors describe entity categories or **recorded Git activity only**. They are not scores or judgments about student performance.

## Testing and preliminary visualization evaluation

Run all automated tests:

```powershell
pytest -q
```

The test suite includes model, API, pagination, graph construction, GraphML round-trip, styled-export, and visualization-consistency tests. Simulated HTTP responses allow tests to run without a live university GitLab connection.

The visualization-consistency tests compare plain and styled GraphML to check that node and edge relationships and original attributes are preserved. Visual readability was also explored manually in yEd by comparing plain, preset-styled, and automatically styled graphs using the same underlying project data and comparable hierarchical layouts.

This is a preliminary developer evaluation, **not** a formal instructor usability study. Further feedback can guide layout and label improvements.

## Interpretation and limitations

- The current commit retrieval uses the **default branch**. Commits only on other branches may be omitted.
- Recorded Git author signatures are **unverified** and are not automatically linked to GitLab accounts.
- Project membership does not necessarily mean a person is a student.
- A week with zero commits does not imply zero work: planning, review, local development, and activity on other branches may not appear.
- Commit counts do not directly measure effort, quality, or individual performance.
- The current GraphQL client supports authenticated queries, but REST supplies the main project/member/commit data used for graph construction.

The graphs are intended to **support instructor interpretation, not automate assessment**.

## Privacy and version control

Generated GraphML files can contain names, project details, commit titles, and other private information. Analyze only authorized projects, and do not publish or commit real student data. `*.graphml` files should be excluded by `.gitignore`, including files created for manual evaluation.

The `.cnfx` visualization presets contain reusable display mappings and may be committed, provided no private graph content has been included in them. Review staged files before pushing:

```powershell
git diff --cached --name-only
```

## Development status

- **Weeks 1–2:** Scope, requirements, and related work.
- **Weeks 3–4:** Python project structure, dataclasses, initial NetworkX graphs, and CLI.
- **Weeks 5–6:** GitLab REST/GraphQL communication, pagination, and API tests.
- **Weeks 7–8:** Real relationship and timeline graphs, unverified Git author representation, and GraphML integration tests.
- **Weeks 9–10:** Reusable yEd Properties Mapper presets, automatic yEd GraphML styling, and preliminary readability and consistency evaluation.

Further development will refine layouts, visualization usability, and evaluation while keeping graph interpretation central to the thesis.
