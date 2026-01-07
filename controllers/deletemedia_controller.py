import config
from views.message_view import send_text
from services.media_cleanup_service import delete_random_media_for_model
from services.model_service import resolve_model_name, find_model_matches


async def deletemedia_command(update, context):
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id

    # Permission check
    if user_id not in config.AUTHORIZED_USERS:
        await send_text(
            context.bot,
            chat_id,
            "❌ You are not authorized to use this command."
        )
        return

    if not context.args:
        await send_text(
            context.bot,
            chat_id,
            "Usage: /deletemedia <model> [count]"
        )
        return

    # Parse args
    *name_parts, maybe_count = context.args
    count = 1

    if maybe_count.isdigit():
        count = max(1, int(maybe_count))
        model_input = " ".join(name_parts)
    else:
        model_input = " ".join(context.args)

    model_name = resolve_model_name(model_input)

    if not model_name:
        matches = find_model_matches(model_input)
        if len(matches) > 1:
            await send_text(
                context.bot,
                chat_id,
                "❌ Multiple matches: " + ", ".join(matches[:8])
            )
            return

        await send_text(
            context.bot,
            chat_id,
            f"❌ Model not found: {model_input}"
        )
        return

    deleted = delete_random_media_for_model(model_name, count)

    if deleted == 0:
        await send_text(
            context.bot,
            chat_id,
            f"ℹ️ No media found to delete for {model_name}."
        )
        return

    await send_text(
        context.bot,
        chat_id,
        f"🗑️ Deleted {deleted} media item(s) from {model_name}."
    )
