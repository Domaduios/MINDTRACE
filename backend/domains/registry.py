from typing import Dict, List

from backend.domains.autonomous_agents import AutonomousAgentsDomain
from backend.domains.base import BaseDomain, DomainTemplate
from backend.domains.business_intelligence import BusinessIntelligenceDomain
from backend.domains.complex_decision import ComplexDecisionDomain
from backend.domains.cybersecurity import CybersecurityDomain
from backend.domains.education_learning import EducationLearningDomain
from backend.domains.environmental import EnvironmentalDomain
from backend.domains.human_safety import HumanSafetyDomain
from backend.domains.medical_simulation import MedicalSimulationDomain
from backend.domains.smart_cities import SmartCitiesDomain
from backend.domains.social_behavioral import SocialBehavioralDomain


_DOMAINS: List[BaseDomain] = [
    HumanSafetyDomain(),
    MedicalSimulationDomain(),
    EducationLearningDomain(),
    ComplexDecisionDomain(),
    SmartCitiesDomain(),
    CybersecurityDomain(),
    BusinessIntelligenceDomain(),
    SocialBehavioralDomain(),
    EnvironmentalDomain(),
    AutonomousAgentsDomain(),
]

DOMAIN_MAP: Dict[str, BaseDomain] = {d.domain_id: d for d in _DOMAINS}


def get_all_domains() -> List[BaseDomain]:
    return list(_DOMAINS)


def get_domain(domain_id: str) -> BaseDomain:
    if domain_id not in DOMAIN_MAP:
        raise KeyError(f"Unknown domain: {domain_id}")
    return DOMAIN_MAP[domain_id]


def get_all_templates() -> List[DomainTemplate]:
    templates: List[DomainTemplate] = []
    for d in _DOMAINS:
        templates.extend(d.get_templates())
    return templates
