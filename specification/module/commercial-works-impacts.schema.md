---
module: commercial-works-impacts
name: Commercial building change-of-use works and impacts
description: Proposed development, dwellinghouse changes, impacts and risks for changes of use of commercial buildings, including specified sui generis uses, to dwellinghouses or mixed use including flats.
entry-date: 2026-09-17
end-date: ''
fields:
- field: proposal-description
  description: Description of the proposed development, including details of any dwellinghouses and other works proposed.
  required: true
- field: building-works-required
  description: Are any associated building works or other operations required to make this change?
  applies-if:
    application-type:
      in:
      - cho-sui-to-dwh
  required: true
- field: design-details
  description: Details of the design and external appearance of the building in regard to the building works or other operations, including partial demolition.
  applies-if:
    application-type:
      in:
      - cho-sui-to-dwh
  required-if:
  - field: building-works-required
    value: true
- field: natural-light-details
  required: true
- field: net-dwellings-increase
  description: Net increase in dwellinghouses, using the comparison specified below for the application type.
  required: true
- field: transport-impacts
  required: true
  applies-if:
    application-type:
      in:
      - cho-commercial-to-dwh
      - cho-sui-to-dwh
- field: contamination-risks
  required: true
- field: flooding-risks
  required: true
- field: commercial-noise-impacts
  required: true
  applies-if:
    application-type:
      in:
      - cho-commercial-to-dwh
      - cho-commercial-to-mixed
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
- field: launderette-loss-impacts
  applies-if:
    application-type:
      in:
      - cho-sui-to-dwh
- field: domestic-waste-arrangements
  applies-if:
    application-type:
      in:
      - cho-commercial-to-mixed
  required: true
rules:
  - rule: For cho-sui-to-dwh, launderette-loss-impacts must be provided if the building’s current use is a launderette.
  - rule: A site-specific flood risk assessment in submission-details.documents is required if the site is in Flood Zone 2 or 3 or an area with critical drainage problems.
notes: Permitted development rights under Schedule 2, Part 3, Class MA (commercial, business and service use to dwellinghouses), Class G (commercial buildings to mixed use including flats) and Class M (specified sui generis uses or mixed uses to dwellinghouses).
---

This module captures section 6 of the [prior approval form for commercial, business and service use to dwellinghouses, version ECAB 2024.1](https://ecab.planningportal.co.uk/uploads/appPDF/E2734Form064_england_en.pdf) and section 5 of the [prior approval form for commercial buildings to mixed use including flats, version ECAB 2022](https://ecab.planningportal.co.uk/uploads/appPDF/E2734Form065_england_en.pdf).

For `building-works-required` in specified sui generis uses to dwellinghouses:

Are any associated building works or other operations required to make this change?

Note that such works are restricted to those reasonably necessary to convert the building for use as a dwellinghouse (including partial demolition).

Yes / No

For `design-details`:

If yes, please provide details of the design and external appearance of the building in regard to these building works or other operations (including partial demolition):

Source: section 5 of the [prior approval form for specified sui generis uses to dwellinghouses, version ECAB 2021 RP](https://ecab.planningportal.co.uk/uploads/appPDF/E2734Form042_england_en.pdf).

For `net-dwellings-increase`, compare the number of dwellinghouses proposed by the development with:

- For commercial buildings to dwellinghouses (Class MA) and commercial buildings to mixed use including flats (Class G): the number of dwellinghouses in the existing building.
- For specified sui generis uses to dwellinghouses (Class M): the number of dwellinghouses on the site immediately prior to the development.
