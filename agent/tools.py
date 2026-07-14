"""
LangGraph Agent Tools – CRM HCP Module
---------------------------------------
Five tools required for the sales field-rep AI agent:
  1. log_interaction       – capture & persist an HCP interaction (with LLM summarization)
  2. edit_interaction      – modify an existing logged interaction
  3. get_hcp_profile       – retrieve HCP details + interaction history
  4. schedule_follow_up    – create a follow-up action/reminder
  5. search_materials      – look up available materials/samples by keyword or product
"""

import json
from datetime import datetime
from typing import Optional, Union
from langchain_core.tools import tool
from sqlalchemy.orm import Session


# ── Helpers ──────────────────────────────────────────────────────────────────

def _get_db() -> Session:
    """Return a raw SQLAlchemy session for use inside tools."""
    from database import SessionLocal
    return SessionLocal()


def _llm_summarize(raw_text: str, llm) -> str:
    """Use the primary LLM to summarize a freeform interaction note."""
    prompt = (
        "You are a pharmaceutical CRM assistant. "
        "Extract and summarize the following field-rep interaction note. "
        "Return a concise 2-3 sentence professional summary covering: "
        "HCP name, products/topics discussed, HCP sentiment, and any materials shared.\n\n"
        f"Note: {raw_text}"
    )
    result = llm.invoke(prompt)
    return result.content if hasattr(result, "content") else str(result)


def _extract_entities(raw_text: str, llm) -> dict:
    """
    Use the LLM to extract structured fields from a freeform chat message.
    Returns a dict with keys: topics, sentiment, materials, outcomes.
    """
    prompt = (
        "Extract the following fields from this interaction note as JSON only "
        "(no markdown, no explanation):\n"
        '{"topics_discussed": "...", "sentiment": "positive|neutral|negative", '
        '"materials_shared": ["..."], "outcomes": "..."}\n\n'
        f"Note: {raw_text}"
    )
    result = llm.invoke(prompt)
    text = result.content if hasattr(result, "content") else str(result)
    try:
        # Strip any accidental markdown fences
        text = text.strip().lstrip("```json").lstrip("```").rstrip("```").strip()
        return json.loads(text)
    except Exception:
        return {
            "topics_discussed": raw_text,
            "sentiment": "neutral",
            "materials_shared": [],
            "outcomes": "",
        }


def _coerce_hcp_id(hcp_id: Union[int, str]) -> tuple[Optional[int], Optional[str]]:
    """
    Normalize an hcp_id that may arrive as int or str (models sometimes emit
    strings even when asked for an integer). Returns (id, error_message).
    Exactly one of the two will be non-None.
    """
    if isinstance(hcp_id, bool):
        # bool is a subclass of int in Python - guard against True/False sneaking in
        return None, "hcp_id must be a valid integer HCP database ID, not a boolean."

    if isinstance(hcp_id, int):
        return hcp_id, None

    if isinstance(hcp_id, str):
        stripped = hcp_id.strip()
        if stripped.isdigit():
            return int(stripped), None
        return None, (
            f"'{hcp_id}' is not a valid HCP ID. Call find_hcp with the HCP's name "
            "first to resolve a valid integer ID, then call this tool again with that ID."
        )

    return None, "hcp_id must be a valid integer HCP database ID. Call find_hcp first."


def make_find_hcp_tool():
    @tool
    def find_hcp(name: str) -> str:
        """
        Find an HCP by name and return its database ID.

        Always use this tool before log_interaction if the HCP ID is unknown.
        """

        from models import HCP

        db = _get_db()
        try:
            hcp = (
                db.query(HCP)
                .filter(HCP.name.ilike(f"%{name}%"))
                .first()
            )

            if not hcp:
                return json.dumps({
                    "found": False,
                    "message": f"No HCP found with name '{name}'"
                })

            return json.dumps({
                "found": True,
                "id": hcp.id,
                "name": hcp.name,
                "specialty": hcp.specialty,
                "clinic": hcp.clinic
            })

        finally:
            db.close()

    return find_hcp

# ─────────────────────────────────────────────────────────────────────────────
# Tool 1 – log_interaction
# ─────────────────────────────────────────────────────────────────────────────

def make_log_interaction_tool(llm):
    @tool
    def log_interaction(
        hcp_id: Union[int, str],
        raw_note: str,
        topics_discussed: Optional[str] = None,
        materials_shared: Optional[str] = None,
        samples_distributed: Optional[str] = None,
        sentiment: Optional[str] = None,
        outcomes: Optional[str] = None,
    ) -> str:
        """
        Log a new interaction with an HCP.

        IMPORTANT:
        - hcp_id must be a valid INTEGER database ID.
        - Never use strings like "unknown" for hcp_id.
        - If you don't know the HCP ID, use the find_hcp tool first.
        - Only call this tool after obtaining a valid HCP ID.

        Args:
            hcp_id: Integer database ID of the HCP (as returned by find_hcp).
            raw_note: Freeform interaction note.
            topics_discussed: Optional topics discussed.
            materials_shared: Optional materials shared.
            samples_distributed: Optional samples distributed.
            sentiment: positive, neutral, or negative.
            outcomes: Optional outcomes.

        Returns:
            JSON string containing the created interaction.
        """
        from models import Interaction, HCP, SentimentEnum

        # hcp_id is declared as Union[int, str] so the API-level schema never
        # hard-rejects the call. We validate/coerce it here instead, where we
        # can return a helpful error the agent can act on (e.g. retry via find_hcp)
        # rather than crashing the whole request.
        hcp_id, hcp_id_error = _coerce_hcp_id(hcp_id)
        if hcp_id_error:
            return json.dumps({"success": False, "error": hcp_id_error})

        db = _get_db()
        try:
            hcp = db.query(HCP).filter(HCP.id == hcp_id).first()
            if not hcp:
                return json.dumps({"error": f"HCP with id {hcp_id} not found."})

            # If coming from chat, let the LLM fill in the structured fields
            if raw_note and not topics_discussed:
                extracted = _extract_entities(raw_note, llm)
                topics_discussed = extracted.get("topics_discussed", raw_note)
                sentiment = sentiment or extracted.get("sentiment", "neutral")
                materials_shared = materials_shared or ", ".join(
                    extracted.get("materials_shared", [])
                )
                outcomes = outcomes or extracted.get("outcomes", "")

            ai_summary = _llm_summarize(raw_note or topics_discussed or "", llm)

            mat_list = [m.strip() for m in (materials_shared or "").split(",") if m.strip()]
            samp_list = [s.strip() for s in (samples_distributed or "").split(",") if s.strip()]

            sentiment_val = SentimentEnum(sentiment) if sentiment in ("positive", "neutral", "negative") else SentimentEnum.neutral

            interaction = Interaction(
                hcp_id=hcp_id,
                topics_discussed=topics_discussed,
                materials_shared=mat_list,
                samples_distributed=samp_list,
                sentiment=sentiment_val,
                outcomes=outcomes,
                ai_summary=ai_summary,
                raw_chat_input=raw_note,
            )
            db.add(interaction)
            db.commit()
            db.refresh(interaction)

            return {
    "success": True,

    "reply": f"Interaction logged successfully for {hcp.name}.",

    "interaction": {
        "id": interaction.id,
        "hcp_id": interaction.hcp_id,
        "topics_discussed": interaction.topics_discussed,
        "materials_shared": interaction.materials_shared,
        "samples_distributed": interaction.samples_distributed,
        "sentiment": interaction.sentiment.value,
        "outcomes": interaction.outcomes,
        "ai_summary": interaction.ai_summary,
        "created_at": interaction.created_at.isoformat()
            if interaction.created_at else None,
    }
}
        finally:
            db.close()

    return log_interaction


# ─────────────────────────────────────────────────────────────────────────────
# Tool 2 – edit_interaction
# ─────────────────────────────────────────────────────────────────────────────

def make_edit_interaction_tool(llm):
    @tool
    def edit_interaction(
        interaction_id: int,
        topics_discussed: Optional[str] = None,
        materials_shared: Optional[str] = None,
        samples_distributed: Optional[str] = None,
        sentiment: Optional[str] = None,
        outcomes: Optional[str] = None,
    ) -> str:
        """
        Edit / update an existing logged HCP interaction.

        Only the fields you provide will be updated; omitted fields stay unchanged.
        The AI summary is automatically regenerated after the edit.

        Args:
            interaction_id: The ID of the interaction to update.
            topics_discussed: Updated topics (optional).
            materials_shared: Comma-separated updated material names (optional).
            samples_distributed: Comma-separated updated sample names (optional).
            sentiment: Updated sentiment – 'positive', 'neutral', or 'negative' (optional).
            outcomes: Updated outcomes/agreements (optional).

        Returns:
            JSON string confirming the update with the regenerated AI summary.
        """
        from models import Interaction, SentimentEnum

        db = _get_db()
        try:
            interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
            if not interaction:
                return json.dumps({"error": f"Interaction {interaction_id} not found."})

            if topics_discussed is not None:
                interaction.topics_discussed = topics_discussed
            if materials_shared is not None:
                interaction.materials_shared = [m.strip() for m in materials_shared.split(",") if m.strip()]
            if samples_distributed is not None:
                interaction.samples_distributed = [s.strip() for s in samples_distributed.split(",") if s.strip()]
            if sentiment in ("positive", "neutral", "negative"):
                interaction.sentiment = SentimentEnum(sentiment)
            if outcomes is not None:
                interaction.outcomes = outcomes

            # Regenerate AI summary from updated data
            summary_source = interaction.topics_discussed or interaction.raw_chat_input or ""
            interaction.ai_summary = _llm_summarize(summary_source, llm)

            db.commit()
            db.refresh(interaction)

            return json.dumps({
                "success": True,
                "interaction_id": interaction.id,
                "updated_fields": {
                    "topics_discussed": interaction.topics_discussed,
                    "materials_shared": interaction.materials_shared,
                    "sentiment": interaction.sentiment.value if interaction.sentiment else None,
                    "outcomes": interaction.outcomes,
                },
                "new_ai_summary": interaction.ai_summary,
            })
        finally:
            db.close()

    return edit_interaction


# ─────────────────────────────────────────────────────────────────────────────
# Tool 3 – get_hcp_profile
# ─────────────────────────────────────────────────────────────────────────────

def make_get_hcp_profile_tool():
    @tool
    def get_hcp_profile(hcp_id: Union[int, str]) -> str:
        """
        Retrieve the full profile of an HCP including recent interaction history.

        Args:
            hcp_id: The database ID of the HCP.

        Returns:
            JSON string with HCP details and the last 5 interactions.
        """
        from models import HCP, Interaction

        hcp_id, hcp_id_error = _coerce_hcp_id(hcp_id)
        if hcp_id_error:
            return json.dumps({"error": hcp_id_error})

        db = _get_db()
        try:
            hcp = db.query(HCP).filter(HCP.id == hcp_id).first()
            if not hcp:
                return json.dumps({"error": f"HCP {hcp_id} not found."})

            recent = (
                db.query(Interaction)
                .filter(Interaction.hcp_id == hcp_id)
                .order_by(Interaction.created_at.desc())
                .limit(5)
                .all()
            )

            interactions_data = [
                {
                    "id": i.id,
                    "date": i.created_at.isoformat() if i.created_at else None,
                    "topics_discussed": i.topics_discussed,
                    "sentiment": i.sentiment.value if i.sentiment else None,
                    "ai_summary": i.ai_summary,
                    "materials_shared": i.materials_shared,
                    "outcomes": i.outcomes,
                }
                for i in recent
            ]

            return json.dumps({
                "hcp": {
                    "id": hcp.id,
                    "name": hcp.name,
                    "specialty": hcp.specialty,
                    "clinic": hcp.clinic,
                    "email": hcp.email,
                    "phone": hcp.phone,
                    "territory": hcp.territory,
                },
                "recent_interactions": interactions_data,
                "total_interactions": len(hcp.interactions),
            })
        finally:
            db.close()

    return get_hcp_profile


# ─────────────────────────────────────────────────────────────────────────────
# Tool 4 – schedule_follow_up
# ─────────────────────────────────────────────────────────────────────────────

def make_schedule_follow_up_tool():
    @tool
    def schedule_follow_up(
        hcp_id: Union[int, str],
        action: str,
        due_date: Optional[str] = None,
        interaction_id: Optional[int] = None,
    ) -> str:
        """
        Schedule a follow-up action for an HCP after an interaction.

        Examples: scheduling a meeting, sending literature, arranging a sample drop.

        Args:
            hcp_id: The HCP to follow up with (as returned by find_hcp).
            action: Description of the follow-up action.
            due_date: ISO-format date/datetime string for when the action is due (optional).
            interaction_id: The interaction this follow-up relates to (optional).

        Returns:
            JSON string confirming the scheduled follow-up.
        """
        from models import FollowUp

        hcp_id, hcp_id_error = _coerce_hcp_id(hcp_id)
        if hcp_id_error:
            return json.dumps({"success": False, "error": hcp_id_error})

        db = _get_db()
        try:
            due = None
            if due_date:
                try:
                    due = datetime.fromisoformat(due_date)
                except ValueError:
                    pass

            follow_up = FollowUp(
                hcp_id=hcp_id,
                interaction_id=interaction_id,
                action=action,
                due_date=due,
                status="pending",
            )
            db.add(follow_up)
            db.commit()
            db.refresh(follow_up)

            return json.dumps({
                "success": True,
                "follow_up_id": follow_up.id,
                "hcp_id": hcp_id,
                "action": action,
                "due_date": due.isoformat() if due else None,
                "status": "pending",
            })
        finally:
            db.close()

    return schedule_follow_up


# ─────────────────────────────────────────────────────────────────────────────
# Tool 5 – search_materials
# ─────────────────────────────────────────────────────────────────────────────

def make_search_materials_tool():
    @tool
    def search_materials(query: str, category: Optional[str] = None) -> str:
        """
        Search the materials library for brochures, clinical studies, or product samples.

        Useful when the field rep asks 'what brochures do we have for Product X?'

        Args:
            query: Keyword or product name to search for.
            category: Optional filter – 'brochure', 'sample', 'study', or 'detail aid'.

        Returns:
            JSON string listing matching materials (id, name, category, product).
        """
        from models import Material
        from sqlalchemy import or_

        db = _get_db()
        try:
            q = db.query(Material)
            q = q.filter(
                or_(
                    Material.name.ilike(f"%{query}%"),
                    Material.product.ilike(f"%{query}%"),
                    Material.description.ilike(f"%{query}%"),
                )
            )
            if category:
                q = q.filter(Material.category.ilike(f"%{category}%"))

            results = q.limit(10).all()
            data = [
                {
                    "id": m.id,
                    "name": m.name,
                    "category": m.category,
                    "product": m.product,
                    "description": m.description,
                }
                for m in results
            ]

            return json.dumps({
                "query": query,
                "category_filter": category,
                "count": len(data),
                "materials": data,
            })
        finally:
            db.close()

    return search_materials
