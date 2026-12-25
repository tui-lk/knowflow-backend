from fastapi.concurrency import run_in_threadpool

from dao.chat_dao import add_message, create_session, get_session, list_messages
from services.ask_service import SYSTEM_PROMPT, ask_chat
from services.token_utils import MAX_QUESTION_TOKENS, estimate_tokens, trim_messages


class SessionNotFoundError(Exception):
    pass


class QuestionTooLongError(Exception):
    pass


async def chat(session_id, question, owner_id):
    if estimate_tokens(question) > MAX_QUESTION_TOKENS:
        raise QuestionTooLongError(len(question))

    if session_id is None:
        session_id = await run_in_threadpool(create_session, owner_id)
    else:
        exists = await run_in_threadpool(get_session, session_id, owner_id)
        if exists is None:
            raise SessionNotFoundError(session_id)

    history = await run_in_threadpool(list_messages, session_id)
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for m in history:
        messages.append({"role": m["role"], "content": m["content"]})
    messages.append({"role": "user", "content": question})

    messages = trim_messages(messages)
    answer = await ask_chat(messages)

    await run_in_threadpool(add_message, session_id, "user", question)
    await run_in_threadpool(add_message, session_id, "assistant", answer)
    return {"session_id": session_id, "answer": answer}
