# this file was auto-generated!


from openminds.v3.controlled_terms.model_abstraction_level import ModelAbstractionLevel


ModelAbstractionLevel.algorithm = ModelAbstractionLevel(
    id="https://openminds.ebrains.eu/instances/modelAbstractionLevel/algorithm",
    definition="Modelling of a neural structure or process as an algorithm",
    name="algorithm",
)

ModelAbstractionLevel.cognitive_modelling = ModelAbstractionLevel(
    id="https://openminds.ebrains.eu/instances/modelAbstractionLevel/cognitiveModelling",
    definition="Modelling of cognitive processes",
    name="cognitive modelling",
    synonyms=["cognitive model", "cognitive modeling"],
)

ModelAbstractionLevel.population_modelling = ModelAbstractionLevel(
    id="https://openminds.ebrains.eu/instances/modelAbstractionLevel/populationModelling",
    definition="Modelling of neural circuits at the population level",
    name="population modelling",
    synonyms=["population model"],
)

ModelAbstractionLevel.population_modelling_neural_field = ModelAbstractionLevel(
    id="https://openminds.ebrains.eu/instances/modelAbstractionLevel/populationModelling-neuralField",
    definition="Modelling neural populations using the approximation of a neural field",
    name="population modelling: neural field",
    synonyms=[
        "neural field population model",
        "neural field population modeling",
        "neural field population modelling",
        "neural-field population model",
        "neural-field population modeling",
        "neural-field population modelling",
        "population modeling: neural field",
        "population modeling: neural-field",
        "population modelling: neural-field",
    ],
)

ModelAbstractionLevel.population_modelling_neural_mass = ModelAbstractionLevel(
    id="https://openminds.ebrains.eu/instances/modelAbstractionLevel/populationModelling-neuralMass",
    definition="Modelling neural populations using the approximation of neural masses",
    name="population modelling: neural mass",
    synonyms=[
        "neural mass model",
        "neural mass modeling",
        "neural mass modelling",
        "neural mass population model",
        "neural mass population modeling",
        "neural mass population modelling",
        "neural-mass model",
        "neural-mass modeling",
        "neural-mass modelling",
        "neural-mass population model",
        "neural-mass population modeling",
        "neural-mass population modelling",
        "population modeling: neural mass",
        "population modeling: neural-mass",
        "population modelling: neural-mass",
    ],
)

ModelAbstractionLevel.protein_structure = ModelAbstractionLevel(
    id="https://openminds.ebrains.eu/instances/modelAbstractionLevel/proteinStructure",
    definition="Modelling of protein structure",
    name="protein structure",
)

ModelAbstractionLevel.rate_neurons = ModelAbstractionLevel(
    id="https://openminds.ebrains.eu/instances/modelAbstractionLevel/rateNeurons",
    definition="Modelling neural networks in which individual neurons are represented by their firing rate",
    name="rate neurons",
)

ModelAbstractionLevel.spiking_neurons = ModelAbstractionLevel(
    id="https://openminds.ebrains.eu/instances/modelAbstractionLevel/spikingNeurons",
    definition="Modelling neural networks in which the action potentials of individual neurons are represented",
    name="spiking neurons",
    synonyms=["SNN", "spiking network", "spiking neural network"],
)

ModelAbstractionLevel.spiking_neurons_biophysical = ModelAbstractionLevel(
    id="https://openminds.ebrains.eu/instances/modelAbstractionLevel/spikingNeurons-biophysical",
    definition="Modelling neural networks in which individual neurons are represented by models with detailed morphology and biophysical models of ion channels",
    name="spiking neurons: biophysical",
    synonyms=[
        "biophysical SNN",
        "biophysical spiking network",
        "biophysical spiking neural network",
        "biophysical spiking neurons",
        "SNN: biophysical",
        "spiking network: biophysical",
        "spiking neural network: biophysical",
    ],
)

ModelAbstractionLevel.spiking_neurons_point_neuron = ModelAbstractionLevel(
    id="https://openminds.ebrains.eu/instances/modelAbstractionLevel/spikingNeurons-pointNeuron",
    definition="Modelling neural networks in which individual neurons are represented by point neuron models",
    name="spiking neurons: point neuron",
    synonyms=[
        "point neuron SNN",
        "point neuron spiking network",
        "point neuron spiking neural network",
        "point neuron spiking neurons",
        "point-neuron SNN",
        "point-neuron spiking network",
        "point-neuron spiking neural network",
        "point-neuron spiking neurons",
        "SNN: point neuron",
        "spiking network: point neuron",
        "spiking neural network: point neuron",
    ],
)

ModelAbstractionLevel.statistical_modelling = ModelAbstractionLevel(
    id="https://openminds.ebrains.eu/instances/modelAbstractionLevel/statisticalModelling",
    definition="Statistical modelling of neural data generation",
    name="statistical modelling",
    synonyms=["statistical model", "statistical modeling"],
)

ModelAbstractionLevel.systems_biology = ModelAbstractionLevel(
    id="https://openminds.ebrains.eu/instances/modelAbstractionLevel/systemsBiology",
    definition="Modelling of neural systems below the level of individual neurons",
    name="systems biology",
)

ModelAbstractionLevel.systems_biology_continuous = ModelAbstractionLevel(
    id="https://openminds.ebrains.eu/instances/modelAbstractionLevel/systemsBiology-continuous",
    definition="Systems biology modelling using concentrations",
    name="systems biology: continuous",
)

ModelAbstractionLevel.systems_biology_discrete = ModelAbstractionLevel(
    id="https://openminds.ebrains.eu/instances/modelAbstractionLevel/systemsBiology-discrete",
    definition="Systems biology modelling using representations of individual particles",
    name="systems biology: discrete",
)

ModelAbstractionLevel.systems_biology_flux_balance = ModelAbstractionLevel(
    id="https://openminds.ebrains.eu/instances/modelAbstractionLevel/systemsBiology-fluxBalance",
    definition="Systems biology modelling using flux balance analysis",
    name="systems biology: flux balance",
)
