import abc

class BaseConnector(abc.ABC):
    """Abstract base class for all LLM connectors."""

    @abc.abstractmethod
    def execute(self, prompt: str) -> str:
        """Executes the prompt against the LLM and returns the response."""
        pass
