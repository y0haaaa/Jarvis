class AssistantContext:

    def __init__(self):

        self.pending_intent = None
        self.waiting_entity = None

    def wait_for(self, intent_name, entity_name):

        self.pending_intent = intent_name
        self.waiting_entity = entity_name

    def clear_pending(self):

        self.pending_intent = None
        self.waiting_entity = None