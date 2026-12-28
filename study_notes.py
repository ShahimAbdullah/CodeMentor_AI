def study_notes(messages):
    """Export the current conversation without copying raw retrieval chunks."""
    lines = ["CodeMentor AI | Python study notes"]
    for number, (question, result) in enumerate(messages, 1):
        lines.extend(["", f"Question {number}", question, "", result.answer,
                      "", f"Evidence check: {result.verification}"])
        for index, source in enumerate(result.sources, 1):
            if source.get("cited"):
                lines.append(f"[{index}] {source['source']} — {source['section']}")
    return "\n".join(lines) + "\n"
