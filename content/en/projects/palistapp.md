---
title: "PalistApp"
description: "How I built PalistApp to turn scattered Spanish canoeing results into searchable race histories with Go, PostgreSQL and React."
weight: 1
blurb: "Paddlers can compare race results across seasons in Spain. The site handled **over 100,000 requests in its first four days**."
date: 2025-04-10
---

I wanted to know how my race times had changed over several seasons. As a competitive kayaker in Spain, that meant finding each regatta’s results, opening a PDF and searching for my name. I built PalistApp so paddlers and coaches could look up a whole racing history in one place.

---

**Links:** [Website](https://www.palistapp.com)

{{< screenshot src="palistapp.webp" alt="PalistApp home screen with links to paddlers, regattas and credits." caption="Start with a paddler to follow a career or a regatta to compare race results." >}}

## When two names belong to one paddler

A misspelled surname can split one paddler’s results across two profiles. A duplicate ID can do the opposite and put two people’s times on the same record. Either way, a comparison across seasons becomes misleading.

I wrote a scraper to collect published results from several sources. Before loading them into PostgreSQL, I standardized date formats, cleaned up variations in names and checked for duplicate IDs.

## From the archive to the riverbank

At a regatta, I want to check results on my phone. Back home, I might want to compare a decade of races. Those two uses shaped how I built the app.

- **PostgreSQL** stores the relationships between paddlers, races and results. I indexed the tables to speed up lookups across seasons.
- **Go** serves the results through an API. I aimed for response times under 100 ms on Render’s free tier.
- **React and TypeScript** power the interface. I designed the results tables to keep times and placements readable on a phone.

## The first four days

PalistApp handled **more than 100,000 requests** in its first four days on that free tier. Paddlers, coaches and the Spanish canoeing federation have used it to look up results.

The [technical write-up]({{< relref "blog/palistapp" >}}) goes deeper into the scraper, the 843 name-alias rules, the integrity checks and the Go API.
