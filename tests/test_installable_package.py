from planning_application_specification import Guidance, Specification
from planning_application_specification.application_types import (
    canonical_application_ref,
    normalise_application_types,
)
from planning_application_specification.applications import (
    get_active_combined_application_refs,
)
from planning_application_specification.models import ApplicationDef, ComponentUsage
from planning_application_specification.specification import (
    CodelistUsages,
    ComponentUsages,
    FieldUsages,
    ResolvedComponentReference,
    ResolvedField,
    SelectionContext,
)
from planning_application_specification.guidance import load_guidance


def test_application_type_normalisation_is_shared_and_stable():
    assert normalise_application_types(" lbc ; hh ; hh ") == ("hh", "lbc")
    assert normalise_application_types(["hh;lbc", "full"]) == ("full", "hh", "lbc")
    assert canonical_application_ref(["lbc", "hh"]) == "hh;lbc"


def test_specification_load_reads_local_checkout(project_root):
    spec = Specification.load(project_root)

    assert spec.source_path == project_root
    assert "description" in spec.fields
    assert "planning-application" in spec.datasets
    assert "tenure-type" in spec.tables["codelist"]


def test_specification_load_preserves_requirement_levels(tmp_path):
    field_path = tmp_path / "specification" / "field" / "name.md"
    dataset_path = tmp_path / "specification" / "dataset" / "site.schema.md"
    view_path = tmp_path / "specification" / "national-public-view.schema.md"

    field_path.parent.mkdir(parents=True)
    dataset_path.parent.mkdir(parents=True)
    field_path.write_text(
        "---\nfield: name\nname: Name\n---\n",
        encoding="utf-8",
    )
    dataset_path.write_text(
        "---\n"
        "dataset: site\n"
        "name: Site\n"
        "fields:\n"
        "  - field: name\n"
        "    requirement-level: SHOULD\n"
        "---\n",
        encoding="utf-8",
    )
    view_path.write_text(
        "---\n"
        "specification: national-public-view\n"
        "datasets:\n"
        "  - dataset: site\n"
        "    fields:\n"
        "      - field: name\n"
        "        requirement-level: MUST\n"
        "---\n",
        encoding="utf-8",
    )

    spec = Specification.load(tmp_path)

    dataset_usage = spec.datasets["site"].field_usages[0]
    view_usage = spec.tables["specification"]["national-public-view"]["datasets"][0][
        "fields"
    ][0]

    assert dataset_usage.requirement_level == "SHOULD"
    assert dataset_usage.overrides["requirement-level"] == "SHOULD"
    assert view_usage["requirement-level"] == "MUST"


def test_contextual_dataset_field_guidance(project_root):
    spec = Specification.load(project_root)

    guidance = spec.guidance(dataset="site", field="name")

    assert isinstance(guidance, Guidance)
    assert guidance.dataset == "site"
    assert guidance.field == "name"
    assert "Former Riverside Mill" in guidance.content
    assert spec.guidance(dataset="site", field="reference") is None


def test_guidance_supports_container_contexts_and_discovery(tmp_path):
    guidance_root = tmp_path / "specification" / "guidance"
    files = {
        guidance_root / "dataset" / "site" / "index.md": (
            "---\ndataset: site\n---\n\nDataset guidance"
        ),
        guidance_root / "module" / "proposal-details" / "field" / "description.md": (
            "---\nmodule: proposal-details\nfield: description\n---\n\nModule field guidance"
        ),
        guidance_root / "component" / "site-address" / "field" / "address-text.md": (
            "---\ncomponent: site-address\nfield: address-text\n---\n\nComponent field guidance"
        ),
    }
    for path, content in files.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    spec = Specification(
        source_path=tmp_path,
        tables={},
        modules={},
        components={},
        datasets={},
        applications={},
        fields={},
        guidance_index=load_guidance(tmp_path),
    )

    assert spec.guidance(dataset="site").content == "Dataset guidance"
    assert (
        spec.guidance(module="proposal-details", field="description").content
        == "Module field guidance"
    )
    assert (
        spec.guidance(component="site-address", field="address-text").content
        == "Component field guidance"
    )
    assert spec.guidance_entries(dataset="site") == (spec.guidance(dataset="site"),)


def test_canonical_codelist_lookup_returns_items(project_root):
    spec = Specification.load(project_root)

    codelist = spec.codelist("tenure-type")
    item_refs = [item.reference for item in codelist.items]

    assert codelist.ref == "tenure-type"
    assert "market-housing" in item_refs
    assert "london-affordable-rent" in item_refs
    assert codelist.usage == "data/usage/tenure-type-usage.csv"


def test_applicable_codelist_filters_by_profile_and_application_type(project_root):
    spec = Specification.load(project_root)

    applicable = spec.codelist("tenure-type").applicable(
        selection=SelectionContext(
            specification_profile="gla",
            application_type="full",
        )
    )
    item_refs = [item.reference for item in applicable.items]

    assert applicable.usage_rules_applied is True
    assert "market-for-sale" in item_refs
    assert "london-affordable-rent" in item_refs
    assert "market-housing" not in item_refs
    assert "social-rented" not in item_refs


def test_canonical_field_lookup_returns_field_definition(project_root):
    spec = Specification.load(project_root)

    field = spec.field("description")

    assert field.ref == "description"
    assert field.name == "Description"
    assert field.codelist is None


def test_canonical_field_lookup_exposes_codelist_when_defined(project_root):
    spec = Specification.load(project_root)

    field = spec.field("decision-maker")

    assert field.ref == "decision-maker"
    assert field.codelist == "decision-maker"


def test_canonical_component_lookup_returns_component_definition(project_root):
    spec = Specification.load(project_root)

    component = spec.component("bedroom-count")

    assert component.ref == "bedroom-count"
    assert component.name == "Bedroom count"
    assert len(component.field_usages) > 0


def test_canonical_component_lookup_exposes_rules_and_validation(project_root):
    spec = Specification.load(project_root)

    submission_details_component = spec.component("submission-details")
    owner_component = spec.component("owner")

    assert submission_details_component.rules[0]["rule"] == "submission-reference must identify the submitted payload"
    assert owner_component.rules[0]["rule"] == "person details must be complete for identification purposes"


def test_canonical_module_lookup_returns_module_definition(project_root):
    spec = Specification.load(project_root)

    module = spec.module("proposal-details")

    assert module.ref == "proposal-details"
    assert module.name == "Description of the proposal"
    assert len(module.field_usages) > 0


def test_canonical_module_lookup_exposes_rules(project_root):
    spec = Specification.load(project_root)

    module = spec.module("con-remove-vary")

    assert module.rules == [
        "Reason must explain why the applicant wishes condition(s) to be removed or changed",
        "Condition change should specify how the condition should vary if modification is sought",
    ]


def test_canonical_codelist_lookup_exposes_source_metadata(project_root):
    spec = Specification.load(project_root)

    codelist = spec.codelist("application-type")

    assert codelist.ref == "application-type"
    assert codelist.source == "data/planning-application-type.csv"


def test_application_returns_uniform_application_view_for_single_type(project_root):
    spec = Specification.load(project_root)

    application = spec.application("hh")

    assert isinstance(application, ApplicationDef)
    assert application.ref == "hh"
    assert application.application_types == ["hh"]
    assert application.is_combined is False
    assert application.allow_additional_properties is False
    assert len(application.items) == 2
    assert [usage.original.ref for usage in application.field_usages] == ["additional-data"]
    assert len(application.component_usages) == 1
    assert len(application.modules) > 0
    assert application.modules[0].ref


def test_application_returns_uniform_application_view_for_combined_type(project_root):
    spec = Specification.load(project_root)

    application = spec.application(["hh", "lbc"])

    assert isinstance(application, ApplicationDef)
    assert application.ref == "hh;lbc"
    assert application.application_types == ["hh", "lbc"]
    assert application.is_combined is True
    assert application.entry_date == "2026-04-14"
    assert application.start_date == "2026-04-14"
    assert application.end_date == ""
    assert "householder planning permission" in application.description
    assert application.allow_additional_properties is False
    assert len(application.items) == 2
    assert [usage.original.ref for usage in application.field_usages] == ["additional-data"]
    assert len(application.component_usages) == 1
    assert application.component_usages[0].component.ref == "submission-details"
    assert len(application.modules) > 0
    assert all(hasattr(module, "ref") for module in application.modules)


def test_applications_with_module_returns_canonical_applications_in_sorted_order(project_root):
    spec = Specification.load(project_root)

    applications = spec.applications_with_module("proposal-details")

    refs = [application.ref for application in applications]
    assert refs == sorted(refs)
    assert "hh" in refs
    assert "lbc" in refs
    assert "technical-details-consent" in refs
    assert "hh;lbc" in refs
    assert "outline" not in refs
    assert "outline-all" in refs
    assert "outline-some" in refs
    assert any(application.ref == "hh;lbc" and application.is_combined for application in applications)


def test_applications_with_module_rejects_unknown_module(project_root):
    spec = Specification.load(project_root)

    try:
        spec.applications_with_module("not-a-real-module")
    except KeyError as exc:
        assert "Unknown module" in str(exc)
    else:
        raise AssertionError("Expected KeyError for unknown module")


def test_field_usages_returns_grouped_def_and_usage_matches(project_root):
    spec = Specification.load(project_root)

    usages = spec.field_usages("description")

    assert isinstance(usages, FieldUsages)
    assert len(usages.modules) > 0
    assert all(match.container_type == "module" for match in usages.modules)
    assert all(match.container.ref for match in usages.modules)
    assert all(match.usage.original.ref == "description" for match in usages.modules)
    assert any(match.container.ref == "proposal-details" for match in usages.modules)
    assert all(match.container_type == "component" for match in usages.components)
    assert all(match.usage.original.ref == "description" for match in usages.components)
    assert all(match.container_type == "dataset" for match in usages.datasets)
    assert all(match.usage.original.ref == "description" for match in usages.datasets)
    assert any(
        match.container.ref == "planning-application" for match in usages.datasets
    )


def test_field_usages_returns_component_matches(project_root):
    spec = Specification.load(project_root)

    usages = spec.field_usages("reference")

    assert len(usages.components) > 0
    assert all(match.container_type == "component" for match in usages.components)
    assert all(match.usage.original.ref == "reference" for match in usages.components)


def test_field_usages_rejects_unknown_field(project_root):
    spec = Specification.load(project_root)

    try:
        spec.field_usages("not-a-real-field")
    except KeyError as exc:
        assert "Unknown field" in str(exc)
    else:
        raise AssertionError("Expected KeyError for unknown field")


def test_codelist_usages_returns_canonical_field_matches(project_root):
    spec = Specification.load(project_root)

    usages = spec.codelist_usages("decision-maker")

    assert isinstance(usages, CodelistUsages)
    assert [field.ref for field in usages.fields] == ["decision-maker"]


def test_codelist_usages_returns_module_usage_override_matches(project_root):
    spec = Specification.load(project_root)

    usages = spec.codelist_usages("applicant-interest-type")

    assert [field.ref for field in usages.fields] == ["applicant-interest-type"]

    module_matches = {
        match.container.ref: match for match in usages.modules
    }
    assert "interest-details" in module_matches
    assert "ldc-interest" in module_matches

    interest_details = module_matches["interest-details"]
    assert interest_details.container_type == "module"
    assert interest_details.usage.original.ref == "applicant-interest-type"
    assert interest_details.usage.original.codelist == "applicant-interest-type"


def test_codelist_usages_returns_throughput_component_matches(project_root):
    spec = Specification.load(project_root)

    usages = spec.codelist_usages("waste-throughput-unit")

    component_matches = {
        match.container.ref: match for match in usages.components
    }
    assert "waste-management" in component_matches

    waste_management = component_matches["waste-management"]
    assert waste_management.container_type == "component"
    assert waste_management.usage.original.ref == "throughput-unit"
    assert waste_management.usage.original.codelist == "waste-throughput-unit"
    assert "codelist" not in waste_management.usage.overrides


def test_codelist_usages_supports_external_source_codelists(project_root):
    spec = Specification.load(project_root)

    usages = spec.codelist_usages("listed-building-grade")

    assert isinstance(usages, CodelistUsages)


def test_codelist_usages_rejects_unknown_codelist(project_root):
    spec = Specification.load(project_root)

    try:
        spec.codelist_usages("not-a-real-codelist")
    except KeyError as exc:
        assert "Unknown codelist" in str(exc)
    else:
        raise AssertionError("Expected KeyError for unknown codelist")


def test_component_usages_returns_fields_and_modules(project_root):
    spec = Specification.load(project_root)

    usages = spec.component_usages("applicant")

    assert isinstance(usages, ComponentUsages)
    assert [field.ref for field in usages.fields] == ["applicants"]

    module_matches = {match.container.ref: match for match in usages.modules}
    assert "applicant-details" in module_matches

    applicant_details = module_matches["applicant-details"]
    assert applicant_details.container_type == "module"
    assert applicant_details.usage.original.ref == "applicants"
    assert applicant_details.usage.original.component == "applicant"


def test_component_usages_rejects_unknown_component(project_root):
    spec = Specification.load(project_root)

    try:
        spec.component_usages("not-a-real-component")
    except KeyError as exc:
        assert "Unknown component" in str(exc)
    else:
        raise AssertionError("Expected KeyError for unknown component")


def test_application_rejects_unknown_combined_type(project_root):
    spec = Specification.load(project_root)

    try:
        spec.application(["hh", "full"])
    except KeyError as exc:
        assert "Unknown combined application type" in str(exc)
    else:
        raise AssertionError("Expected KeyError for unknown combined application type")


def test_application_rejects_inactive_combined_type(project_root):
    spec = Specification.load(project_root)

    try:
        spec.application(["full", "haz-substance-consent"])
    except ValueError as exc:
        assert "recognised but not yet active" in str(exc)
    else:
        raise AssertionError("Expected ValueError for inactive combined application type")


def test_package_exposes_active_combined_application_refs(project_root):
    spec = Specification.load(project_root)

    refs = get_active_combined_application_refs(spec.tables)

    assert "hh;lbc" in refs
    assert "full;lbc" in refs
    assert "full;haz-substance-consent" not in refs


def test_combined_application_uses_false_allow_additional_properties_if_either_member_is_false(
    project_root,
):
    spec = Specification.load(project_root)

    original_value = spec.applications["lbc"].allow_additional_properties
    spec.applications["lbc"].allow_additional_properties = False
    try:
        application = spec.application(["hh", "lbc"])
    finally:
        spec.applications["lbc"].allow_additional_properties = original_value

    assert application.allow_additional_properties is False


def test_combined_application_dedupes_application_level_items(project_root):
    spec = Specification.load(project_root)

    application = spec.application(["hh", "lbc"])

    item_keys = []
    for item in application.items:
        if hasattr(item, "original"):
            item_keys.append(("field", item.original.ref))
        else:
            item_keys.append(
                (
                    "component",
                    item.component.ref,
                    item.referenced_by_field.original.ref,
                )
            )

    assert item_keys == [
        ("component", "submission-details", "submission-details"),
        ("field", "additional-data"),
    ]


def test_resolve_field_returns_module_level_override(project_root):
    spec = Specification.load(project_root)

    resolved = spec.resolve_field("description", module="tree-work-details")

    assert isinstance(resolved, ResolvedField)
    assert resolved.ref == "description"
    assert (
        resolved.description
        == "Description of work applicant wishes to carry out, including identifying the trees, species and setting out the work"
    )
    assert resolved.required is True
    assert resolved.container_kind == "module"
    assert resolved.container_ref == "tree-work-details"


def test_resolve_field_returns_component_level_override(project_root):
    spec = Specification.load(project_root)

    resolved = spec.resolve_field("no-bedrooms-unknown", component="bedroom-count")

    assert resolved.ref == "no-bedrooms-unknown"
    assert resolved.required is True
    assert resolved.container_kind == "component"
    assert resolved.container_ref == "bedroom-count"


def test_bng_scope_filters_application_types_and_preserves_answer_condition(project_root):
    spec = Specification.load(project_root)
    expected_condition = {
        "all": [
            {"application-type": {"in": ["full", "technical-details-consent", "outline", "demolition-con-area"]}},
            {"field": "bng-condition-applies", "value": True},
        ]
    }
    for application_type, expected in [("hh", False), ("full", True), ("outline-some", True), (["hh", "full"], True)]:
        items = spec.resolve_container_items(
            module="bng", selection=SelectionContext(application_type=application_type)
        )
        details = next(item for item in items if item.ref == "bng-details")
        assert details.applies is expected
        assert details.applies_if == expected_condition
        assert details.required is True


def test_resolve_field_evaluates_all_but_defers_answer_conditions(project_root):
    spec = Specification.load(project_root)
    usage = next(item for item in spec.module("proposal-details").items if getattr(getattr(item, "original", None), "ref", None) == "is-psi")
    answer = {"field": "description", "value": "example"}
    conditions = [
        (answer, True),
        ({"any": [{"application-type": {"in": ["hh"]}}, answer]}, True),
        ({"any": [{"application-type": {"in": ["hh"]}}, {"application-type": {"in": ["lbc"]}}]}, False),
        ({"all": [{"application-type": {"in": ["full"]}}, answer]}, True),
        ({"all": [{"application-type": {"in": ["full"]}}, {"all": [{"application-type": {"in": ["hh"]}}, answer]}]}, False),
    ]
    for condition, expected in conditions:
        usage.overrides["applies-if"] = condition
        resolved = spec.resolve_field("is-psi", module="proposal-details", selection=SelectionContext(application_type="full"))
        assert resolved.applies is expected
        assert resolved.applies_if == condition
        assert spec.resolve_field("is-psi", module="proposal-details").applies is True


def test_resolve_field_respects_applies_if_selection(project_root):
    spec = Specification.load(project_root)

    applicable = spec.resolve_field(
        "is-psi",
        module="proposal-details",
        selection=SelectionContext(application_type="full"),
    )
    not_applicable = spec.resolve_field(
        "is-psi",
        module="proposal-details",
        selection=SelectionContext(application_type="outline"),
    )

    assert applicable.applies is True
    assert not_applicable.applies is False
    assert applicable.required is True
    assert isinstance(applicable.required_if, type(None))


def test_resolve_field_supports_combined_application_selection_with_or_semantics(
    project_root,
):
    spec = Specification.load(project_root)

    applicable = spec.resolve_field(
        "has-falling-trees-risk",
        module="trees-hedges",
        selection=SelectionContext(application_type=["hh", "lbc"]),
    )
    not_applicable = spec.resolve_field(
        "has-falling-trees-risk",
        module="trees-hedges",
        selection=SelectionContext(application_type="lbc"),
    )

    assert applicable.applies is True
    assert not_applicable.applies is False


def test_resolve_field_supports_semicolon_delimited_combined_application_selection(
    project_root,
):
    spec = Specification.load(project_root)

    applicable = spec.resolve_field(
        "has-falling-trees-risk",
        module="trees-hedges",
        selection=SelectionContext(application_type="hh;lbc"),
    )

    assert applicable.applies is True


def test_resolve_field_applies_if_matches_parent_application_type(project_root):
    spec = Specification.load(project_root)

    inherited_from_outline = spec.resolve_field(
        "description",
        module="proposal-details",
        selection=SelectionContext(application_type="outline-some"),
    )
    full_only = spec.resolve_field(
        "is-psi",
        module="proposal-details",
        selection=SelectionContext(application_type="outline-some"),
    )

    assert inherited_from_outline.applies is True
    assert full_only.applies is False


def test_resolve_field_applies_if_matches_grandparent_in_combined_selection(project_root):
    from copy import deepcopy

    spec = Specification.load(project_root)
    grandchild = deepcopy(spec.application("outline-some"))
    grandchild.ref = "outline-grandchild"
    grandchild.extends = "outline-some"
    spec.applications[grandchild.ref] = grandchild

    single = spec.resolve_field(
        "description", module="proposal-details",
        selection=SelectionContext(application_type=grandchild.ref),
    )
    combined = spec.resolve_field(
        "description", module="proposal-details",
        selection=SelectionContext(application_type=[grandchild.ref, "lbc"]),
    )
    assert single.applies is True
    assert combined.applies is True
    unrelated = spec.resolve_field(
        "is-psi", module="proposal-details",
        selection=SelectionContext(application_type=grandchild.ref),
    )
    assert unrelated.applies is False


def test_application_module_metadata_handles_inheritance_and_combination(project_root, tmp_path):
    from planning_application_specification.applications import resolve_application_modules

    spec = Specification.load(project_root)
    modules = {ref: spec.modules[ref] for ref in ("proposal-details", "applicant-details", "site-details")}
    records = {
        "base": {"modules": [{"module": "proposal-details"}, {"module": "site-details"}]},
        "middle": {"extends": "base", "modules": [{"module": "proposal-details"}]},
        "other": {"modules": [{"module": "site-details"}]},
        "child": {"extends": ["middle", "other"], "modules": [{"module": "applicant-details"}, {"module": "site-details"}]},
    }
    resolved = resolve_application_modules(
        "child", records, modules,
        ["applicant-details", "proposal-details", "site-details"],
    )
    assert [(usage.module.ref, usage.included_by, usage.is_inherited) for usage in resolved] == [
        ("applicant-details", ("child",), False),
        ("proposal-details", ("middle", "base"), True),
        ("site-details", ("child", "base", "other"), False),
    ]

    source = tmp_path / "specification"
    source.mkdir()
    (source / "combined-application-types.csv").write_text(
        "application-types,start-date,end-date\noutline-some;lbc,2026-01-01,\n"
    )
    spec.tables["__root_path__"] = tmp_path
    outline = spec.application("outline-some")
    assert outline.is_base_type is False
    assert spec.application("outline").is_base_type is True
    assert [usage.module for usage in outline.resolved_modules] == outline.modules
    assert outline.resolved_modules[0].module.ref == "access-rights-of-way"
    assert outline.resolved_modules[0].included_by == ("outline-some",)
    assert outline.resolved_modules[0].is_inherited is False
    inherited = next(usage for usage in outline.resolved_modules if usage.module.ref == "agent-details")
    assert inherited.included_by == ("outline",)
    assert inherited.is_inherited is True
    full = spec.application("full")
    assert [usage.module for usage in full.resolved_modules] == full.modules
    assert full.resolved_modules[0].included_by == ("full",)
    shared_ref = next(module.ref for module in outline.modules if module.ref in {module.ref for module in spec.application("lbc").modules})
    combined = spec.application("outline-some;lbc")
    shared = next(usage for usage in combined.resolved_modules if usage.module.ref == shared_ref)
    assert shared.contributing_members == ("lbc", "outline-some")
    assert shared.is_inherited is False
    assert shared.included_by == ("lbc", "outline")


def test_resolve_container_items_returns_mixed_module_items_in_order(project_root):
    spec = Specification.load(project_root)

    items = spec.resolve_container_items(module="tree-work-details")

    assert len(items) == 2
    assert isinstance(items[0], ResolvedField)
    assert isinstance(items[1], ResolvedComponentReference)
    assert items[0].ref == "description"
    assert items[1].ref == "tree-details"
    assert items[1].component_ref == "tree-details"
    assert items[1].container_kind == "module"
    assert items[1].container_ref == "tree-work-details"


def test_resolve_container_items_returns_component_items(project_root):
    spec = Specification.load(project_root)

    items = spec.resolve_container_items(component="bedroom-count")

    assert len(items) > 0
    assert all(isinstance(item, ResolvedField) for item in items)
    assert any(item.ref == "no-bedrooms-unknown" for item in items)
    assert all(item.container_kind == "component" for item in items)
    assert all(item.container_ref == "bedroom-count" for item in items)


def test_resolve_container_items_applies_selection_to_component_reference_rows(project_root):
    spec = Specification.load(project_root)

    applicable_items = spec.resolve_container_items(
        module="proposal-details",
        selection=SelectionContext(application_type="reserved-matters"),
    )
    not_applicable_items = spec.resolve_container_items(
        module="proposal-details",
        selection=SelectionContext(application_type="full"),
    )

    applicable = next(item for item in applicable_items if item.ref == "related-application")
    not_applicable = next(
        item for item in not_applicable_items if item.ref == "related-application"
    )

    assert isinstance(applicable, ResolvedComponentReference)
    assert applicable.applies is True
    assert not_applicable.applies is False


def test_resolve_container_items_requires_exactly_one_container(project_root):
    spec = Specification.load(project_root)

    try:
        spec.resolve_container_items()
    except ValueError:
        pass
    else:
        raise AssertionError("Expected ValueError when no container is provided")

    try:
        spec.resolve_container_items(module="proposal-details", component="bedroom-count")
    except ValueError:
        pass
    else:
        raise AssertionError("Expected ValueError when both containers are provided")


def test_combination_status_order_and_cli_agree(project_root, tmp_path, monkeypatch):
    import pytest
    from click.testing import CliRunner
    import spec as cli_module

    specification = Specification.load(project_root)
    source = tmp_path / "specification"
    source.mkdir()
    (source / "combined-application-types.csv").write_text(
        "application-types,name,description,entry-date,start-date,end-date\n"
        "lbc;hh,First combination,First description,2026-01-01,2099-01-01,\n"
        "full;lbc,Ended combination,,2026-01-01,2026-01-01,2099-12-31\n"
        "hh;full,Unstarted combination,,2026-01-01,,\n"
        "advertising;full,Second combination,,2026-01-01,2026-01-01,\n"
    )
    specification.tables["__root_path__"] = tmp_path
    combinations = specification.combined_applications()
    assert [item.ref for item in combinations] == ["hh;lbc", "advertising;full"]
    assert combinations[0].name == "First combination"
    assert combinations[0].description == "First description"
    assert combinations[0].entry_date == "2026-01-01"
    assert combinations[0].start_date == "2099-01-01"
    assert combinations[0].modules
    assert specification.application("lbc;hh").ref == "hh;lbc"
    assert get_active_combined_application_refs(specification.tables) == {"hh;lbc", "advertising;full"}
    module_ref = combinations[0].modules[0].ref
    matches = specification.applications_with_module(module_ref)
    assert "hh;lbc" in {item.ref for item in matches}
    assert "full;lbc" not in {item.ref for item in matches}

    monkeypatch.setattr(cli_module, "_load_specification", lambda: specification)
    monkeypatch.setattr(cli_module, "load_content", lambda: specification.tables)
    runner = CliRunner()
    for command in (["inspect"], ["inspect", "uses"]):
        result = runner.invoke(cli_module.cli, [*command, "application", "lbc;hh"])
        assert result.exit_code == 0, result.output
        for ref, message in (("lbc;full", "ended"), ("full;hh", "not yet active")):
            with pytest.raises(ValueError, match=message):
                specification.application(ref)
            result = runner.invoke(cli_module.cli, [*command, "application", ref])
            assert result.exit_code != 0
            assert isinstance(result.exception, ValueError)
            assert message in str(result.exception)
        with pytest.raises(KeyError, match="Unknown combined"):
            specification.application("hh;advertising")


def test_application_field_inheritance_preserves_entries_order_and_origins():
    from planning_application_specification.applications import resolve_application_fields

    applications = {
        "base": {"fields": [{"field": "a", "required": True}, {"field": "b", "required": True}]},
        "middle": {"extends": "base", "fields": [{"field": "a", "required": False}]},
        "child": {"extends": "middle", "fields": [{"field": "b"}, {"field": "c"}]},
        "other": {"extends": "base", "fields": [{"field": "d"}]},
        "diamond": {"extends": ["middle", "other"]},
        "cycle-a": {"extends": "cycle-b", "fields": [{"field": "a"}]},
        "cycle-b": {"extends": "cycle-a", "fields": [{"field": "b"}]},
    }
    fields = resolve_application_fields("child", applications)
    assert [(item.definition["field"], item.inherited_from) for item in fields] == [("a", "middle"), ("b", None), ("c", None)]
    assert fields[0].definition["required"] is False
    assert "required" not in fields[1].definition
    assert applications["base"]["fields"][0]["required"] is True
    diamond = resolve_application_fields("diamond", applications)
    assert [(item.definition["field"], item.inherited_from) for item in diamond] == [("a", "middle"), ("b", "base"), ("d", "other")]
    assert [item.definition["field"] for item in resolve_application_fields("cycle-a", applications)] == ["b", "a"]


def test_loaded_application_and_combination_include_inherited_fields(project_root, tmp_path):
    specification = Specification.load(project_root)
    application = specification.application("outline-some")
    assert [(item.definition, item.inherited_from) for item in application.resolved_fields] == [
        ({"field": "submission-details", "required": True}, "outline"),
        ({"field": "additional-data"}, "outline"),
    ]
    assert "fields" not in specification.tables["application"]["outline-some"]
    def refs(application):
        return [item.referenced_by_field.original.ref if isinstance(item, ComponentUsage) else item.original.ref for item in application.items]
    assert "submission-details" in refs(application)
    assert "additional-data" in refs(application)
    source = tmp_path / "specification"
    source.mkdir()
    (source / "combined-application-types.csv").write_text("application-types,start-date,end-date\noutline-some;lbc,2026-01-01,\n")
    specification.tables["__root_path__"] = tmp_path
    assert refs(specification.application("outline-some;lbc")).count("submission-details") == 1
    assert refs(specification.application("outline-some;lbc")).count("additional-data") == 1


def test_dataset_resolution_uses_existing_field_resolver(project_root):
    import pytest
    spec = Specification.load(project_root)
    field = spec.resolve_field("officer-name", dataset="planning-application")
    assert field.name == "Case officer"
    assert field.base is spec.field("officer-name")
    assert field.datatype == field.base.datatype
    assert field.container_kind == "dataset"
    assert field.container_ref == "planning-application"
    items = spec.resolve_container_items(dataset="planning-application")
    assert [item.ref for item in items] == [entry["field"] for entry in spec.tables["dataset"]["planning-application"]["fields"]]
    assert next(item for item in items if item.ref == "officer-name") == field
    assert spec.resolve_field("description", dataset="planning-application").usage.overrides["requirement-level"] == "MUST"
    for resolve in (lambda **kw: spec.resolve_field("description", **kw), spec.resolve_container_items):
        with pytest.raises(KeyError, match="Unknown dataset"):
            resolve(dataset="missing")
        with pytest.raises(ValueError):
            resolve(dataset="planning-application", module="proposal-details")
        with pytest.raises(ValueError):
            resolve(dataset="planning-application", component="address")
    with pytest.raises(KeyError, match="not found in dataset"):
        spec.resolve_field("not-a-field", dataset="planning-application")


def test_dataset_resolution_preserves_components_and_conditions(project_root):
    from planning_application_specification.models import DatasetDef
    spec = Specification.load(project_root)
    condition = {"application-type": {"in": ["full"]}}
    dataset = DatasetDef.from_spec(
        {"dataset": "example", "fields": [
            {"field": "description", "required": False, "cardinality": "0:1", "applies-if": condition},
            {"field": "submission-details", "required": True},
        ]}, spec.fields, spec.components,
    )
    spec.datasets["example"] = dataset
    items = spec.resolve_container_items(dataset="example", selection=SelectionContext(application_type="hh"))
    assert [item.ref for item in items] == ["description", "submission-details"]
    assert items[0].required is False
    assert items[0].cardinality == "0:1"
    assert items[0].applies is False
    assert items[0].applies_if == condition
    assert isinstance(items[1], ResolvedComponentReference)
    assert items[1].container_kind == "dataset"
    field = spec.resolve_field("submission-details", dataset="example")
    assert field.required is True
    assert field.component == items[1].component_ref
    assert spec.resolve_field("description", dataset="example", selection=SelectionContext(application_type="full")).applies is True


def test_resolved_codelist_property(project_root):
    from dataclasses import replace
    spec = Specification.load(project_root)
    field = spec.resolve_field('capacity-unit', component='waste-management')
    assert field.codelist == 'waste-capacity-unit'
    for override, expected in [('waste-throughput-unit', 'waste-throughput-unit'), ('', 'waste-capacity-unit'), (None, 'waste-capacity-unit')]:
        usage = replace(field.usage, overrides={'codelist': override})
        assert replace(field, usage=usage).codelist == expected
    assert spec.resolve_field('description', dataset='planning-application').codelist is None
    component = next(item for item in spec.resolve_container_items(module='applicant-details') if isinstance(item, ResolvedComponentReference))
    assert replace(component, usage=replace(component.usage, overrides={'codelist': 'example'})).codelist == 'example'
    view_field = spec.view('national-public').resolve_field('description', dataset='planning-application')
    dataset_field = replace(view_field.dataset_field, usage=replace(view_field.dataset_field.usage, overrides={'codelist': 'dataset-options'}))
    assert replace(view_field, dataset_field=dataset_field).codelist == 'dataset-options'


def test_grade_known_conditions_survive_resolution(project_root):
    spec = Specification.load(project_root)
    known = spec.resolve_field("listed-building-grade-known", module="lb-grade")
    grade = spec.resolve_field("listed-building-grade", module="lb-grade")
    assert known.datatype == "boolean"
    assert known.required
    assert not known.has_fixed_value
    assert not grade.has_fixed_value
    assert grade.codelist == "listed-building-grade"
    assert grade.required
    assert grade.applies_if == {"field": "listed-building-grade-known", "value": True}
    assert known.applies and grade.applies  # No submitted answers are evaluated.


def test_fixed_false_is_not_absence(project_root):
    from dataclasses import replace
    from planning_application_specification.models import FieldUsage
    spec = Specification.load(project_root)
    field = spec.resolve_field("listed-building-grade-known", module="lb-grade")
    for overrides, present, value in [({}, False, None), ({"fixed-value": False}, True, False)]:
        resolved = replace(field, usage=replace(field.usage, overrides=overrides))
        raw = FieldUsage(original=field.base, overrides=overrides)
        for item in (resolved, raw):
            assert item.has_fixed_value is present
            assert item.fixed_value is value


def test_child_applications_inherit_submission_fields_once(project_root):
    specification = Specification.load(project_root)
    children = {
        ref: definition
        for ref, definition in specification.tables["application"].items()
        if definition.get("extends")
    }
    assert children
    for ref, definition in children.items():
        application = specification.application(ref)
        fields = application.resolved_fields
        references = [item.definition["field"] for item in fields]
        assert len(references) == len(set(references)), ref
        for field_ref in ("submission-details", "additional-data"):
            assert references.count(field_ref) == 1, ref
            usage = next(item for item in fields if item.definition["field"] == field_ref)
            assert usage.inherited_from == definition["extends"], ref
            assert not any(item["field"] == field_ref for item in definition.get("fields", [])), ref
        submission = next(item for item in fields if item.definition["field"] == "submission-details")
        additional = next(item for item in fields if item.definition["field"] == "additional-data")
        assert submission.definition["required"] is True, ref
        assert not additional.definition.get("required", False), ref
