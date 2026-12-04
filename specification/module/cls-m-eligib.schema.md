---
module: cls-m-eligib
name: Sui generis to dwellinghouse eligibility
description: Eligibility information for a change of use from specified sui generis uses or mixed uses to dwellinghouses.
notes: Permitted development rights under Schedule 2, Part 3, Class M (specified sui generis uses or mixed uses to dwellinghouses).
entry-date: 2026-12-04
end-date: ''
fields:
  - field: cls-m-historic-use
    required: true
  - field: converted-floorspace-over-150sqm
    required: true
  - field: dimensions-exceeded
    required: true
  - field: meets-space-standard
    description: Will all the proposed new dwellinghouses have gross internal floor areas of at least 37 square metres, and comply with the nationally described space standard?
    required: true
  - field: has-location-restriction
    description: Whether the building is in any of the restricted areas listed below, is a listed building or is a scheduled monument.
    required: true
---

Applicants should not continue with this application and should seek advice from the local planning authority if they answer:

- No to `cls-m-historic-use`: the building did not have one of the qualifying uses on 20 March 2013, or when last used before that date.
- Yes to `converted-floorspace-over-150sqm`: the total combined floor space previously and currently proposed to change to dwellinghouses exceeds 150 square metres.
- Yes to `dimensions-exceeded`: the resulting building extends beyond the existing building at any point.
- No to `meets-space-standard`: not all proposed new dwellinghouses have a gross internal floor area of at least 37 square metres and comply with the nationally described space standard.
- Yes to `has-location-restriction`: the building is in one of the restricted areas listed below, is a listed building or is a scheduled monument.

---

For `has-location-restriction`, use the following source question and restrictions for this application:

Is the building:

- in a conservation area;
- in an area of outstanding natural beauty;
- in an area specified by the Secretary of State for the purposes of enhancement and protection of the natural beauty and amenity of the countryside;
- in the Broads;
- in a National Park;
- in a World Heritage Site;
- in a site of special scientific interest;
- in a safety hazard area;
- in a military explosives storage area;
- a listed building; or
- a scheduled monument.

Yes / No

Source: section 4 of the [prior approval form for specified sui generis uses to dwellinghouses, version ECAB 2021 RP](https://ecab.planningportal.co.uk/uploads/appPDF/E2734Form042_england_en.pdf).
