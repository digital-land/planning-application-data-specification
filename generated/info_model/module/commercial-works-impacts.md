# Commercial building change-of-use works and impacts

Proposed development, dwellinghouse changes, impacts and risks for changes of use of commercial buildings, including specified sui generis uses, to dwellinghouses or mixed use including flats.

**Commercial building change-of-use works and impacts module**

| reference | name | description | only for application | requirement | notes |
| --- | --- | --- | --- | --- | --- |
| proposal-description | Proposal description | Description of the proposed development, including details of any dwellinghouses and other works proposed. |  | MUST |  |
| building-works-required | Building works required for change of use | Are any associated building works or other operations required to make this change? | cho-sui-to-dwh | MUST | Related to proposal-incl-building-operations, which records whether operations are included in a proposal. This field records whether the specified conversion works are required. The fields could potentially be combined following review of their meanings and uses; they remain distinct for now. |
| design-details | Design details | Details of the design and external appearance of the building in regard to the building works or other operations, including partial demolition. | cho-sui-to-dwh | MAY | Rule: is a MUST if `building-works-required` is `True` |
| natural-light-details | Natural light details | Details of the provision of adequate natural light in all habitable rooms of the proposed dwellinghouses. |  | MUST |  |
| net-dwellings-increase | Net increase in dwellings | Net increase in dwellinghouses, using the comparison specified below for the application type. |  | MUST |  |
| transport-impacts | Transport impacts | Details of transport impacts from the proposed development and how they will be mitigated, particularly to ensure safe site access. | cho-commercial-to-dwh, cho-sui-to-dwh | MUST |  |
| contamination-risks | Contamination risks | Details of contamination risks associated with the proposed development and how they will be mitigated. |  | MUST |  |
| flooding-risks | Flooding risks | Details of flooding risks associated with the proposed development and how they will be mitigated. |  | MUST | For Class Q applications, this question carries a conditional requirement for a flood risk assessment document, specified in the cho-agri-to-dwh application definition. That condition concerns the document, not whether the flooding-risk narrative is required. Section 7 does not collect structured answers establishing the trigger facts. |
| commercial-noise-impacts | Commercial noise impacts | Details of the impacts of noise from commercial premises on the intended occupiers of the proposed dwellinghouses and how they will be mitigated. | cho-commercial-to-dwh, cho-commercial-to-mixed | MUST |  |
| fire-safety-impacts | Fire safety impacts | Details of fire safety impacts on the intended occupants of the building. | cho-commercial-to-dwh | MAY |  |
| conservation-area-impacts | Conservation area impacts | Details of the impacts of the proposed change of use on the character or sustainability of the conservation area and how they will be mitigated. | cho-commercial-to-dwh | MAY |  |
| industrial-area-impacts | Industrial area impacts | Details of impacts on intended occupiers from introducing residential use into an area used for general or heavy industry, waste management, storage and distribution or a mix of these uses, and how they will be mitigated. | cho-commercial-to-dwh | MAY |  |
| local-service-loss-impacts | Local service loss impacts | Details of impacts on local service provision from the loss of a registered nursery or health centre through the proposed development and how they will be mitigated. | cho-commercial-to-dwh | MAY |  |
| launderette-loss-impacts | Launderette loss impacts | Details of the impact on adequate local service provision from the loss of the launderette. | cho-sui-to-dwh | MAY |  |
| domestic-waste-arrangements | Domestic waste arrangements | Details of arrangements for the storage and management of domestic waste. | cho-commercial-to-mixed | MUST |  |

**Validation rules**

- For cho-sui-to-dwh, launderette-loss-impacts must be provided if the building’s current use is a launderette.
- A site-specific flood risk assessment in submission-details.documents is required if the site is in Flood Zone 2 or 3 or an area with critical drainage problems.