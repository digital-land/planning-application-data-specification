---
module: cls-c-eligib
name: Shop collection facility eligibility
description: Eligibility information for a proposed collection facility within the curtilage of a shop.
notes: Permitted development rights under Schedule 2, Part 7, Class C (click and collect facilities within the curtilage of a shop).
entry-date: 2026-12-01
end-date: ''
fields:
  - field: is-only-col-facility
    required: true
  - field: col-facility-siting-exceeded
    required: true
  - field: gross-floor-space-exceeds-20sqm
    required: true
  - field: height-over-4m
    description: Will the height of the proposed building or structure exceed 4 metres?
    notes: If the answer is Yes, the source form advises applicants not to continue with this application and to seek advice from the local planning authority. This does not require software to block submission.
    required: true
  - field: has-location-restriction
    description: Would any part of the proposed development be in any of the restricted locations listed below?
    notes: If the answer is Yes, the source form advises applicants not to continue with this application and to seek advice from the local planning authority. This does not require software to block submission.
    required: true
---

For `has-location-restriction`, use the following source question and locations for this application:

Would any part of the proposed development be:

- in a conservation area;
- in an area of outstanding natural beauty;
- in an area specified by the Secretary of State for the purposes of enhancement and protection of the natural beauty and amenity of the countryside;
- in the Broads;
- in a National Park;
- in a World Heritage Site;
- in a site of special scientific interest;
- within the curtilage of a scheduled monument;
- within the curtilage of a listed building.

Yes / No

Source: section 4 of the [prior approval form for a collection facility within the curtilage of a shop, version ECAB 2019 RP](https://ecab.planningportal.co.uk/uploads/appPDF/E2734Form051_england_en.pdf).
