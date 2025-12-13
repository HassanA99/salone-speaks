from langgraph.graph import MessagesState


class AICompanionState(MessagesState):
    """State class for the Salone Speaks workflow.

    Extends MessagesState to track conversation history and maintains the last message received.

    Attributes:
        last_message (AnyMessage): The most recent message in the conversation, can be any valid
            LangChain message type (HumanMessage, AIMessage, etc.)
        workflow (str): The current workflow the AI is in. Can be "conversation" or "audio".
        audio_buffer (bytes): The audio buffer to be used for speech-to-text conversion.
        current_activity (str): The current operational mode of Wurie.
        memory_context (str): The context of the civic memories to be injected.
    """

    summary: str
    workflow: str
    audio_buffer: bytes
    current_activity: str
    memory_context: str
    image_path: str
    current_activity: str
    apply_activity: bool
    memory_context: str
