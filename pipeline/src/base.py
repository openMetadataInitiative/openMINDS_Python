"""
This module contains base classes that define interfaces
and contain code common to sub-classes, to avoid code duplication.

# Copyright (c) 2025 openMetadataInitiative
"""

from __future__ import annotations

from datetime import date, datetime
from collections import defaultdict
from enum import Enum
import json
from typing import Union
import unicodedata

import rfc3987

from .registry import Registry


class LinkedNodeEmbedding(Enum):
    ALWAYS = "always"
    NEVER = "never"
    IF_NECESSARY = "if necessary"


def value_to_jsonld(value, include_empty_properties=True, embed_linked_nodes=LinkedNodeEmbedding.ALWAYS):
    if isinstance(value, LinkedMetadata):
        if embed_linked_nodes in (LinkedNodeEmbedding.ALWAYS, True):
            item = value.to_jsonld(
                with_context=False,
                include_empty_properties=include_empty_properties,
                embed_linked_nodes=embed_linked_nodes,
            )
        elif value.id is None:
            if embed_linked_nodes == LinkedNodeEmbedding.IF_NECESSARY:
                item = value.to_jsonld(
                    with_context=False,
                    include_empty_properties=include_empty_properties,
                    embed_linked_nodes=embed_linked_nodes,
                )
            else:
                assert embed_linked_nodes in (LinkedNodeEmbedding.NEVER, False)
                raise ValueError("Exporting as a stand-alone JSON-LD document requires @id to be defined.")
        else:
            item = {"@id": value.id}
    elif isinstance(value, EmbeddedMetadata):
        item = value.to_jsonld(
            with_context=False,
            include_empty_properties=include_empty_properties,
            embed_linked_nodes=embed_linked_nodes,
        )
    elif hasattr(value, "to_jsonld"):  # e.g. IRI
        item = value.to_jsonld()
    elif isinstance(value, (date, datetime)):
        item = value.isoformat()
    else:
        item = value
    return item


class Node(metaclass=Registry):
    """
    Base class for a metadata node
    """

    @property
    def uuid(self):
        if self.id is not None:
            return self.id.split("/")[-1]
        else:
            return None

    def has_property(self, name):
        for property in self.properties:
            if property.name == name:
                return True
        return False

    def to_jsonld(
            self,
            include_empty_properties=True,
            embed_linked_nodes=LinkedNodeEmbedding.ALWAYS,
            with_context=True
    ):
        """
        Return a represention of this metadata node as a dictionary that can be directly serialized to JSON-LD.
        """

        data = {"@type": self.type_}
        if with_context:
            if self.type_.startswith("https://openminds.ebrains.eu/"):
                data["@context"] = {"@vocab": "https://openminds.ebrains.eu/vocab/"}
            else:
                data["@context"] = {"@vocab": "https://openminds.om-i.org/props/"}
        if hasattr(self, "id") and self.id:
            data["@id"] = self.id
        for property in self.__class__.properties:
            value = getattr(self, property.name)
            if (value is not None) or include_empty_properties:
                if property.multiple:
                    if value is None:
                        data[property.path] = value
                    else:
                        if not isinstance(value, (tuple, list)):
                            value = [value]
                        data[property.path] = [
                            value_to_jsonld(
                                item,
                                include_empty_properties=include_empty_properties,
                                embed_linked_nodes=embed_linked_nodes,
                            )
                            for item in value
                        ]
                elif isinstance(value, (tuple, list)):
                    # if property.multiple is False, then this means the node does not validate,
                    # but we should try to serialize it anyway
                    data[property.path] = [
                        value_to_jsonld(
                            item,
                            include_empty_properties=include_empty_properties,
                            embed_linked_nodes=embed_linked_nodes,
                        )
                        for item in value
                    ]
                else:
                    data[property.path] = value_to_jsonld(
                        value,
                        include_empty_properties=include_empty_properties,
                        embed_linked_nodes=embed_linked_nodes,
                    )
        return {key: data[key] for key in sorted(data)}

    @classmethod
    def from_jsonld(cls, data, ignore_unexpected_keys=False):
        """
        Create a Python object representing a metadata node from a JSON-LD-compatible dictionary.

        By default, a NameError will be raised if the data contain keys that are not
        recognised by this metadata node.
        If `ignore_unexpected_keys` is set to True, no error is raised.
        """
        data_copy = data.copy()
        context = data_copy.pop("@context", None)
        type_ = data_copy.pop("@type")
        if isinstance(type_, list) and len(type_) == 1:
            type_ = type_[0]
        if type_ and type_ != cls.type_:
            raise TypeError(f"Mismatched types. Data has '{type_}' but trying to create '{cls.type_}'")
        deserialized_data = {}
        if issubclass(cls, LinkedMetadata):
            deserialized_data["id"] = data_copy.pop("@id", None)
        for property in cls.properties:
            found = False
            if property.path in data_copy:
                value = data_copy.pop(property.path)
                found = True
            else:
                # todo: implement or import a function that does a full JSON-LD expansion
                #       not just this special case
                expanded_path  = f"{cls.context['@vocab']}{property.path}"
                if expanded_path in data_copy:
                    value = data_copy.pop(expanded_path)
                    found = True
            if found:
                if value:
                    deserialized_data[property.name] = property.deserialize(value)
                else:
                    deserialized_data[property.name] = value
        if len(data_copy) > 0 and not ignore_unexpected_keys:
            raise NameError(f"Unexpected arguments for {cls}: {tuple(data_copy.keys())}")
        return cls(**deserialized_data)

    def validate(self, ignore=None, follow_links=True):
        """
        Check whether all constraints are satisfied.

        Arguments:
            ignore: an optional list of check types that should be ignored
                    ("required", "type", "multiplicity", "value")
            follow_links: whether to also validate the nodes this node links to,
                    and the nodes they link to, and so on (default True).
                    Embedded nodes are always validated.

        Returns a dict containing information about any validation failures.
        """
        return dict(self._validate(ignore=ignore, follow_links=follow_links))

    def _validate(self, ignore=None, seen=None, follow_links=True):
        # this is implemented as an internal method so that the
        # "seen" set, needed to avoid possible infinite recursion,
        # can be hidden from the public interface.
        if seen is None:
            seen = set()
        failures = defaultdict(list)
        for property in self.properties:
            value = getattr(self, property.name, None)
            if (id(self), property.name) not in seen:
                seen.add((id(self), property.name))
                for key, values in property.validate(
                    value, ignore=ignore, seen=seen, follow_links=follow_links
                ).items():
                    failures[key] += values
        return failures

    @property
    def is_valid(self):
        failures = self.validate()
        return len(failures) == 0

    @property
    def _direct_links(self):
        """
        Return the linked nodes directly referenced by this node's attributes.

        Embedded nodes are not listed, but the linked nodes inside them are.
        """
        _links = []
        for property in self.__class__.properties:
            value = getattr(self, property.name)
            if not property.multiple or not isinstance(value, (tuple, list)):
                value = [value]
            for item in value:
                if isinstance(item, LinkedMetadata):
                    _links.append(item)
                elif isinstance(item, EmbeddedMetadata):
                    _links.extend(item._direct_links)
        return _links

    @property
    def links(self):
        """
        Return all linked nodes reachable from this node, at any depth.

        Nodes are listed depth-first: each directly linked node is followed by
        its own links. Embedded nodes are not listed, but the linked nodes inside
        them are. Duplicates are kept: a node reachable through several paths
        appears once per path.
        """
        return [node for child in self._direct_links for node in (child, *child.links)]

    def _resolve_links(self, node_lookup):
        """Replace `Link` attributes with typed Nodes where possible"""
        for property in self.__class__.properties:
            value = getattr(self, property.name)
            if isinstance(value, Link):
                resolved_value = node_lookup.get(value.identifier, value)
                setattr(self, property.name, resolved_value)
            elif hasattr(value, "_resolve_links"):
                value._resolve_links(node_lookup)
            elif isinstance(value, (tuple, list)):
                resolved_values = []
                for item in value:
                    if isinstance(item, Link):
                        resolved_values.append(node_lookup.get(item.identifier, item))
                    else:
                        resolved_values.append(item)
                        if hasattr(item, "_resolve_links"):
                            item._resolve_links(node_lookup)
                setattr(self, property.name, resolved_values)


# The properties `by_name()` searches, other than "synonyms", which is list-valued and so is handled separately.
NAMELIKE_PROPERTIES = ("name", "lookup_label", "family_name", "full_name", "short_name", "abbreviation")

# Letters that `remove_accents()` cannot handle by stripping combining marks, because
# the accent is part of the letter shape or the plain form is more than one letter.
SPECIAL_LETTERS = str.maketrans(
    {
        "Ł": "L",
        "ł": "l",
        "Ø": "O",
        "ø": "o",
        "Đ": "D",
        "đ": "d",
        "Ð": "D",
        "ð": "d",
        "Þ": "Th",
        "þ": "th",
        "Æ": "AE",
        "æ": "ae",
        "Œ": "OE",
        "œ": "oe",
        "ß": "ss",
        "ẞ": "SS",
        "Ə": "E",
        "ə": "e",
        "ı": "i",
    }
)

MATCH_TYPES = ("equals", "contains", "within")


def remove_accents(s):
    """
    Strip accents (acute, grave, circumflex) and other diacritical marks (cedilla, tilde,
    ring, etc.) from a string, and replace special letters (ß, œ, æ, ø, ł, etc.) by their closest
    plain-letter equivalents (e.g. "ß" with "ss").
    """
    nfd_form = unicodedata.normalize("NFD", s)
    stripped = "".join(c for c in nfd_form if not unicodedata.combining(c))
    return stripped.translate(SPECIAL_LETTERS)


def normalize_name(s, case_sensitive=True, ignore_accents=False, ignore_separators=False):
    """
    Put a name-like string into the form in which `matches_name()` compares names.

    Args:
        s (str): the string to normalize.
        case_sensitive (bool, optional): if False, case-fold the string. Defaults to True.
        ignore_accents (bool, optional): if True, apply `remove_accents()`. Defaults to False.
        ignore_separators (bool, optional): if True, replace hyphens, underscores and slashes
            with spaces, and collapse runs of whitespace to a single space. Defaults to False.
    """
    if not case_sensitive:
        s = s.casefold()
    if ignore_accents:
        s = remove_accents(s)
    if ignore_separators:
        s = s.replace("-", " ").replace("_", " ").replace("/", " ")
        s = " ".join(s.split())
    return s


def matches_name(value, query, match="equals", case_sensitive=True, ignore_accents=False,
                 ignore_separators=False):
    """
    Whether a name-like property value matches a search string.

    This is the comparison `by_name()` applies to each name in the instance library.

    Args:
        value (str): a name-like property value belonging to a metadata node.
        query (str): the string being searched for.
        match (str, optional): either "equals" (exact match - default), "contains"
            (`value` contains `query`), or "within" (`query` contains `value`).
        case_sensitive (bool, optional): Whether the comparison should be case-sensitive.
            Defaults to True.
        ignore_accents (bool, optional): Whether to ignore accents (acute, grave, circumflex)
            and other diacritical marks (cedilla, tilde, ring, etc.) when matching. Also treat
            special letters (ß, œ, æ, ø, ł, etc.) as their closest plain-letter equivalents
            (e.g. "ß" as "ss"). Defaults to False.
        ignore_separators (bool, optional): Whether to ignore hyphens ("-"), underscores ("_"),
            slashes ("/"), and repeated whitespace when matching, by collapsing them all to a
            single space. Defaults to False.

    Raises:
        ValueError: if `match` is not one of "equals", "contains" or "within".
    """
    normalized_value = normalize_name(value, case_sensitive, ignore_accents, ignore_separators)
    normalized_query = normalize_name(query, case_sensitive, ignore_accents, ignore_separators)
    if match == "equals":
        return normalized_value == normalized_query
    elif match == "contains":
        return normalized_query in normalized_value
    elif match == "within":
        return normalized_value in normalized_query
    else:
        raise ValueError("'match' must be either 'equals', 'contains', or 'within'")


class LinkedMetadata(Node):
    """
    A Python representation of a metadata node that should have a unique identifier.
    """

    _instance_lookup = None

    def __init__(self, id=None, **properties):
        self.id = id  # todo: check this is a URI
        for name, value in properties.items():
            setattr(self, name, value)

    def save(self, file_path, indent=2):
        """
        Save this object to a file in JSON-LD format.

        It is recommended to use the extension ".jsonld".
        """
        with open(file_path, "w") as output_file:
            json.dump(self.to_jsonld(), output_file, indent=indent)

    @classmethod
    def load(cls, file_path, ignore_unexpected_keys=False):
        """
        Create a Python object representing a metadata node from a JSON-LD file.

        By default, a NameError will be raised if the data contain keys that are not
        recognised by this metadata node.
        If `ignore_unexpected_keys` is set to True, no error is raised.
        """
        with open(file_path, "r") as input_file:
            data = json.load(input_file)
        return cls.from_jsonld(data, ignore_unexpected_keys=ignore_unexpected_keys)


class EmbeddedMetadata(Node):
    """
    A Python representation of a metadata node that should only be embedded within another node,
    and should not have a unique identifier.
    """

    def __init__(self, **properties):
        for name, value in properties.items():
            setattr(self, name, value)


class Link:
    """Representation of a metadata node for which only the identifier is currently known."""

    def __init__(self, identifier, allowed_types=None):
        self.identifier = identifier
        self.allowed_types = allowed_types

    def to_jsonld(self):
        return {
            "@id": self.identifier
        }


class IRI:
    """
    Representation of an International Resource Identifier
    """

    def __init__(self, value: Union[str, IRI]):
        if isinstance(value, IRI):
            iri = value.value
        else:
            iri = value
        self.value: str = iri

    def __eq__(self, other):
        return self.__class__ == other.__class__ and self.value == other.value

    def __repr__(self):
        return f"IRI({self.value})"

    def __str__(self):
        return self.value

    def to_jsonld(self):
        return self.value

    def _validate(self, ignore=None, seen=None):
        if ignore is None:
            ignore = []
        failures = defaultdict(list)
        if "value" in ignore:
            return failures
        if self.value.startswith("file"):
            failures["value"].append("IRI points to a local file path")
        if not rfc3987.match(self.value, rule="IRI"):
            if rfc3987.match(self.value.replace(" ", "%20"), rule="IRI"):
                failures["value"].append("Invalid IRI - replace spaces with '%20'")
            else:
                failures["value"].append("Invalid IRI")
        return failures
