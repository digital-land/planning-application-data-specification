---
module: commercial-works-impacts
name: Commercial building change-of-use works and impacts
description: Proposed development, dwellinghouse changes, impacts and risks for changes of use of commercial buildings to dwellinghouses or mixed use including flats.
entry-date: 2026-09-17
end-date: ''
fields:
- field: proposal-description
  description: Description of the proposed development, including details of any dwellinghouses and other works proposed.
  required: true
- field: natural-light-details
  required: true
- field: net-dwellings-increase
  required: true
- field: transport-impacts
  required: true
  applies-if:
    application-type:
      in:
      - cho-commercial-to-dwh
- field: contamination-risks
  required: true
- field: flooding-risks
  required: true
- field: commercial-noise-impacts
  required: true
- field: fire-safety-impacts
  applies-if:
    application-type:
      in:
      - cho-commercial-to-dwh
- field: conservation-area-impacts
  applies-if:
    application-type:
      in:
      - cho-commercial-to-dwh
- field: industrial-area-impacts
  applies-if:
    application-type:
      in:
      - cho-commercial-to-dwh
- field: local-service-loss-impacts
  applies-if:
    application-type:
      in:
      - cho-commercial-to-dwh
- field: domestic-waste-arrangements
  applies-if:
    application-type:
      in:
      - cho-commercial-to-mixed
  required: true
rules:
  - rule: A site-specific flood risk assessment in submission-details.documents is required if the site is in Flood Zone 2 or 3 or an area with critical drainage problems.
notes: Permitted development rights under Schedule 2, Part 3, Class MA (commercial, business and service use to dwellinghouses) and Class G (commercial buildings to mixed use including flats).
---

This module captures section 6 of the [prior approval form for commercial, business and service use to dwellinghouses, version ECAB 2024.1](https://ecab.planningportal.co.uk/uploads/appPDF/E2734Form064_england_en.pdf) and section 5 of the [prior approval form for commercial buildings to mixed use including flats, version ECAB 2022](https://ecab.planningportal.co.uk/uploads/appPDF/E2734Form065_england_en.pdf).
