---
application: cho-agri-to-flexcom
extends: prior-approval
name: 'Prior approval: Agricultural buildings to flexible commercial use'
description: Prior approval for a change of use of agricultural buildings and land within their curtilage to flexible commercial use.
notes: Permitted development rights under Schedule 2, Part 3, Class R (agricultural buildings to flexible commercial use).
entry-date: 2026-11-30
start-date: ''
end-date: ''
legislation:
  - https://www.legislation.gov.uk/uksi/2015/596/schedule/2/part/3
fields:
  - field: submission-details
    required: true
  - field: additional-data
modules:
  - module: agri-works-impacts
  - module: cls-r-eligib
rules:
  - rule: A site-specific flood risk assessment in submission-details.documents is required if the site is in Flood Zone 2 or 3 or an area with critical drainage problems.
allow-additional-properties: false
---

This definition covers the [prior approval form for agricultural buildings to flexible commercial use, version ECAB 2024](https://ecab.planningportal.co.uk/uploads/appPDF/E2734Form045_england_en.pdf).
