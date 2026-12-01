---
module: cls-g-eligib
name: Commercial buildings to mixed use including flats eligibility
description: Eligibility information for a change of use of commercial buildings to mixed use including flats.
notes: Permitted development rights under Schedule 2, Part 3, Class G (commercial buildings to mixed use including flats).
entry-date: 2026-12-01
end-date: ''
fields:
  - field: more-than-two-flats
    required: true
  - field: retains-commercial-use
    required: true
  - field: flats-above-other-use
    required: true
  - field: display-floor-flat
    required: true
  - field: meets-space-standard
    description: Will all the proposed flats have gross internal floor areas of at least 37 square metres, and comply with the nationally described space standard?
    notes: If the answer is No, the source form advises applicants not to continue with this application and to seek advice from the local planning authority. This does not require software to block submission.
    required: true
  - field: flat-occupancy-compliant
    required: true
---

This module captures eligibility information from section 4 of the [prior approval form for commercial buildings to mixed use including flats, version ECAB 2022](https://ecab.planningportal.co.uk/uploads/appPDF/E2734Form065_england_en.pdf).
