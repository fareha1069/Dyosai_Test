import json

def load_tickets():
    with open("json_data/tickets.json", "r") as file:
        return json.load(file)["tickets"]

def lookup_ticket(query):
    tickets = load_tickets()
    if "T-" in query:
        # Extract ticket ID (e.g., "T-2003")
        ticket_id = query.split("T-")[1].split()[0]
        for ticket in tickets:
            if ticket["ticket_id"] == f"T-{ticket_id}":
                return ticket
    return None
