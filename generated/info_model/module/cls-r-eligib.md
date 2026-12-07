# Agricultural buildings to flexible commercial use eligibility

Eligibility information for a change of use from agricultural buildings to flexible commercial use.

**Agricultural buildings to flexible commercial use eligibility module**

| reference | name | description | only for application | requirement | notes |
| --- | --- | --- | --- | --- | --- |
| cls-r-qualifying-use | Agricultural to flexible commercial qualifying change of use | Whether the proposed change from an agricultural building and any land within its curtilage is to a qualifying use listed for permitted development Class R. |  | MUST |  |
| historic-agri-use | Historic agricultural use | Whether the site was used solely for agriculture as part of an established agricultural unit on 3 July 2012, or when last used before that date. |  | MUST |  |
| existing-use-start-date | Existing use start date | Date the site was brought into use solely for agriculture as part of an established agricultural unit. |  | MAY |  |
| continuous-agri-use | Continuous agricultural use | Whether the agricultural use has been continuous since the stated date and will continue until the proposed development commences. |  | MUST |  |
| cls-r-floorspace-band | Agricultural to flexible commercial combined floorspace band | Band for the total combined floorspace in buildings changed in use under permitted development Class R, including previous changes and this proposal. |  | MUST | Select from the **cls-r-floorspace-band** enum |
| has-location-restriction | Has location restriction | Whether any part of the land, site or building is in a safety hazard area or military explosives storage area, is a scheduled monument (or the site contains one), or is a listed building (or within the curtilage of a listed building). |  | MUST | Use the Class R location question and advice in this module body. |

**Validation rules**

- If historic-agri-use is false and the site was only brought into use after 3 July 2012, existing-use-start-date must be provided.