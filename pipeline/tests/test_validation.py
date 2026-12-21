from openminds.base import IRI, Link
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
        "affiliations.member_of: Expected Consortium, Organization, value contains str 'Analytical Engines Ltd'",
        "affiliations.start_date: Expected date, value contains str '1843'",
    ]


def test_identical_nested_failures_are_reported_once():
    person = om.core.Person(
        given_name="Ada",
        affiliations=[
            om.core.Affiliation(member_of="Analytical Engines Ltd"),
            om.core.Affiliation(member_of="Analytical Engines Ltd"),
        ],
    )
    assert person.validate()["type"] == [
        "affiliations.member_of: Expected Consortium, Organization, value contains str 'Analytical Engines Ltd'"
    ]


def test_iri_failures():
    file_ = om.core.File(iri=IRI("not an IRI"), name="data.nwb")
    assert file_.validate(ignore=["required"]) == {"value": ["iri: Invalid IRI"]}
    # previously, "Invalid IRI" was reported even when "value" was ignored
    assert file_.validate(ignore=["required", "value"]) == {}


def test_type_failure_messages():
    # the value is shown for simple values, such as an id given instead of a node
    person_uuid = "00000000-0000-4000-8000-000000000001"
    dataset = om.core.Dataset(authors=[person_uuid])
    assert dataset.validate(ignore=["required"])["type"] == [
        f"authors: Expected Consortium, Organization, Person, value contains str '{person_uuid}'"
    ]

    # long values are shortened
    dsv = om.core.DatasetVersion(accessibility="x" * 100)
    (message,) = dsv.validate(ignore=["required"])["type"]
    assert message.endswith("value contains str '" + "x" * 56 + "...")

    # links are described by the types they point to
    link = Link("https://example.org/people/ada", allowed_types=[om.core.Person])
    dsv = om.core.DatasetVersion(accessibility=link)
    assert dsv.validate(ignore=["required"])["type"] == [
        "accessibility: Expected ProductAccessibility, value contains a link to Person"
    ]


def test_failures_in_linked_nodes_give_the_path():
    dataset = om.core.Dataset(authors=[om.core.Person(family_name="Lovelace")])
    assert "authors.given_name is required, but was not provided" in dataset.validate()["required"]


def test_follow_links():
    # the person is linked, so is validated only with follow_links=True
    dataset = om.core.Dataset(authors=[om.core.Person(family_name="Lovelace")])
    message = "authors.given_name is required, but was not provided"
    assert message in dataset.validate()["required"]
    assert message not in dataset.validate(follow_links=False)["required"]


def test_follow_links_false_still_validates_embedded_nodes():
    # the affiliation is embedded, so is validated even with follow_links=False
    person = om.core.Person(given_name="Ada", affiliations=[om.core.Affiliation(member_of="Analytical Engines Ltd")])
    assert person.validate(follow_links=False) == {
        "type": [
            "affiliations.member_of: Expected Consortium, Organization, value contains str 'Analytical Engines Ltd'"
        ]
    }


def test_follow_links_false_still_checks_type_of_linked_nodes():
    # the type of a linked node is checked, just not its contents
    mouse = om.controlled_terms.Species.mus_musculus
    dsv = om.core.DatasetVersion(accessibility=mouse)
    assert dsv.validate(ignore=["required"], follow_links=False) == {
        "type": ["accessibility: Expected ProductAccessibility, value contains Species"]
    }
