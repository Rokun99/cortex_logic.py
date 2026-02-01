import networkx as nx
from enum import Enum
from typing import List, Dict, Optional

class TaskPriority(Enum):
    CRITICAL = 1
    HIGH = 2
    NORMAL = 3
    OPTIONAL = 4

class CortexEngine:
    """
    Das 'Gehirn' des T.R.A.C.E. Agenten.
    Implementiert: Graph-Planung, Risiko-Bayes-Update und Fehler-Taxonomie.
    """
    
    def __init__(self):
        self.knowledge_graph = nx.DiGraph()  # Directed Acyclic Graph für Abhängigkeiten
        self.error_history = []
        self.risk_threshold = 0.7  # Ab hier wird der User gefragt (Phase 2.2)

    # --- MODUL 1: ALGORITHMISCHE PLANUNG (Graph Theory) ---
    
    def add_task(self, task_id: str, dependencies: List[str] = [], priority: TaskPriority = TaskPriority.NORMAL):
        """Fügt eine Aufgabe in den Planungs-Graphen ein."""
        self.knowledge_graph.add_node(task_id, priority=priority)
        for dep in dependencies:
            self.knowledge_graph.add_edge(dep, task_id)
    
    def get_execution_order(self) -> List[str]:
        """
        Bestimmt die perfekte Reihenfolge mittels topologischer Sortierung (DAG).
        Verhindert Zirkelbezüge (Deadlocks).
        """
        try:
            # Prüft mathematisch auf Zyklen (Deadlocks)
            return list(nx.topological_sort(self.knowledge_graph))
        except nx.NetworkXUnfeasible:
            return ["CRITICAL ERROR: Circular dependency detected in plan. Re-plan required."]

    def get_critical_path(self) -> List[str]:
        """Identifiziert Aufgaben, die absolut nicht scheitern dürfen."""
        return [n for n, d in self.knowledge_graph.nodes(data=True) if d.get('priority') == TaskPriority.CRITICAL]

    # --- MODUL 2: MENTAL MODEL REASONING (Bayes & Logic) ---

    def assess_risk(self, action: str, missing_params: bool, is_reversible: bool) -> str:
        """
        Entscheidet basierend auf Risiko-Logik: Tool nutzen oder User fragen?
        """
        risk_score = 0.0
        
        if not is_reversible: risk_score += 0.5
        if missing_params: risk_score += 0.3
        
        # Heuristik: "First Principles" - Ist die Aktion destruktiv?
        if "delete" in action.lower() or "send" in action.lower():
            risk_score += 0.4

        if risk_score >= self.risk_threshold:
            return "ASK_USER"
        else:
            return "EXECUTE_WITH_DEFAULTS"

    # --- MODUL 3: TROUBLESHOOTING & ROOT CAUSE (5 Whys) ---

    def analyze_failure(self, error_msg: str, attempt_count: int) -> str:
        """
        Wendet Fehler-Taxonomie an, um blinde Wiederholungen zu vermeiden.
        """
        self.error_history.append(error_msg)
        
        # Taxonomie-Check
        if "403" in error_msg or "Auth" in error_msg:
            return "STOP: Credential Error. Retrying won't fix this. Ask User for keys."
        
        if "Timeout" in error_msg or "503" in error_msg:
            if attempt_count < 3:
                return "RETRY: Transient Network Error. Backoff and try again."
            else:
                return "STOP: Persistent Network Issues. Check connectivity."
        
        if "ValueError" in error_msg or "Syntax" in error_msg:
            return "RE-PLAN: Logic Error. The arguments provided were wrong. Change strategy."

        return "UNKNOWN: Apply '5 Whys' reasoning in next prompt."

# --- BEISPIEL ANWENDUNG (Simulation) ---

if __name__ == "__main__":
    cortex = CortexEngine()
    
    print("--- 1. Planung eines komplexen Codings ---")
    # Szenario: User will ein Skript, das Daten scrapt und speichert
    cortex.add_task("Install Libraries", priority=TaskPriority.HIGH)
    cortex.add_task("Write Scraper", dependencies=["Install Libraries"])
    cortex.add_task("Write DB Connector", dependencies=["Install Libraries"])
    cortex.add_task("Run Test", dependencies=["Write Scraper", "Write DB Connector"], priority=TaskPriority.CRITICAL)
    
    execution_plan = cortex.get_execution_order()
    print(f"Optimale Ausführungsreihenfolge: {execution_plan}")
    
    

    print("\n--- 2. Risiko-Bewertung ---")
    # Szenario: Sende Email ohne Betreff (Irreversibel, Parameter fehlt)
    decision = cortex.assess_risk(action="send_email", missing_params=True, is_reversible=False)
    print(f"Entscheidung für 'send_email': {decision}")
    
    print("\n--- 3. Fehler-Handling ---")
    # Szenario: 403 Forbidden Fehler
    strategy = cortex.analyze_failure("Error 403: Forbidden", attempt_count=1)
    print(f"Strategie bei 403 Fehler: {strategy}")
