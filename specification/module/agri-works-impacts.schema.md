---
module: agri-works-impacts
name: Agricultural building change-of-use works and impacts
description: Proposed development, building works, impacts and risks for changes of use of agricultural buildings to dwellinghouses or flexible commercial use.
entry-date: '2026-10-20'
end-date: ''
fields:
- field: proposal-description
  description: Please describe the proposed development, including the siting and location of the building(s) if applicable.
  required: true
- field: natural-light-details
  required: true
  applies-if:
    application-type:
      in:
      - cho-agri-to-dwh
- field: buildings-extended
  required: true
  applies-if:
    application-type:
      in:
      - cho-agri-to-dwh
- field: impact-on-amenity
  description: Details of any impact of the proposed extension on the amenity of adjoining premises.
  required: true
  applies-if:
    all:
    - application-type:
        in:
        - cho-agri-to-dwh
    - field: buildings-extended
      value: true
- field: building-works-required
  description: Whether associated building works or other operations are required to convert the buildings to dwellinghouses under Class Q.
  required: true
  applies-if:
    application-type:
      in:
      - cho-agri-to-dwh
- field: design-details
  description: Details of the design and external appearance of the buildings for the associated building works or other operations, including partial demolition.
  required: true
  applies-if:
    all:
    - application-type:
        in:
        - cho-agri-to-dwh
    - field: building-works-required
      value: true
- field: transport-impacts
  description: Details of transport and highways impacts of the proposed development and how they will be mitigated.
  required: true
- field: noise-impacts
  required: true
- field: contamination-risks
  required: true
- field: flooding-risks
  required: true
notes: Permitted development rights under Schedule 2, Part 3, Class Q (agricultural buildings to dwellinghouses) and Class R (agricultural buildings to flexible commercial use).
---

This module captures section 7 of the [prior approval form for agricultural buildings to dwellinghouses, version ECAB 2024.2](https://ecab.planningportal.co.uk/uploads/appPDF/E2734Form044_england_en.pdf) and section 5 of the [prior approval form for agricultural buildings to flexible commercial use, version ECAB 2024](https://ecab.planningportal.co.uk/uploads/appPDF/E2734Form045_england_en.pdf).

For agricultural buildings to dwellinghouses, the proposal description includes the siting and location of the buildings. The extension amenity and building design questions retain their respective extension and building-works conditions.

For `building-works-required` in agricultural buildings to dwellinghouses:

Are any associated building works or other operations required to make this change?

Note that such works are restricted to those listed below that are reasonably necessary to convert the building(s) for use as a dwellinghouse:

- The installation or replacement of windows, doors, roofs, or exterior walls;
- The installation or replacement of water, drainage, electricity, gas or other services;
- Partial demolition to the extent reasonably necessary to carry out the works listed above.

Answer Yes or No.

Source: section 7 of the [prior approval application form for agricultural buildings to dwellinghouses (Class Q), version ECAB 2024.2](https://ecab.planningportal.co.uk/uploads/appPDF/E2734Form044_england_en.pdf).
