---
module: cls-r-eligib
name: Agricultural buildings to flexible commercial use eligibility
description: Eligibility information for a change of use from agricultural buildings to flexible commercial use.
notes: Permitted development rights under Schedule 2, Part 3, Class R (agricultural buildings to flexible commercial use).
entry-date: 2026-11-30
end-date: ''
fields:
  - field: cls-r-qualifying-use
    required: true
  - field: historic-agri-use
    required: true
  - field: existing-use-start-date
    description: Date the site was brought into use solely for agriculture as part of an established agricultural unit.
  - field: continuous-agri-use
    required: true
  - field: cls-r-floorspace-band
    required: true
  - field: has-location-restriction
    description: Whether any part of the land, site or building is in a safety hazard area or military explosives storage area, is a scheduled monument (or the site contains one), or is a listed building (or within the curtilage of a listed building).
    notes: Use the Class R location question and advice in this module body.
    required: true
rules:
  - rule: If historic-agri-use is false and the site was only brought into use after 3 July 2012, existing-use-start-date must be provided.
---

This module captures eligibility information from section 4 of the [prior approval form for agricultural buildings to flexible commercial use, version ECAB 2024](https://ecab.planningportal.co.uk/uploads/appPDF/E2734Form045_england_en.pdf).

For `has-location-restriction`, the source question is:

Is any part of the land, site or building:

- in a safety hazard area;
- in a military explosives storage area;
- a scheduled monument (or the site contains one);
- a listed building (or within the curtilage of a listed building).

Yes / No

If the answer is Yes, the source form states that the proposal will exceed the limits set by legislation. Applicants should not continue with this application and should seek advice from the local planning authority on the best course of action. This advice does not require software to block submission.
