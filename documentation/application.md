# Applications

As we move from narrative specifications to declarative models, we need a consistent way to describe applications. 

The application interface defines the application, what legislation underpins it and what is required to submit an application of that type - including any specific fields for that application and the required modules.

A declarative definition of application types supports programmatic conformance checking, dynamic form generation, and structured communication between systems, while remaining implementation-agnostic.

## Benefits

Like [modules](module.md), applications benefit from being:

* **Explicit** it clearly states what is required
* **Reuse** of modules across applications types make the data more consistent
* **Testable** can drive conformance checks and interface expectations
* **Supports validation and guidance** generation for applicants and services


Breaking that down some of the benefits include:

For MHCLG and admins:

* reusable, explicit module definitions
* easier validation, and documentation
* more consistent data
* clarity of what is required

For suppliers and community:

* clear contract of what’s required, and when
* easier to validate payloads against requirements
* helps everyone "speak the same language" when it comes to data

## Decision made

**Applications should be defined by MHCLG**
Each application is defined in legislation and MHCLG should use that to define what is required to be submitted for the application

Some application types can be submitted together as a combined application. These combinations are not open-ended. They come from a controlled list of policy-approved combinations, and the specification derives the combined application from the member application types rather than maintaining a separate hand-written definition for each combination. See [decision record 0012](design-decisions/0012-use-a-controlled-list-for-combined-application-types.md).

Every application includes the `submission-details` field for information about the submitted payload itself, such as the submission reference, application types, planning authority, submitted time and uploaded documents. See [submission details](submission-details.md).

## Resolving application definitions

An application definition can use `extends` to inherit fields and modules from a parent application. The child should list only additional fields and modules, or deliberate field overrides. Do not repeat an inherited entry unchanged.

Before constructing or validating an application payload, resolve its definition:

1. Resolve the parent application, including any ancestors. Where there are multiple parents, visit them in declared order.
2. Start with its resolved fields and modules.
3. Add the child's fields and modules, keeping one entry per reference.
4. Where the child deliberately overrides a field, replace the whole inherited field entry. Attributes omitted from the replacement are not retained from the parent entry.

The resulting field and module references define the top-level payload properties.

These excerpts show how inheritance works:

```yaml
# Parent definition
application: prior-approval
fields:
  - field: submission-details
    required: true
  - field: additional-data
---
# Child definition
application: pa-storey
extends: prior-approval
modules:
  - module: desc-work-impacts-risks
```

`pa-storey` inherits both fields without declaring them locally. Its resolved definition also includes the parent's modules and the additional modules declared by the child. Omit `fields` when there are no local additions or overrides.

The resulting JSON payload is keyed by field or module reference. Current application definitions set `allow-additional-properties: false`: an unknown top-level name fails validation, including the old `additional-properties` name. Do not enable unrestricted top-level properties to accommodate local or supplier data. Any exception would need its own reason and review.

The defined `additional-data` field is optional. Use it only when information outside the national fields and modules needs to travel with the submission. Its value must be an object; the national schema does not validate its contents. It cannot replace standard information, and receiving systems need an agreement to interpret anything inside it. The [full planning application example](../specification/example/application-type/full--ex1001.json) shows its placement.

**Attributes of application definitions**

* `application` -  unique identifier for the application (e.g. `hh`)
* `name`
* `description`
* `synonyms` - other names used for the application type
* `legislation` - provides a link for legal context
* `extends` - parent application reference, or ordered list of parent references, from which fields and modules are inherited
* `fields[]` - locally declared top-level fields: additions or deliberate overrides of inherited fields
* `modules` - locally declared modules, added to those inherited from the parent
* `allow-additional-properties` - whether unknown top-level properties are allowed; current application definitions set this to `false`
* `entry-date`
* `end-date` - for deprecating applications
* `rules`

**Applications should reference fields and modules by ID**
With the field and modules definitions defined elsewhere.

### Still to decide

* If `fields` and `modules` need to be separate lists. The `fields` list includes `submission-details` and `additional-data`. The modules are also top-level properties, but represent form sections. Our current thinking is:
  * Field components describe reusable data shapes — what structured data looks like.
  * Modules define reusable form sections — where and when that data is collected in an application.
  * The two work together: fields define structure, modules define context.
* Should the definition include other details that could be useful for submission and back-office systems, such as, details of the expected turn around times, so that these are also codified?

### Examples

The `hh` application
```yaml
---
application: hh
name: Householder planning application
description: A simplified process for applications to alter or enlarge a single house (but not a flat), including works within the boundary/garden
synonyms: []
legislation:
  - https://www.legislation.gov.uk/ukpga/1990/8/section/62
notes: ''
entry-date: 2025-01-07
start-date: ''
end-date: ''
fields:
  - field: submission-details
    required: true
  - field: additional-data
modules:
  - module: access-rights-of-way
  - module: agent-contact
  - module: agent-details
  - module: applicant-contact
  - module: applicant-details
  - module: bng
  - module: checklist
  - module: conflict-of-interest
  - module: declaration
  - module: materials
  - module: ownership-certs
  - module: parking
  - module: pre-app-advice
  - module: proposal-details
  - module: site-details
  - module: site-visit
  - module: trees-hedges
allow-additional-properties: false
---
```

### Validation rules for application definitions

* the resolved application must include required `submission-details`
* the resolved application must include optional `additional-data`; current application definitions set `allow-additional-properties: false`
* `make checks` rejects repeated field references within a local `fields` list and local entries identical to their resolved inherited entry; a different entry for the same inherited reference is allowed as an override
* each `field` of `fields` must be defined in the set of specification fields
* the resolved application must contain the modules required for that application type; a child may inherit them from its parent
* each `module` must be defined in the list of modules
* `legislation` attribute must not be empty
