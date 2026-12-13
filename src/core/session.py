
class Session:
    """Store conversation context during the current session."""

    def __init__(self):
        self.last_topic = None
        self.history = []

    def update(self, topic: str, question: str):
        self.last_topic = topic

        self.history.append({
            "topic": topic,
            "question": question,
        })

    def get_last_topic(self):
        return self.last_topic
