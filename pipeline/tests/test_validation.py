from openminds.base import IRI
import openminds.v4 as om


def test_invalid_type():
    # invalid: type
    mouse = om.controlled_terms.Species.mus_musculus
    dsv = om.core.DatasetVersion(accessibility=mouse)
    assert dsv.validate(ignore=["required"]) == {
        "type": ["accessibility: Expected ProductAccessibility, value contains Species"]
    }

    # valid
    dsv = om.core.DatasetVersion(study_targets=[mouse])
    assert dsv.validate(ignore=["required"]) == {}

    # invalid: doubly-nested list
    dsv = om.core.DatasetVersion(study_targets=[[mouse]])
    assert "value contains list" in dsv.validate(ignore=["required"])["type"][0]


def test_required():
    p = om.core.Person()
    assert p.validate() == {
        "required": [
            "given_name is required, but was not provided",
        ]
    }


def test_nested_failures_are_all_reported():
    # previously, the failures of each nested node replaced those of the previous one
    person = om.core.Person(
        given_name="Ada",
        affiliations=[
            om.core.Affiliation(member_of="Analytical Engines Ltd"),
            om.core.Affiliation(start_date="1843"),
        ],
    )
    assert sorted(person.validate()["type"]) == [
        "member_of: Expected Consortium, Organization, value contains str",
        "start_date: Expected date, value contains str",
    ]


def test_identical_nested_failures_are_reported_once():
    person = om.core.Person(
        given_name="Ada",
        affiliations=[
            om.core.Affiliation(member_of="Analytical Engines Ltd"),
            om.core.Affiliation(member_of="Difference Engines Ltd"),
        ],
    )
    assert person.validate()["type"] == ["member_of: Expected Consortium, Organization, value contains str"]


def test_iri_failures():
    file_ = om.core.File(iri=IRI("not an IRI"), name="data.nwb")
    assert file_.validate(ignore=["required"]) == {"value": ["Invalid IRI"]}
    # previously, "Invalid IRI" was reported even when "value" was ignored
    assert file_.validate(ignore=["required", "value"]) == {}
