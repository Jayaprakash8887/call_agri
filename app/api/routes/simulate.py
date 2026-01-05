"""
Call simulation API for local development and testing.
Allows testing the full conversation flow without telephony integration.
"""

from datetime import datetime
import uuid

from fastapi import APIRouter

from app.core.logging import get_logger
from app.db import get_state_store
from app.models import (
    AgentState,
    ConversationState,
    AgentResponse,
    Language,
    InputType,
)
from app.services.agent import AgentStateMachine

logger = get_logger(__name__)
router = APIRouter()


class CallSimulator:
    """
    Simulates a call session for testing.
    Maintains state and allows step-by-step interaction.
    """

    def __init__(self, call_id: str | None = None):
        self.call_id = call_id or f"sim_{uuid.uuid4().hex[:8]}"
        self.state_machine = AgentStateMachine()
        self.conversation_state = ConversationState(call_id=self.call_id)
        self.history: list[dict] = []

    async def start(self) -> AgentResponse:
        """Start a simulated call."""
        response = await self.state_machine.start(self.conversation_state)
        self._log_turn("system", response.prompt.text, response.agent_state)
        return response

    async def send_input(self, text: str, confidence: float = 0.9) -> AgentResponse:
        """Send simulated user input."""
        self._log_turn("user", text, self.conversation_state.current_state)

        response = await self.state_machine.process_input(
            state=self.conversation_state,
            input_text=text,
            confidence=confidence,
        )

        self._log_turn("system", response.prompt.text, response.agent_state)
        return response

    async def send_dtmf(self, digit: str) -> AgentResponse:
        """Send simulated DTMF input."""
        return await self.send_input(digit, confidence=1.0)

    def _log_turn(self, role: str, text: str, state: AgentState):
        """Log a conversation turn."""
        self.history.append({
            "timestamp": datetime.utcnow().isoformat(),
            "role": role,
            "text": text,
            "state": state.value,
        })

    def get_state(self) -> dict:
        """Get current simulation state."""
        return {
            "call_id": self.call_id,
            "current_state": self.conversation_state.current_state.value,
            "language": self.conversation_state.language.value if self.conversation_state.language else None,
            "consent": self.conversation_state.consent_status,
            "collected_answers": self.conversation_state.collected_answers,
            "retry_count": self.conversation_state.retry_count,
        }


# Store active simulations
_simulations: dict[str, CallSimulator] = {}


@router.post("/start")
async def start_simulation():
    """
    Start a new call simulation.

    Returns the initial prompt and simulation ID.
    """
    simulator = CallSimulator()
    response = await simulator.start()

    # Store simulator
    _simulations[simulator.call_id] = simulator

    return {
        "simulation_id": simulator.call_id,
        "response": {
            "state": response.agent_state.value,
            "prompt": response.prompt.text,
            "language": response.prompt.language,
            "expected_input": response.next_expected_input.value if hasattr(response, 'next_expected_input') else "speech",
        },
        "instructions": "Use /simulate/{id}/input to send text, /simulate/{id}/dtmf to send digits",
    }


@router.post("/{simulation_id}/input")
async def send_simulation_input(simulation_id: str, text: str, confidence: float = 0.9):
    """
    Send text input to a simulation.

    Simulates ASR transcription result.
    """
    if simulation_id not in _simulations:
        return {"error": f"Simulation {simulation_id} not found"}

    simulator = _simulations[simulation_id]
    response = await simulator.send_input(text, confidence)

    return {
        "simulation_id": simulation_id,
        "input": text,
        "response": {
            "state": response.agent_state.value,
            "prompt": response.prompt.text,
            "should_end": response.should_end_call,
        },
        "current_state": simulator.get_state(),
    }


@router.post("/{simulation_id}/dtmf")
async def send_simulation_dtmf(simulation_id: str, digit: str):
    """
    Send DTMF digit to a simulation.

    Simulates phone keypad input.
    """
    if simulation_id not in _simulations:
        return {"error": f"Simulation {simulation_id} not found"}

    if not digit or digit not in "0123456789*#":
        return {"error": "Invalid DTMF digit"}

    simulator = _simulations[simulation_id]
    response = await simulator.send_dtmf(digit)

    return {
        "simulation_id": simulation_id,
        "dtmf": digit,
        "response": {
            "state": response.agent_state.value,
            "prompt": response.prompt.text,
            "should_end": response.should_end_call,
        },
        "current_state": simulator.get_state(),
    }


@router.get("/{simulation_id}/state")
async def get_simulation_state(simulation_id: str):
    """Get the current state of a simulation."""
    if simulation_id not in _simulations:
        return {"error": f"Simulation {simulation_id} not found"}

    simulator = _simulations[simulation_id]
    return {
        "simulation_id": simulation_id,
        "state": simulator.get_state(),
        "history": simulator.history,
    }


@router.delete("/{simulation_id}")
async def end_simulation(simulation_id: str):
    """End and cleanup a simulation."""
    if simulation_id not in _simulations:
        return {"error": f"Simulation {simulation_id} not found"}

    simulator = _simulations.pop(simulation_id)
    return {
        "simulation_id": simulation_id,
        "status": "ended",
        "final_state": simulator.get_state(),
        "history": simulator.history,
    }


@router.get("/list")
async def list_simulations():
    """List all active simulations."""
    return {
        "active_simulations": [
            {"id": sim_id, "state": sim.conversation_state.current_state.value}
            for sim_id, sim in _simulations.items()
        ],
        "count": len(_simulations),
    }


@router.post("/full-flow")
async def run_full_flow_simulation(language_choice: str = "1"):
    """
    Run a complete call simulation with happy path.

    Useful for quick testing of the entire flow.
    """
    simulator = CallSimulator()

    results = []

    # Start
    response = await simulator.start()
    results.append({"step": "start", "prompt": response.prompt.text, "state": response.agent_state.value})

    # Language selection (DTMF)
    response = await simulator.send_dtmf(language_choice)
    results.append({"step": "language", "prompt": response.prompt.text, "state": response.agent_state.value})

    # Consent
    response = await simulator.send_input("haan", confidence=0.95)
    results.append({"step": "consent", "prompt": response.prompt.text, "state": response.agent_state.value})

    # Profile questions
    response = await simulator.send_input("Bengaluru", confidence=0.85)
    results.append({"step": "district", "prompt": response.prompt.text, "state": response.agent_state.value})

    response = await simulator.send_input("one acre", confidence=0.8)
    results.append({"step": "landholding", "prompt": response.prompt.text, "state": response.agent_state.value})

    response = await simulator.send_input("borewell", confidence=0.9)
    results.append({"step": "irrigation", "prompt": response.prompt.text, "state": response.agent_state.value})

    # Crop readiness questions
    response = await simulator.send_input("paddy", confidence=0.9)
    results.append({"step": "crop", "prompt": response.prompt.text, "state": response.agent_state.value})

    response = await simulator.send_input("yes", confidence=0.95)
    results.append({"step": "seed", "prompt": response.prompt.text, "state": response.agent_state.value})

    response = await simulator.send_input("no", confidence=0.9)
    results.append({"step": "fertilizer", "prompt": response.prompt.text, "state": response.agent_state.value})

    response = await simulator.send_input("yes", confidence=0.9)
    results.append({"step": "irrigation_adequate", "prompt": response.prompt.text, "state": response.agent_state.value})

    response = await simulator.send_input("water availability", confidence=0.8)
    results.append({"step": "concern", "prompt": response.prompt.text, "state": response.agent_state.value})

    # Advisory (auto-generated based on responses)
    response = await simulator.send_input("okay", confidence=0.9)
    results.append({"step": "advisory_ack", "prompt": response.prompt.text, "state": response.agent_state.value})

    # Follow-up offer
    response = await simulator.send_input("yes", confidence=0.9)
    results.append({"step": "followup", "prompt": response.prompt.text, "state": response.agent_state.value})

    return {
        "simulation_id": simulator.call_id,
        "flow": results,
        "final_state": simulator.get_state(),
        "collected_data": simulator.conversation_state.collected_answers,
    }
