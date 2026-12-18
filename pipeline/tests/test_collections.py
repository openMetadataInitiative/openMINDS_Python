"""
Tests of the Collection class.
"""

import os.path
import shutil
import json

from openminds.base import LinkedNodeEmbedding
from openminds.collection import Collection
import openminds.latest.controlled_terms
import openminds.latest.core as omcore
import openminds.latest.publications
import openminds.latest.computation
import openminds.latest.sands


from utils import build_fake_node


test_output_dir = "test_tmp"


def test_save_collection_single_file():
    shutil.rmtree(test_output_dir, ignore_errors=True)
    person = build_fake_node(omcore.Person)
    collection = Collection(person)
    test_file_path = os.path.join(test_output_dir, "test_collection.jsonld")
    collection.save(test_file_path, individual_files=False, include_empty_properties=False)


def test_round_trip_single_file():
    shutil.rmtree(test_output_dir, ignore_errors=True)
    person = build_fake_node(omcore.Person)
    collection = Collection(person)
    test_file_path = os.path.join(test_output_dir, "test_collection.jsonld")
    collection.save(test_file_path, individual_files=False, include_empty_properties=False)

    new_collection = Collection()
    new_collection.load(test_file_path)

    assert len(collection) == len(new_collection)

    for node in new_collection:
        if node.id == person.id:
            new_person = person
            break

    p = person.to_jsonld(include_empty_properties=False, embed_linked_nodes=LinkedNodeEmbedding.ALWAYS)
    np = new_person.to_jsonld(include_empty_properties=False, embed_linked_nodes=LinkedNodeEmbedding.ALWAYS)
    assert p == np


def test_save_collection_multi_file():
    shutil.rmtree(test_output_dir, ignore_errors=True)
    person = build_fake_node(omcore.Person)
    collection = Collection(person)
    collection.save(test_output_dir, individual_files=True, include_empty_properties=False)


def test_round_trip_multi_file():
    shutil.rmtree(test_output_dir, ignore_errors=True)
    person = build_fake_node(omcore.Person)
    collection = Collection(person)
    collection.save(test_output_dir, individual_files=True, include_empty_properties=False)
    new_collection = Collection()
    new_collection.load(test_output_dir)

    assert len(collection) == len(new_collection)

    for node in new_collection:
        if node.id == person.id:
            new_person = person
            break

    p = person.to_jsonld(include_empty_properties=False, embed_linked_nodes=LinkedNodeEmbedding.ALWAYS)
    np = new_person.to_jsonld(include_empty_properties=False, embed_linked_nodes=LinkedNodeEmbedding.ALWAYS)
    assert p == np


def test_round_trip_multi_file_group_by_schema():
    shutil.rmtree(test_output_dir, ignore_errors=True)
    person = build_fake_node(omcore.Person)
    collection = Collection(person)
    collection.save(test_output_dir, individual_files=True, include_empty_properties=False, group_by_schema=True)
    new_collection = Collection()
    new_collection.load(test_output_dir)

    assert len(collection) == len(new_collection)

    for node in new_collection:
        if node.id == person.id:
            new_person = person
            break

    p = person.to_jsonld(include_empty_properties=False, embed_linked_nodes=LinkedNodeEmbedding.ALWAYS)
    np = new_person.to_jsonld(include_empty_properties=False, embed_linked_nodes=LinkedNodeEmbedding.ALWAYS)
    assert p == np


def test_collection_sort_by_id():
    person = omcore.Person(preferred_name="A", family_name="Professor", id="_:004")
    uni1 = omcore.Organization(name="University of This Place", id="_:002")
    uni2 = omcore.Organization(name="University of That Place", id="_:001")
    uni1.memberships = [
        omcore.Membership(member=person),
    ]
    uni2.memberships = [
        omcore.Membership(member=person),
    ]

    c = Collection(person, uni1, uni2)
    output_paths = c.save("test_collection_sort_by_id.jsonld", individual_files=False, include_empty_properties=False)

    assert output_paths == ["test_collection_sort_by_id.jsonld"]

    with open(output_paths[0]) as fp:
        saved_data = json.load(fp)
    os.remove("test_collection_sort_by_id.jsonld")

    expected_saved_data = {
       "@context":{
          "@vocab":"https://openminds.om-i.org/props/"
       },
       "@graph":[
          {
             "@id":"_:001",
             "@type":"https://openminds.om-i.org/types/Organization",
             "membership":[
                {
                   "@type":"https://openminds.om-i.org/types/Membership",
                   "member":{
                      "@id":"_:004"
                   }
                }
             ],
             "name":"University of That Place"
          },
          {
             "@id":"_:002",
             "@type":"https://openminds.om-i.org/types/Organization",
             "membership":[
                {
                   "@type":"https://openminds.om-i.org/types/Membership",
                   "member":{
                      "@id":"_:004"
                   }
                }
             ],
             "name":"University of This Place"
          },
          {
             "@id":"_:004",
             "@type":"https://openminds.om-i.org/types/Person",
             "familyName":"Professor",
             "preferredName":"A"
          }
       ]
    }

    assert saved_data == expected_saved_data


class CountingCollection(Collection):
    def __init__(self):
        self.calls = 0
        super().__init__()

    def _add_node(self, node, seen):
        self.calls += 1
        super()._add_node(node, seen)


def build_chain(n):
    """Return n subject states, each one descended from the previous one."""
    states = [omcore.SubjectState(lookup_label="s0")]
    for i in range(1, n):
        states.append(omcore.SubjectState(lookup_label=f"s{i}", descended_from=states[-1]))
    return states


def test_add_visits_each_node_once():
    # adding a chain must not revisit nodes already reached through the recursion
    # (iterating over node.links instead of the direct links made 2**(n-1) calls here)
    states = build_chain(12)
    collection = CountingCollection()
    collection.add(states[-1])
    assert len(collection) == 12
    assert collection.calls == 12


def test_blank_node_ids_follow_depth_first_order():
    _, _, third = build_chain(3)
    other = omcore.SubjectState(lookup_label="other")
    subject = omcore.Subject(lookup_label="S", studied_states=[third, other])
    collection = Collection(subject)
    assert [(node_id, node.lookup_label) for node_id, node in collection.nodes.items()] == [
        ("_:000000", "S"),
        ("_:000001", "s2"),
        ("_:000002", "s1"),
        ("_:000003", "s0"),
        ("_:000004", "other"),
    ]


def build_subject_with_sessions(n_sessions):
    """
    Return a subject with one state per recording session,
    each state descended from the state of the previous session.
    """
    return omcore.Subject(lookup_label="sub-01", studied_states=build_chain(n_sessions))


def test_add_visits_shared_nodes_once():
    # each state is reachable both directly from the subject and through the
    # `descended_from` chain of every later state, but must be visited only once
    # (visiting it once per path made n_sessions * (n_sessions + 1) / 2 + 1 calls here)
    collection = CountingCollection()
    collection.add(build_subject_with_sessions(20))
    assert len(collection) == 21
    assert collection.calls == 21


def test_add_and_save_with_cycle(tmp_path):
    # a cycle is not valid metadata, but can arise from a data-entry mistake
    a = omcore.Organization(name="Organization A")
    b = omcore.Organization(name="Organization B", has_parents=[a])
    a.has_parents = [b]
    collection = CountingCollection()
    collection.add(a)
    assert [(node_id, node.name) for node_id, node in collection.nodes.items()] == [
        ("_:000000", "Organization A"),
        ("_:000001", "Organization B"),
    ]
    assert collection.calls == 2

    collection.save(str(tmp_path / "cycle.jsonld"))
    assert len(collection) == 2


def test_save_adds_shared_nodes_once(tmp_path):
    # save() picks up child nodes linked after the parent was added to the collection,
    # also visiting each of them only once
    subject = omcore.Subject(lookup_label="sub-01")
    collection = CountingCollection()
    collection.add(subject)
    subject.studied_states = build_subject_with_sessions(20).studied_states
    collection.calls = 0
    collection.save(str(tmp_path / "sessions.jsonld"))
    assert len(collection) == 21
    assert collection.calls == 20
