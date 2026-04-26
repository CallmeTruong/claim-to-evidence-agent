from __future__ import annotations

from dataclasses import dataclass, field

from IPython.display import Markdown, display
from langgraph.types import Command


@dataclass
class ChatSessionStore:
    """In-memory session registry for notebook chat usage."""

    pending_configs: dict[str, dict] = field(default_factory=dict)
    run_counts: dict[str, int] = field(default_factory=dict)

    def next_config(self, session_id: str) -> dict:
        run_number = self.run_counts.get(session_id, 0) + 1
        self.run_counts[session_id] = run_number
        return {"configurable": {"thread_id": f"chat:{session_id}:run-{run_number}"}}


def _interrupt_value(result: dict):
    interrupts = result.get("__interrupt__")
    if not interrupts:
        return None
    first = interrupts[0] if isinstance(interrupts, list) else interrupts
    return getattr(first, "value", first)


def create_chat_ui(graph, initial_state_factory):
    """Create a small notebook chat UI for the compiled LangGraph app.

    The UI separates users by `session_id`. Each question creates a LangGraph
    thread under that session and stores the pending checkpoint until approval.
    """
    try:
        import ipywidgets as widgets
    except ImportError as exc:
        raise ImportError(
            "ipywidgets is required for the chat UI. Install it with: "
            "pip install ipywidgets"
        ) from exc

    store = ChatSessionStore()

    session_id = widgets.Text(
        value="user-1",
        description="Session",
        layout=widgets.Layout(width="320px"),
    )
    question = widgets.Textarea(
        value="Should a small edtech startup build an AI English speaking tutor for Vietnamese high school students?",
        description="Question",
        layout=widgets.Layout(width="760px", height="90px"),
    )
    feedback = widgets.Textarea(
        value="Proceed, but keep uncertainty visible and do not overstate weak evidence.",
        description="Feedback",
        layout=widgets.Layout(width="760px", height="70px"),
    )
    run_button = widgets.Button(description="Run Research", button_style="primary")
    approve_button = widgets.Button(description="Approve Memo", button_style="success")
    clear_button = widgets.Button(description="Clear Output")
    output = widgets.Output(layout=widgets.Layout(border="1px solid #ddd", padding="12px"))

    approve_button.disabled = True

    def current_session() -> str:
        return session_id.value.strip() or "default"

    def show_claims(payload: dict) -> None:
        claims = payload.get("claims", [])
        if not claims:
            return

        lines = ["### Claims Waiting For Review"]
        for item in claims:
            lines.append(
                f"- **{item['id']}** ({item['status']}, confidence {item['confidence']}): "
                f"{item['claim']}"
            )
        missing = payload.get("missing_evidence", [])
        if missing:
            lines.append("\n### Missing Evidence")
            lines.extend(f"- {item}" for item in missing)
        display(Markdown("\n".join(lines)))

    def on_run(_):
        sid = current_session()
        config = store.next_config(sid)
        state = initial_state_factory(question.value)

        with output:
            display(Markdown(f"## Session `{sid}`"))
            display(Markdown("Running research workflow..."))
            try:
                result = graph.invoke(state, config=config)
            except Exception as exc:
                display(Markdown(f"**Error:** `{type(exc).__name__}: {exc}`"))
                return

            payload = _interrupt_value(result)
            if payload:
                store.pending_configs[sid] = config
                approve_button.disabled = False
                display(Markdown("### Human Review Required"))
                show_claims(payload)
            else:
                display(Markdown(result.get("final_memo", "Workflow finished.")))

    def on_approve(_):
        sid = current_session()
        config = store.pending_configs.get(sid)
        if not config:
            with output:
                display(Markdown(f"No pending review found for session `{sid}`."))
            return

        approval = {"decision": "approve", "notes": feedback.value}
        with output:
            display(Markdown(f"## Session `{sid}`"))
            display(Markdown("Resuming after approval..."))
            try:
                result = graph.invoke(Command(resume=approval), config=config)
            except Exception as exc:
                display(Markdown(f"**Error:** `{type(exc).__name__}: {exc}`"))
                return

            store.pending_configs.pop(sid, None)
            approve_button.disabled = not bool(store.pending_configs)
            display(Markdown(result["final_memo"]))

    def on_clear(_):
        output.clear_output()

    run_button.on_click(on_run)
    approve_button.on_click(on_approve)
    clear_button.on_click(on_clear)

    controls = widgets.VBox(
        [
            session_id,
            question,
            feedback,
            widgets.HBox([run_button, approve_button, clear_button]),
            output,
        ]
    )
    return controls

