"""
Approval and validation endpoints for images.
"""

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from typing import Optional, List
from app.services.openai_service import OpenAIService
from app.utils.logger import logger

router = APIRouter(prefix="/api/v1", tags=["approval"])


class ApprovalManualRequest(BaseModel):
    """Request model for manual approval."""
    item_type: str
    item_id: str
    approved: bool
    comment: Optional[str] = None


class ApprovalAIRequest(BaseModel):
    """Request model for AI approval."""
    job_id: str
    phrase_id: str
    image_id: str
    phrase_text: str
    client_context: str


class ApprovalAIResponse(BaseModel):
    """Response model for AI approval."""
    approved: bool
    score: int
    reasons: List[str]
    summary: str


class ApprovalResponse(BaseModel):
    """Generic approval response."""
    success: bool
    message: str


@router.post("/approve/manual", response_model=ApprovalResponse)
async def approve_manual(request: ApprovalManualRequest) -> ApprovalResponse:
    """
    Manually approve or reject an image.

    Args:
        request: ApprovalManualRequest with item details

    Returns:
        ApprovalResponse: Success status
    """
    try:
        logger.info(
            f"Manual approval for {request.item_type} "
            f"{request.item_id}: {request.approved}"
        )

        # TODO: Save approval status to database/storage
        # For now, just log it

        return ApprovalResponse(
            success=True,
            message=f"Aprobación manual registrada: {request.item_id}"
        )

    except Exception as e:
        logger.error(f"Manual approval error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error al registrar aprobación manual",
        )


@router.post("/approve/ai", response_model=ApprovalAIResponse)
async def approve_with_ai(request: ApprovalAIRequest) -> ApprovalAIResponse:
    """
    Evaluate if image matches the phrase using OpenAI.

    Args:
        request: ApprovalAIRequest with phrase and context

    Returns:
        ApprovalAIResponse: Evaluation results with score and reasons
    """
    try:
        logger.info(
            f"AI approval requested for image {request.image_id} "
            f"with phrase: {request.phrase_text[:50]}..."
        )

        openai_service = OpenAIService()

        # Create evaluation prompt
        evaluation_prompt = f"""
Evalúa si la siguiente imagen es coherente y representa bien la frase publicitaria.

Contexto del cliente: {request.client_context}
Frase publicitaria: "{request.phrase_text}"

Basándote en:
1. ¿La imagen visualiza conceptos clave de la frase?
2. ¿El tono y estilo coinciden?
3. ¿Es publicitariamente efectiva?

Responde en JSON con exactamente esta estructura:
{{
  "approved": true/false,
  "score": número entre 0 y 100,
  "reasons": ["razón 1", "razón 2", "razón 3"],
  "summary": "resumen de 1-2 líneas"
}}

IMPORTANTE: Responde SOLO JSON, sin explicaciones adicionales.
"""

        # Call OpenAI to evaluate
        response = openai_service.client.chat.completions.create(
            model="gpt-4",
            messages=[
                {
                    "role": "user",
                    "content": evaluation_prompt,
                }
            ],
            temperature=0.5,
            max_tokens=500,
        )

        response_text = response.choices[0].message.content.strip()
        logger.debug(f"OpenAI evaluation response: {response_text}")

        # Parse JSON response
        import json
        try:
            eval_result = json.loads(response_text)
        except json.JSONDecodeError:
            # Try to extract JSON from response if wrapped
            import re
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                eval_result = json.loads(json_match.group())
            else:
                raise ValueError("Could not parse evaluation response")

        # Validate structure
        required_keys = {'approved', 'score', 'reasons', 'summary'}
        if not all(key in eval_result for key in required_keys):
            raise ValueError(f"Missing keys in evaluation: {required_keys - set(eval_result.keys())}")

        logger.info(
            f"AI evaluation complete: "
            f"approved={eval_result['approved']}, "
            f"score={eval_result['score']}"
        )

        return ApprovalAIResponse(**eval_result)

    except Exception as e:
        logger.error(f"AI approval error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error en evaluación de IA: {str(e)}",
        )
