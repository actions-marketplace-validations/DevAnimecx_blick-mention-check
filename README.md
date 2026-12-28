# Blick Mention Check

[![AI-answer readiness](https://img.shields.io/badge/AI--answer%20readiness-checked-blueviolet)](https://github.com/DevAnimecx/blick-mention-check)
[![Marketplace](https://img.shields.io/badge/GitHub%20Action-v1-blue)](https://github.com/DevAnimecx/blick-mention-check/releases/tag/v1)

A GitHub Action that scores a site's **AI-answer readiness** out of 100 —
how likely AI assistants are to find, understand, and mention it.

## Scoring

| Check | Points | What it looks for |
| --- | ---: | --- |
| `llms.txt` | 25 | Non-empty `/llms.txt` at the site root |
| Schema | 25 | Schema.org JSON-LD on the homepage |
| Sitemap | 25 | `/sitemap.xml`, or a `Sitemap:` line in `robots.txt` |
| Meta | 25 | Meta description **and** Open Graph tags |

The step fails when the score is below `min-score`, and the breakdown is
written to the job summary.

## Usage

Add `.github/workflows/ai-readiness.yml` to your repo:

```yaml
name: AI-answer readiness
on: [push, workflow_dispatch]
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: DevAnimecx/blick-mention-check@v1
        with:
          url: https://example.com
          min-score: "50"
```

Then show the status in your own README with a workflow badge:

```markdown
[![AI-answer readiness](https://github.com/OWNER/REPO/actions/workflows/ai-readiness.yml/badge.svg)](https://github.com/OWNER/REPO/actions/workflows/ai-readiness.yml)
```

## Inputs

| Input | Required | Default | Description |
| --- | --- | --- | --- |
| `url` | yes | — | Site URL to check |
| `min-score` | no | `50` | Minimum passing score (0–100) |

## Outputs

| Output | Description |
| --- | --- |
| `score` | AI-answer readiness score (0–100) |

## Run locally

```bash
python3 check.py https://example.com --min-score 50
```

No dependencies — Python 3 standard library only.
