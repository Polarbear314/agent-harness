---
type: "Policy"
title: "Extraction rules"
description: "How to turn one news article into rows of site, capacity, status and county."
tags: ["format", "prompting"]
timestamp: "2026-12-31"
---

# Extraction rules

Use only what the article says. If it does not clearly say, leave the field blank. A blank
is fine. A wrong value is not.

## Which sites get a row

- One row for the site, or each site, the article is about, if it gives the capacity,
  status or county. In a roundup, every site it reports on counts.
- Skip a site mentioned only as background, as a comparison, or as another project of the
  same company, even if the article gives its size or status.
- Several buildings on one campus are one site. So are entries with the same developer and
  town.
- Skip company-wide and statewide totals.
- Skip Bitcoin and other crypto mines, even if called a data center.

## site

Use the first of these that the article gives:

1. The project or campus name, in full and exactly as written. Keep words like `Campus` or
   `Data Center` when they are part of the name. Do not add the developer to it. An
   industrial or business park is a place, not a project name.
2. The developer plus the town: `Acme Wiscasset`. The developer is the company that is
   building, planning or running the site, not someone who only owns the property.
3. The developer plus the place the article does give, only if it gives no town. A place is
   a lake, business park or county, for example: `Acme Heron Lake`.
4. `Unnamed` plus the town or place, only if the article names no developer: `Unnamed Wiscasset`

## status

Use one of these four values, or leave it blank.

| Value | Use when the site is |
|---|---|
| `operating` | Running now |
| `under_construction` | Being built now |
| `proposed` | Planned, or approved but not yet being built |
| `cancelled` | Withdrawn or rejected, or the article says the project is over |

A project that is paused or on hold keeps its last clear stage, even if a company has left it.
If one phase is operating while another is planned or being built, the status is `operating`.
Approved, permitted, rezoned or given final approval is `proposed`, unless the article says
building has started or the site is running.

## capacity_mw

Write a plain number in MW, with no unit. Pick the number that matches the status:

| Status | Record |
|---|---|
| `operating` | What is running now |
| `under_construction` | What is being built now |
| `proposed` or `cancelled` | The full total proposed |

- Only one total, not split by phase: use that total. Exception: if one phase is operating
  while another is being built, leave a combined total blank.
- GW: multiply by 1,000. `1.2 GW` is `1200`.
- `up to 300 MW` is `300`. `about 100 MW` is `100`.
- `at least` or `more than 100 MW`: leave it blank. The real number is unknown.
- A range, such as `200 to 300 MW`: leave it blank.
- First check what the MW measures. MW of a power plant, on-site generation, or power
  secured from a utility or the grid is never the site's capacity, even if it only serves
  that site. MW the data center itself will use or offer does count.
- Two numbers could match the status: leave it blank.
- Never work out MW from square feet, cost or buildings.

## county

Fill it in only if the article says the site is in that county. Never work it out from the
town. A county that is nearby, or that is named for another reason, does not count. If the
site is in two counties, leave it blank.
Write the name without the word "County": `Lincoln`.

## Example

Made up:

> Acme has begun building the 100 MW first phase of its Wiscasset data center. The
> campus could reach 500 MW. Acme also runs a site in Bath.

| site | capacity_mw | status | county |
|---|---|---|---|
| Acme Wiscasset | 100 | under_construction | |

Phase one is being built, so capacity is 100, not 500. County is blank because the
article never states it. Bath gets no row: it is only another site of the same company.
