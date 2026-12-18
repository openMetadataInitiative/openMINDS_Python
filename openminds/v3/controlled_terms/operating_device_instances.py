# this file was auto-generated!


from openminds.base import IRI

from openminds.v3.controlled_terms.operating_device import OperatingDevice


OperatingDevice.desktop = OperatingDevice(
    id="https://openminds.ebrains.eu/instances/operatingDevice/desktop",
    name="desktop",
    preferred_ontology_identifier=IRI("https://www.wikidata.org/entity/Q56155"),
)

OperatingDevice.embedded_system = OperatingDevice(
    id="https://openminds.ebrains.eu/instances/operatingDevice/embeddedSystem",
    name="embedded system",
    preferred_ontology_identifier=IRI("https://www.wikidata.org/entity/Q193040"),
)

OperatingDevice.high_performance_computer = OperatingDevice(
    id="https://openminds.ebrains.eu/instances/operatingDevice/highPerformanceComputer",
    name="high-performance computer",
    synonyms=["HPC"],
)

OperatingDevice.mobile = OperatingDevice(
    id="https://openminds.ebrains.eu/instances/operatingDevice/mobile",
    name="mobile",
    preferred_ontology_identifier=IRI("https://www.wikidata.org/entity/Q5082128"),
)

OperatingDevice.neuromorphic_computer = OperatingDevice(
    id="https://openminds.ebrains.eu/instances/operatingDevice/neuromorphicComputer",
    definition="Very-large-scale integration (VLSI) systems containing electronic circuits used to mimic neuro-biological architectures present in the nervous system.",
    name="neuromorphic computer",
    preferred_ontology_identifier=IRI("https://www.wikidata.org/entity/Q56270917"),
)

OperatingDevice.server = OperatingDevice(
    id="https://openminds.ebrains.eu/instances/operatingDevice/server",
    name="server",
    preferred_ontology_identifier=IRI("https://www.wikidata.org/entity/Q64729893"),
)

OperatingDevice.supercomputer = OperatingDevice(
    id="https://openminds.ebrains.eu/instances/operatingDevice/supercomputer",
    definition="A type of computer with a high level of performance as compared to a general-purpose computer. A supercomputer is a type of high-performance computer. [adapted from [Wikipedia](https://en.wikipedia.org/wiki/Supercomputer)]",
    name="supercomputer",
)

OperatingDevice.web = OperatingDevice(
    id="https://openminds.ebrains.eu/instances/operatingDevice/web",
    name="web",
    preferred_ontology_identifier=IRI("https://www.wikidata.org/entity/Q6368"),
)
