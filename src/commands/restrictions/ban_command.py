from aiogram import Router
from aiogram.filters import Command
from aiogram.enums import MessageEntityType
from aiogram.types import Message
from aiogram_i18n import I18nContext

from src.utils import utils, filters

router = Router()


@router.message(Command('ban'), filters.AdminFilter())
async def command_ban(message: Message, i18n: I18nContext) -> Message | bool | None:
    if message.reply_to_message:
        if await utils.is_admin(message.reply_to_message.from_user.id, message.chat):
            return await message.reply(
                i18n.get('command-ban-immune_user')
            )

        if message.reply_to_message.sender_chat:
            return await message.chat.ban_sender_chat(
                message.reply_to_message.sender_chat.id
            )

        target_name = utils.NameFormat(message.reply_to_message.from_user)
        await message.chat.ban(
            user_id=message.reply_to_message.from_user.id
        )
        return await message.bot.send_message(
            chat_id=message.chat.id,
            text=i18n.get(
                'command-ban-ban',
                name=target_name.get()
            ),
            reply_to_message_id=message.reply_to_message.message_id
        )

    msg = message.text.split(' ', 2)
    if len(msg) < 2:
        return await message.reply(
            i18n.get('command-ban-need_telegram_id')
        )

    target = msg[1]
    try:
        target_id = int(target) if target.isdigit() else None

        if target_id is None and target.startswith('@'):
            target_offset = message.text.find(target)

            for entity in message.entities or []:
                if (
                    entity.type == MessageEntityType.TEXT_MENTION
                    and entity.offset <= target_offset < entity.offset + entity.length
                ):
                    target_id = entity.user.id
                    break

            if target_id is None:
                try:
                    chat = await message.bot.get_chat(chat_id=target)
                    target_id = chat.id
                except Exception:
                    username = target[1:].casefold()
                    administrators = await message.bot.get_chat_administrators(
                        chat_id=message.chat.id
                    )
                    for administrator in administrators:
                        member_username = administrator.user.username
                        if member_username and member_username.casefold() == username:
                            target_id = administrator.user.id
                            break

        if target_id is None:
            return await message.reply(
                i18n.get('command-ban-need_telegram_id')
            )

        if await utils.is_admin(target_id, message.chat):
            return await message.reply(
                i18n.get('command-ban-immune_user')
            )

        await message.chat.ban(user_id=target_id)
        return await message.answer(
            i18n.get(
                'command-ban-ban_id',
                user=target
            )
        )
    except Exception as e:
        await message.reply(
            i18n.get(
                'common-errors-cant_ban',
                exception=str(e)
            )
        )
