from fastapi import APIRouter
from pydantic import BaseModel
from utils.ticket_lookup import lookup_ticket
from utils.account_lookup import lookup_account
from knowledge_base import classify_query, query_rag, retriever, rag_model

router = APIRouter()

class QueryRequest(BaseModel):
    query: str

@router.post("/lookup")
async def handle_lookup(request: QueryRequest):

    query = request.query
    query_type = classify_query(query)

    if query_type == "TICKET_LOOKUP":

        ticket = lookup_ticket(query)

        if ticket:
            return {
                "ticket_id": ticket["ticket_id"],
                "subject": ticket["subject"],
                "assigned_to": ticket["assigned_to"],
                "status": ticket["status"]
            }
        else:
            return {"error": "Ticket not found"}

    elif query_type == "ACCOUNT_LOOKUP":

        account = lookup_account(query)

        if account:
            return {
                "account_name": account["name"],
                "plan": account["plan"],
                "renewal_date": account["renewal_date"],
                "health_score": account["health_score"]
            }
        else:
            return {"error": "Account not found"}

    elif query_type == "KNOWLEDGE_BASE":

        rag_response = query_rag(retriever, rag_model, query)

        return {
            "status": rag_response["status"],
            "answer": rag_response["response"]
        }

    elif query_type == "AMBIGUOUS":
        return {"message": "Your query is ambiguous. Could you clarify?"}

    elif query_type == "UNSUPPORTED":
        return {"message": "This information is not available in our sources."}