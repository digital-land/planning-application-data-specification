# planning_application_specification

Python package for loading and querying the planning application specification. A built wheel includes a snapshot of the canonical resources.

This package is being introduced gradually so existing `/bin` scripts can move onto it in small safe steps. The current interface is intentionally small.

The current package has four kinds of query:

- canonical lookup for definitions as they exist in the source data
- discovery queries for where specification elements are used
- applicable views for codelists filtered by selection context
- resolved views for fields as used within a module or component
- application lookup for canonical single application types and controlled combined application types

## Getting started

With an installed wheel, `Specification.load()` reads its bundled resources from any working directory:

```python
from planning_application_specification import Specification
from planning_application_specification.specification import SelectionContext

spec = Specification.load()

tenure_type = spec.codelist("tenure-type")
print(tenure_type.name)
print(len(tenure_type.items))

gla_full_tenure_type = tenure_type.applicable(
    selection=SelectionContext(
        specification_profile="gla",
        application_type="full",
    )
)
print(len(gla_full_tenure_type.items))

householder = spec.application("hh")
print(householder.name)
print(householder.application_types)

householder_listed = spec.application(["hh", "lbc"])
print(householder_listed.name)
print(householder_listed.application_types)
```

During development, load authored files from an explicit repo path:

```python
spec = Specification.load("/path/to/planning-application-data-specification")
```

An editable source install has no copied resource snapshot, so pass the checkout root explicitly. If the bundle is absent and no path is supplied, `Specification.load()` raises `FileNotFoundError`. `loader.load_needs()` follows the same default and accepts `root_path` for a local checkout.

## Current scope

The implemented package currently supports:

- loading the bundled specification model or an explicit local repo checkout
- canonical single-application lookup and controlled combined-application lookup
- canonical codelist lookup
- canonical field, component and module lookup
- component usage lookup across canonical field definitions and direct module usages
- codelist usage lookup across canonical field definitions and direct module/component field usages
- applicable codelist filtering using selection context
- resolved field lookup for module or component context with static override merging
- resolved container item lookup that preserves mixed authored order for plain fields and component-reference rows

Current V1 boundary:

- works against the installed canonical snapshot or an explicit local checkout
- evaluates codelist applicability from usage data using selection context
- evaluates field `applies-if` only for `application-type` conditions, including those inside nested `all` and `any` groups
- preserves the complete `applies-if` rule for consumers; `applies=True` means the application-type conditions allow the field, not that any answer conditions have been satisfied
- exposes `required-if` as raw rule data and does not execute answer-dependent rules

## Application field inheritance

Application authors should not repeat inherited fields or modules unchanged. Declare only additions and deliberate field overrides in child definitions. See [Resolving application definitions](../documentation/application.md#resolving-application-definitions).

The resolver handles repeated field references as replacements, allowing deliberate overrides. This behaviour does not require authors to redeclare inherited fields. `make checks` rejects unchanged inherited field repetitions and duplicate references within a local `fields` list.

Single application definitions resolve application-level fields through `extends`, as well as modules. `application.items`, `field_usages` and `component_usages` include inherited fields; combined applications merge these effective items using their existing deduplication rules.

For a single application, `application.resolved_fields` contains ordered `ApplicationField` records: `definition` preserves the effective authored entry (including omitted attributes), and `inherited_from` identifies its ancestor or is `None` for a locally authored entry. For example, `outline-some` inherits required `submission-details` and optional `additional-data` from `outline`. Original authored tables remain unchanged.

Parents are visited in declared order before local fields. A repeated reference replaces the whole entry without moving its position; an omitted attribute in a child replacement does not inherit that attribute from the parent entry. Shared ancestors are visited once per resolution and cyclic revisits are skipped, preserving the previous viewer traversal. Missing parents are skipped. These traversal rules prevent recursion but do not validate malformed inheritance graphs.

`application.is_base_type` identifies an authored base application. `application.resolved_modules` follows the same order as `application.modules`. Each entry has `module`, `included_by` and `is_inherited`. `included_by` lists the applications that explicitly include the module, including ancestors; `is_inherited` is true only when the requested single application does not include it directly. A child that includes a parent module again has both references in `included_by` and is not marked inherited. Module definitions are not overridden by inheritance.

For a combination, `resolved_modules` also exposes `contributing_members`: the member application references whose effective modules contribute that module. Combination membership does not set `is_inherited`; `included_by` still identifies the actual explicit includers, which can be ancestors of those members. Application-type `applies-if` checks include parent types, including transitive parents and members of a combined selection.

## Combined applications

Combined applications are supported as a controlled list of active combinations defined in `specification/combined-application-types.csv`.

Use:

- `spec.application("hh")` for a canonical single application type
- `spec.application(["hh", "lbc"])` for a controlled combined application type

Combined applications currently:

- normalise member order before lookup
- reject unknown combinations with `KeyError`
- reject recognised but inactive combinations with `ValueError`
- expose a deduped union of member modules
- expose merged application-level items

`spec.combined_applications()` returns current resolved combinations in CSV source order, including their names, descriptions and entry/start/end metadata. References are normalised before lookup. Current means a populated `start-date` and an empty `end-date`; dates are activation markers, not comparisons with today's date. A future populated start date therefore counts as started, and any populated end date counts as ended.

Individual combination lookup rejects unstarted and ended combinations. Module-usage queries and the compatibility `get_active_combined_application_refs` helper use the same rule. This changes the previous package behaviour that allowed ended combinations.

The CLI uses the same resolution through `python spec.py inspect application 'hh;lbc'` and `python spec.py inspect uses application 'hh;lbc'`.

Example:

```python
householder = spec.application("hh")
householder_listed = spec.application(["hh", "lbc"])

print(householder.ref)  # hh
print(householder_listed.ref)  # hh;lbc
print(householder_listed.is_combined)  # True
```

## Resolving a named specification

```python
spec = Specification.load()
planning_data = spec.specification("planning-application-data")
datasets = planning_data.datasets()
dataset = planning_data.dataset("decision-condition")
fields = planning_data.resolve_container_items(dataset="decision-condition")
field = planning_data.resolve_field("discharged-by", dataset="decision-condition")
print(field.target_dataset)  # decision-notice
```

The returned `SpecificationDefinition` exposes `ref` and `name`. Datasets expose `ref`, `name`, `description` and `base`. Dataset membership and order follow the specification. An explicit field list determines field membership and order; omitting `fields` includes all dataset fields in dataset order, while `fields: []` includes none. Unknown or unselected references raise `KeyError`.

Resolved results retain `base` and `usage.overrides` (only specification-authored settings), and expose `dataset_field` and `specification_ref`. Names and descriptions use explicit specification settings before the resolved dataset value. Requirement levels fall back to the dataset when omitted, unlike view publication requirements. Datatype, cardinality, codelist and target dataset retain the dataset's meaning: matching repeated declarations are accepted, conflicting declarations raise `ValueError`. Record filters belong in views. No record processing occurs.

The `target_dataset` property is also available on ordinary resolved fields, component references and view fields. This is relationship metadata, not a generated URL. Existing authored definitions and their ordering are unchanged by resolution.

## Resolving views

```python
view = spec.view("national-public")  # also accepts "national-public-view"
datasets = view.datasets()
dataset = view.dataset("planning-application")
fields = view.resolve_container_items(dataset="planning-application")
field = view.resolve_field("description", dataset="planning-application")
print(field.requirement_level)
print(field.usage.overrides)
print(field.dataset_field)
print(dataset.record_inclusion)
```

Only explicitly selected datasets and fields are returned, in authored order. Unselected lookups raise `KeyError`. Invalid view definitions raise `ValueError` with the same messages used by integrity checks. Dataset results expose `ref`, `name`, `description`, `base` and `record_inclusion` (a copied rule dictionary or `None`). Filters are exposed, not executed.

View fields retain the resolved-field interface, adding `dataset_field` and `view_ref`. `base` remains the canonical field; `usage.overrides` contains only view-authored overrides. Name and description use view, then dataset, then base precedence; an explicitly empty string is an override. Datatype and cardinality come from the dataset and cannot be overridden. `requirement_level` is the view's value or `None`, never inherited. The same convenience property is available on existing resolved fields and component references. Structural component fields remain whole selected fields; the view does not select inside components.

Underlying dataset applicability remains accessible on the resolved result and on `dataset_field`; this interface does not evaluate view-specific conditions or record filters. See [Creating views](../documentation/views.md) for authoring rules.

## Choosing the right method

Resolved fields and component references expose `codelist`: the usage's non-empty codelist override, otherwise the base field's codelist, or `None` when neither supplies one. Empty or null overrides retain the base codelist. View fields expose their underlying dataset field's effective codelist. This property returns a reference only; it does not load or filter codelist values. Authored overrides remain available through `usage.overrides`.

Dataset resolution uses the same API and override rules as modules and components:

```python
dataset = spec.dataset("planning-application")
field = spec.resolve_field("officer-name", dataset="planning-application")
items = spec.resolve_container_items(dataset="planning-application")
```

`dataset(...)` returns the canonical dataset. The resolvers return effective field properties and preserve authored item order, including component references. Results identify their `container_kind` as `dataset`. Requirement levels and dataset relationships remain available in `result.usage.overrides`; conditions use the existing `selection` behaviour. Base definitions remain available through `result.base`.

The keyword-only `dataset` argument cannot be combined with `module` or `component`. A field lookup addresses a direct dataset field, including a field referencing a component; it does not search inside nested components. Unknown datasets and absent fields raise `KeyError`. Existing module/component calls remain supported. This resolves canonical datasets only, not profile or view selections and overrides.

Use canonical lookup when you want the base definition:

- `spec.application(ref)` for an application view over a canonical single application definition
- `spec.applications_with_module(ref)` when you want the application types, including active controlled combined application types, that include a given module
- `spec.field_usages(ref)` when you want the datasets, modules and components that directly use a field
- `spec.component_usages(ref)` when you want the fields and modules that directly use a component
- `spec.codelist_usages(ref)` when you want to find fields, modules and components that use a codelist, including usage-level codelist overrides
- `spec.codelist(ref)` for the source codelist
- `spec.field(ref)`, `spec.component(ref)` and `spec.module(ref)` for canonical definitions

Use contextual lookup when you want the specification as it applies in a particular situation:

- `spec.application([ref1, ref2])` for an active controlled combined application type using the same public shape
- `spec.codelist(ref).applicable(selection=...)` when codelist items may vary by profile or application type
- `spec.resolve_field(...)` when a field may carry local usage overrides or conditional applicability inside a module or component
- `spec.resolve_container_items(...)` when you need the ordered mixed rows of a module or component as authored

## API index

## `Specification`

Defined in [specification.py](/Users/colm/code/mhclg/digital-land/planning-application-data-specification/planning_application_specification/specification.py).

### `Specification.load(path: str | Path | None = None) -> Specification`

Load the specification from a local checkout of this repository.

Arguments:

- `path`: optional path to the repo root. If omitted, the loader tries to detect the repo root from the current working directory and its parents.

Returns:

- a `Specification` instance with loaded tables and compiled indexes

Raises:

- `FileNotFoundError` if the repository root cannot be found

Example:

```python
spec = Specification.load()
spec = Specification.load("/path/to/repo")
```

### `Specification.codelist(ref: str) -> Codelist`

Return a canonical codelist by reference.

This returns the source codelist definition without applying usage rules. To get the filtered set of items for a particular profile or application type, call `.applicable(selection=...)` on the returned object.

Arguments:

- `ref`: codelist reference, for example `"tenure-type"`

Returns:

- a `Codelist` object

Raises:

- `KeyError` if the codelist is not defined

Example:

```python
tenure_type = spec.codelist("tenure-type")
```

### `Specification.application(ref: str | list[str])`

Return an application view for either a canonical single application or a derived controlled combined application.

Arguments:

- `ref`: a single application type reference such as `"hh"`, or a list of application type references such as `["hh", "lbc"]`

Returns:

- an `ApplicationDef` view for a single or combined application
- `application_types`, `name`, `description` and `modules` are available in both cases
- combined applications set `is_combined=True`
- combined applications also expose lifecycle metadata carried in `combined-application-types.csv`, such as `entry_date`, `start_date`, `end_date`, and `notes`
- combined applications derive `allow_additional_properties` with AND semantics across member applications
- combined applications expose a deduped union of application-level `items`, `field_usages`, and `component_usages`
- input order does not matter for combined applications, so `["lbc", "hh"]` resolves as `hh;lbc`

Raises:

- `KeyError` if the single application or combined application is unknown
- `ValueError` if the combined application is recognised but not yet active

Example:

```python
householder = spec.application("hh")
householder_listed = spec.application(["hh", "lbc"])
```

### `Specification.applications_with_module(ref: str) -> tuple[ApplicationDef, ...]`

Return the application definitions that include a given module.

This is a query over the loaded application model. It uses the resolved module sets already carried on canonical `ApplicationDef` objects, including inherited modules where applicable. It also derives active controlled combined application views and includes them when the combined application uses the module.

Arguments:

- `ref`: module reference, for example `"proposal-details"`

Returns:

- a tuple of `ApplicationDef` objects sorted by application ref
- active controlled combined application views are included when they use the module

Raises:

- `KeyError` if the module is not defined

Example:

```python
applications = spec.applications_with_module("proposal-details")
refs = [application.ref for application in applications]
```

### `Specification.field_usages(ref: str) -> FieldUsages`

Return the canonical dataset, module and component definitions that directly use a given field, along with the matching authored `FieldUsage`.

This is a discovery query over the loaded specification model. It reports direct usages inside dataset, module and component contents. It does not resolve one selected contextual view and it does not recurse through nested component contents on behalf of a container.

Arguments:

- `ref`: field reference, for example `"description"`

Returns:

- a `FieldUsages` object with `datasets`, `modules` and `components`
- each entry is a `FieldUsageMatch` containing the containing definition object and the matching `FieldUsage`

Raises:

- `KeyError` if the field is not defined

Example:

```python
usages = spec.field_usages("description")
dataset_refs = [match.container.ref for match in usages.datasets]
module_refs = [match.container.ref for match in usages.modules]
```

### `Specification.component_usages(ref: str) -> ComponentUsages`

Return the canonical field definitions and module definitions that directly use a given component.

This is a discovery query over the loaded specification model. It reports fields whose canonical definition references the component, and modules whose direct authored field rows resolve to that component. It does not recurse through nested components.

Arguments:

- `ref`: component reference, for example `"applicant"`

Returns:

- a `ComponentUsages` object with `fields` and `modules`
- `fields` contains canonical `FieldDef` objects whose base definition references the component
- `modules` contains `FieldUsageMatch` entries for module field usages whose field resolves to the component

Raises:

- `KeyError` if the component is not defined

Example:

```python
usages = spec.component_usages("applicant")
field_refs = [field.ref for field in usages.fields]
module_refs = [match.container.ref for match in usages.modules]
```

### `Specification.codelist_usages(ref: str) -> CodelistUsages`

Return the fields, modules and components that use a given codelist.

This is a discovery query over the loaded specification model. It reports both canonical field definitions and direct module or component usages where the effective codelist is the requested codelist.

A codelist can come from either:

- the canonical field definition, via `FieldDef.codelist`
- a module or component field usage override, via `FieldUsage.overrides["codelist"]`

For usage matches, the effective codelist is read as:

```python
usage.overrides.get("codelist", usage.original.codelist)
```

This means `codelist_usages(...)` can find cases where a field does not have a canonical codelist, but is used as an enum in a specific module or component.

Arguments:

- `ref`: codelist reference, for example `"applicant-interest-type"`

Returns:

- a `CodelistUsages` object with `fields`, `modules` and `components`
- `fields` contains canonical `FieldDef` objects whose base definition references the codelist
- `modules` contains `FieldUsageMatch` entries for module field usages whose effective codelist matches
- `components` contains `FieldUsageMatch` entries for component field usages whose effective codelist matches

Raises:

- `KeyError` if the codelist is not defined

Example:

```python
usages = spec.codelist_usages("applicant-interest-type")

field_refs = [field.ref for field in usages.fields]
module_refs = [match.container.ref for match in usages.modules]

for match in usages.modules:
    field_ref = match.usage.original.ref
    codelist_ref = match.usage.overrides.get(
        "codelist",
        match.usage.original.codelist,
    )
    print(match.container.ref, field_ref, codelist_ref)
```

For example, a codelist can appear in `usages.fields` when a canonical field definition names it directly, and in `usages.modules` or `usages.components` when a module or component field usage has that effective codelist.

### `Specification.field(ref: str)`

Return a canonical field definition by reference.

This does not apply module or component usage overrides. Use `spec.resolve_field(...)` when you need the field as used in context.

Arguments:

- `ref`: field reference, for example `"description"`

Returns:

- the compiled field definition object

Raises:

- `KeyError` if the field is not defined

Example:

```python
field = spec.field("description")
```

### `Specification.component(ref: str)`

Return a canonical component definition by reference.

Arguments:

- `ref`: component reference, for example `"bedroom-count"`

Returns:

- the compiled component definition object

Raises:

- `KeyError` if the component is not defined

Example:

```python
component = spec.component("bedroom-count")
```

Returned component definitions currently expose:

- `ref`
- `name`
- `description`
- `rules`: canonical component rule list from `rules` or `validation`
- `items`: ordered mixed usage list
- `field_usages`: field usages contained by the component
- `component_usages`: nested component usages contained by the component

### `Specification.module(ref: str)`

Return a canonical module definition by reference.

Arguments:

- `ref`: module reference, for example `"proposal-details"`

Returns:

- the compiled module definition object

Raises:

- `KeyError` if the module is not defined

Example:

```python
module = spec.module("proposal-details")
```

Returned module definitions currently expose:

- `ref`
- `name`
- `description`
- `rules`: canonical module rule list from the module definition
- `items`: ordered mixed usage list
- `field_usages`: field usages contained by the module
- `component_usages`: component usages contained by the module

Returned field definitions currently expose canonical field metadata including:

- `ref`
- `name`
- `datatype`
- `codelist`
- `required`
- `description`
- `notes`
- `component`
- `cardinality`

### `Specification.resolve_field(ref: str, module: str | None = None, component: str | None = None, selection: SelectionContext | None = None) -> ResolvedField`

Return a resolved field view for a specific structural context.

Use this when canonical lookup is not enough and you need the field as used within a module or component.

Arguments:

- `ref`: field reference
- `module`: optional module reference
- `component`: optional component reference
- `selection`: optional selection context used for `applies-if`

Rules:

- at least one of `module` or `component` must be provided
- if `module` is provided, the field is resolved in that module context
- if `component` is provided without a module, the field is resolved in that canonical component context
- if both are provided, the field is resolved in that component as reached within the module

Current behaviour:

- merges static override attributes from the field usage on top of the canonical field definition
- returns `required-if` as raw rule data
- evaluates `applies-if` only for `application-type` conditions, including those inside nested `all` and `any` groups
- preserves answer conditions without evaluating them; consumers must evaluate these before treating the field as in scope
- returns a resolved field even when it does not apply, with `applies=False`

This method currently aims to answer: "what does this field look like here?" It does not yet answer answer-dependent questions such as whether the field becomes required based on other submitted values.

Examples:

```python
resolved = spec.resolve_field(
    "description",
    module="tree-work-details",
)

resolved = spec.resolve_field(
    "no-bedrooms-unknown",
    component="bedroom-count",
)

resolved = spec.resolve_field(
    "related-application",
    module="proposal-details",
    selection=SelectionContext(application_type="full"),
)
```

### `Specification.resolve_container_items(module: str | None = None, component: str | None = None, selection: SelectionContext | None = None) -> tuple[ResolvedField | ResolvedComponentReference, ...]`

Return the ordered resolved items for a module or component.

Use this when you need the container as authored, rather than a direct lookup by field reference.

Current behaviour:

- requires exactly one of `module` or `component`
- preserves authored item order
- returns a mixed tuple of `ResolvedField` and `ResolvedComponentReference`
- applies the same `application-type` based `applies-if` handling used by `resolve_field(...)`
- keeps component-reference rows visible as first-class items rather than dropping them during resolution

Example:

```python
items = spec.resolve_container_items(
    module="tree-work-details",
    selection=SelectionContext(application_type="notice-trees-in-con-area"),
)

items = spec.resolve_container_items(
    component="bedroom-count",
)
```

## `ResolvedField`

Represents a field definition resolved in a usage context.

This is a contextual view. It combines the canonical field definition with the usage-level override and condition data for the selected module or component context.

Attributes:

- `ref`
- `name`
- `description`
- `datatype`
- `required`
- `notes`
- `component`
- `cardinality`
- `applies`
- `applies_if`
- `required_if`
- `base`: canonical field definition
- `usage`: slim public usage view containing override and condition data
- `container_ref`
- `container_kind`

## `ResolvedFieldUsage`

Represents the usage-specific part of a resolved field without repeating the canonical base definition.

Attributes:

- `overrides`
- `applies_if`
- `required_if`

## `ResolvedComponentReference`

Represents a container row that points to a nested component.

This is a contextual view of the referencing field usage plus the target component definition.

Attributes:

- `ref`
- `name`
- `description`
- `datatype`
- `required`
- `notes`
- `component_ref`
- `cardinality`
- `applies`
- `applies_if`
- `required_if`
- `base`: canonical field definition
- `usage`: slim public usage view containing override and condition data
- `component`: canonical component definition reached by this row
- `container_ref`
- `container_kind`

### `Specification` attributes

These are currently available on the loaded object:

- `source_path`: resolved resource root used for loading, either the installed bundle or an explicit local checkout
- `tables`: raw frontmatter tables
- `modules`: compiled module index
- `components`: compiled component index
- `applications`: compiled application index
- `fields`: compiled field index

These are available because they are useful during migration. They should be treated as provisional rather than polished public API.

## `SelectionContext`

Defines selection context for context-sensitive queries.

Fields:

- `specification_profile: str | None = None`
- `application_type: str | list[str] | tuple[str, ...] | set[str] | None = None`

Example:

```python
selection = SelectionContext(
    specification_profile="gla",
    application_type="full",
)
```

`application_type` may be:

- a single application type string such as `"hh"`
- a semicolon-delimited combined string such as `"hh;lbc"`
- a Python collection such as `["hh", "lbc"]`

For combined application selections, `application-type` checks use OR semantics. A row or field applies if it matches at least one of the selected application types.

Examples:

```python
selection = SelectionContext(application_type="hh;lbc")
selection = SelectionContext(application_type=["hh", "lbc"])
```

## `Codelist`

Represents the canonical codelist.

Attributes:

- `specification`: parent `Specification`
- `ref`: codelist reference
- `name`: human-readable name
- `description`: schema description text
- `source`: canonical source path or URL
- `usage`: optional usage table source path
- `items`: tuple of canonical `CodelistItem` objects

### `Codelist.applicable(selection: SelectionContext | None = None) -> ApplicableCodelist`

Return an applicable codelist view for a given selection context.

Use this when the canonical codelist exists globally but the allowed items vary by usage context.

Behaviour:

- if no usage rules are defined for the codelist, returns all canonical items
- if usage rules exist, filters items using the available selection context
- current filtering understands:
  - `specification-profile`
  - `application-types`

This is a selection-time filter over the canonical codelist. It does not change the underlying canonical definition.

Example:

```python
gla_full_tenure_type = spec.codelist("tenure-type").applicable(
    selection=SelectionContext(
        specification_profile="gla",
        application_type="full",
    )
)
```

## `ApplicableCodelist`

Represents a codelist view after applying usage rules.

Attributes:

- `canonical`: the canonical `Codelist`
- `items`: tuple of applicable `CodelistItem` objects
- `selection`: the `SelectionContext` used
- `usage_rules_applied`: `True` if a `usage` source or matching `*-usage` data schema exists, otherwise `False`

## `CodelistItem`

Represents one row from a codelist CSV.

Attributes:

- `reference`
- `name`
- `description`
- `notes`
- `parent`
- `row`: original CSV row as a dict

## Loading internals

The main loading support currently lives in:

- [loader.py](/Users/colm/code/mhclg/digital-land/planning-application-data-specification/planning_application_specification/loader.py)
- [models.py](/Users/colm/code/mhclg/digital-land/planning-application-data-specification/planning_application_specification/models.py)

These modules are currently part of the implementation surface for migration work. They may be refined as the package grows.

## Planned next areas

Expected next additions include:

- clearer public distinction between canonical definitions, usages and resolved views

### Fixed values on module fields

Resolved fields and raw `FieldUsage` objects expose `has_fixed_value` and `fixed_value`. Check `has_fixed_value` rather than the truthiness of `fixed_value`: `False` is a valid fixed value. The constraint does not provide a default or change requiredness.

Answer-based `applies-if` rules, including `operator: empty`, remain available in the resolved rule metadata. The package does not evaluate submitted answers or enforce fixed values against a payload; consumers must do so. See [module attributes](../documentation/module.md) and [co-constraints](../documentation/co-constraints.md).

For `applies-if.any`, a field remains available if any application-type branch matches or an answer branch could match. Answer branches remain unresolved until a consumer evaluates the submitted payload.
