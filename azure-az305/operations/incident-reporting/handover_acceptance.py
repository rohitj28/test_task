"""AI-assisted synthetic reference, Python 3.11+, offline."""
def assess(packet):
    """Evaluate explicit transfer acknowledgement; never close an incident."""
    required = ("outgoing", "incoming", "incident", "acknowledged_incident")
    if any(not isinstance(packet.get(k), str) or not packet[k].strip() for k in required):
        raise ValueError("missing transfer identity")
    gaps = []
    if packet["outgoing"].strip().casefold() == packet["incoming"].strip().casefold():
        gaps.append("independent_receiver_required")
    if packet["incident"] != packet["acknowledged_incident"]:
        gaps.append("incident_mismatch")
    for key in ("brief_received", "actions_accepted", "next_update_accepted"):
        if packet.get(key) is not True:
            gaps.append(key)
    return {"eligible_for_transfer_review": not gaps, "gaps": gaps,
            "closure_authorized": False, "human_review_required": True}
