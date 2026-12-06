from dao.chat_dao import add_message, create_session, get_session, list_messages
from services.ask_service import SYSTEM_PROMPT, ask_chat

class SessionNotFoundError(Exception):
    pass


def chat(session_id, question):
    if session_id is None:
        session_id = create_session()
    elif get_session(session_id) is None:
        raise SessionNotFoundError(session_id)

    history = list_messages(session_id)
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for m in history:
        messages.append({"role": m["role"], "content": m["content"]})
    messages.append({"role": "user", "content": question})

    answer = ask_chat(messages)

    add_message(session_id, "user", question)
    add_message(session_id, "assistant", answer)
    return {"session_id": session_id, "answer": answer}