"""What the co-pilot needs from any language model: one question in, one JSON object out that follows a schema."""
class ModelError(Exception):
    """The language model could not answer. The co-pilot then uses its own simple rules and ready sentences."""
class Provider:
    name='none'
    def ask(s,system,user,schema,name,max_tokens=1500):raise NotImplementedError
