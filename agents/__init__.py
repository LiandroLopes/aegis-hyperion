"""
A.E.G.I.S. Hyperion Autonomous Agents Registry Package
Exposes all 13 specialized autonomous agents and their canonical & legacy aliases.
"""
from agents.prime_orchestrator.orchestrator import PrimeOrchestrator, refine_task_prompt
from agents.system_architect.architect import SystemArchitect
from agents.hyperdev.dev_builder import HyperDev
from agents.qa_sentry.qa_sentry import QASentry
from agents.code_reviewer.code_reviewer import CodeReviewer
from agents.security_sentinel.security_master import SecuritySentinel
from agents.research_analyst.researcher import ResearchAnalyst
from agents.cloud_ops.devops_cloud import CloudOpsEngineer
from agents.doc_engine.doc_engine import DocEngine
from agents.data_scientist.data_analyst import DataScientist
from agents.forensic_investigator.forensic_expert import ForensicInvestigator
from agents.system_watchdog.watchdog import SystemWatchdog
from agents.edge_bridge.iot_bridge import EdgeBridge

# Aliases for STARK compatibility & alternative naming conventions
SysOrchestrator = PrimeOrchestrator
Architect = SystemArchitect
DevBuilder = HyperDev
OpsTester = QASentry
SecMaster = SecuritySentinel
Researcher = ResearchAnalyst
DevOpsAgent = CloudOpsEngineer
DocWriter = DocEngine
DataAnalyst = DataScientist
ForensicAnalyzer = ForensicInvestigator
MonitorAgent = SystemWatchdog
IoTAgent = EdgeBridge

__all__ = [
    "PrimeOrchestrator", "SysOrchestrator", "refine_task_prompt",
    "SystemArchitect", "Architect",
    "HyperDev", "DevBuilder",
    "QASentry", "OpsTester",
    "CodeReviewer",
    "SecuritySentinel", "SecMaster",
    "ResearchAnalyst", "Researcher",
    "CloudOpsEngineer", "DevOpsAgent",
    "DocEngine", "DocWriter",
    "DataScientist", "DataAnalyst",
    "ForensicInvestigator", "ForensicAnalyzer",
    "SystemWatchdog", "MonitorAgent",
    "EdgeBridge", "IoTAgent"
]
