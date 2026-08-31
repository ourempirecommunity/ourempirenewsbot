from __future__ import annotations
from typing import TYPE_CHECKING
from random import shuffle
from re import sub as re_sub
from demoji import replace as demoji_replace
from datetime import datetime

if TYPE_CHECKING:
    from aiogram.types import Message, CallbackQuery
    from aiogram.fsm.context import FSMContext
    from custom_annotations import ChatId

from aiogram import Router, F
from aiogram.types import ReactionTypeEmoji
from aiogram.filters import Command
from aiogram.enums import ChatType
from aiogram.exceptions import TelegramBadRequest, TelegramRetryAfter

from config import (
    bot,
    DEFAULT_TZ,
    HUB_CHAT_ID, HUB_CHAT_USERNAME, PREMIUM_CHAT_ID,
    ADMIN_CHAT_ID, ADMIN_CHAT_APPEALS_THREAD_ID,
    appeals_active
)
from database import db
from custom_types import dw
from . import kb, fsm
from custom_types import Appeal, AppealMessage, Restriction
from custom_annotations import StringError
import exceptions
import custom_logging as logs
import utils

rt = Router(name='handlers-and-callbacks')


@rt.message(Command('start', ignore_case=True))
async def command_start(message: Message) -> None:
    chat = message.chat
    local_commands: list[str] = []

    if chat.type in (ChatType.GROUP, ChatType.SUPERGROUP):
        if chat.id == PREMIUM_CHAT_ID:
            local_commands.append('<code>я олд</code> — Техническая команда. Рекомендуется ввести, если ты состоишь в чате ещё до добавления меня (Нишки).') # message_im_old()
            local_commands.append(f'<code>дай тег</code> — Установить себе особый тег в <a href="https://t.me/{HUB_CHAT_USERNAME}">Хабе</a>.') # message_give_tag()
            local_commands.append(f'<code>убери тег</code> — Убрать себе особый тег в <a href="https://t.me/{HUB_CHAT_USERNAME}">Хабе</a>.') # message_remove_tag()

        if chat.id == ADMIN_CHAT_ID:
            local_commands.append('<code>апелляции</code> — Список всех нерешённых апелляций.')

    elif chat.type == ChatType.PRIVATE:
        local_commands.append('/wiki — Зарегистрироваться на Вики OEшечки.') # command_wiki()
        local_commands.append('/appeal — Подать апелляцию на снятие наказания.') # command_appeal()

    await message.reply(text=(
        '🆔 <b>Глобальные команды:</b>\n'
        '/start — Список всех доступных команд <i>(ты здесь)</i>\n' # command_start() (эта функция)
        '<code>бот</code> — Поставлю реакцию на твоё соо, таким образом сигнализируя о том, что я работаю\n\n' # message_ping()
        '*️⃣ <b>Локальные команды <i>(работают только в этом чате)</i>:</b>\n' +
        '\n'.join(local_commands)
    ))
    # await message.answer(text=(
    #     '<blockquote expandable>'
    #     '⛔ — Непредвиденная ошибка;\n'
    #     '🤔 — Ошибка, с предполагаемой причиной;\n'
    #     '✋ — Отказ выполнять действие.\n'
    #     '<i>Все остальные иконки локальны для каждой команды.</i>\n\n'
    #     'Все ошибки записываются и <a href="https://t.me/vkuskiy">разработчику</a> о них сразу известно.'
    #     '</blockquote>'
    # ))

@rt.message(F.text.casefold() == 'бот')
async def message_ping(message: Message) -> None:
    await message.react([ReactionTypeEmoji(emoji='🫡')])

@rt.callback_query(F.data == 'cancel')
async def callback_cancel(callback: CallbackQuery) -> None:
    await callback.answer()
    await callback.message.delete()
    await callback.message.reply_to_message.delete()


@rt.callback_query(F.data.startswith('tag_'))
async def callback_tag(callback: CallbackQuery) -> None:
    """
    Клавиатуры: :func:`.keyboards.premium_chat_info`
    """
    receiver_user_id: ChatId = int(callback.data.split('_')[-1])

    if callback.from_user.id != receiver_user_id:
        return await callback.answer('Любопытной варваре...')

    await callback.message.answer(
        text=f'🏷️ Для получения тега <b>★Подписчик Бусти</b> в <a href="https://t.me/{HUB_CHAT_USERNAME}">Хабе</a>, пропиши в этом чате команду <code>дай тег</code>.',
        parse_mode=bot.default.parse_mode,
        receiver_user_id=receiver_user_id
    )
    await callback.answer()

@rt.callback_query(F.data.startswith('content_'))
async def callback_content(callback: CallbackQuery) -> None:
    """
    Клавиатуры: :func:`.keyboards.premium_chat_info`
    """
    receiver_user_id: ChatId = int(callback.data.split('_')[-1])

    if callback.from_user.id != receiver_user_id:
        return await callback.answer('Это не твоё!')

    await callback.message.answer(
        text='📰 <b>СК выкладывает новости и контент по мере появления.</b> А пока ничего нет, можешь задавать вопросы, предлагать идеи, скидывать сюда свои <i>элитные</i> сценарии, флаги и тому подобное и получать <i>элитную</i> оценку.',
        parse_mode=bot.default.parse_mode,
        receiver_user_id=receiver_user_id
    )
    await callback.answer()

@rt.callback_query(F.data.startswith('rules_'))
async def callback_rules(callback: CallbackQuery) -> None:
    """
    Клавиатуры: :func:`.keyboards.premium_chat_info`
    """
    receiver_user_id: ChatId = int(callback.data.split('_')[-1])

    if callback.from_user.id != receiver_user_id:
        return await callback.answer('А ну не трош')

    await callback.message.answer(
        text=(
            '🛑 <b>Причины, по которым тебя могут кикнуть из этого чата:</b>\n'
            '1. Этого хочет большинство\n'
            '2. Ты слишком засираешь чат или кидаешь жесть\n'
            '3. <i>Вроде</i> всё. Кайфуем!!!!!'
        ),
        parse_mode=bot.default.parse_mode,
        receiver_user_id=receiver_user_id
    )
    await callback.answer()


@rt.message(F.chat.id == PREMIUM_CHAT_ID, F.text.casefold() == 'я олд')
async def message_im_old(message: Message) -> None:
    user = message.from_user
    await db.users_create_update(user)
    await message.reply('<b>Отлично!</b> Спасибо что отметился')

@rt.message(F.chat.id == PREMIUM_CHAT_ID, F.text.casefold() == 'дай тег')
async def message_give_tag(message: Message) -> None:
    user = message.from_user
    await db.boosty_create_read(user)

    try:
        await bot.set_chat_member_tag(
            HUB_CHAT_ID,
            user.id,
            '★Подписчик Бусти'
        )
    except TelegramBadRequest as e:
        await message.reply(f'🤔 <b>Ошибка Телеграма.</b> Может ты не состоишь в <a href="https://t.me/{HUB_CHAT_USERNAME}">Хабе</a>?')
        logs.record(f'bot/handlers_and_callbacks.py: message_give_tag(): {e}')
        return

    await message.reply('<b>Проверяй</b> 😎\n\n<i>P.S. Если захочешь убрать - пропиши <code>убери тег</code></i>')

@rt.message(F.chat.id == PREMIUM_CHAT_ID, F.text.casefold() == 'убери тег')
async def message_remove_tag(message: Message) -> None:
    user = message.from_user
    await db.boosty_create_read(user)

    try:
        await bot.set_chat_member_tag(
            HUB_CHAT_ID,
            user.id
        )
    except TelegramBadRequest as e:
        await message.reply(f'🤔 <b>Ошибка Телеграма.</b> Может ты и так не состоишь в <a href="https://t.me/{HUB_CHAT_USERNAME}">Хабе</a>?')
        logs.record(f'bot/handlers_and_callbacks.py: message_remove_tag(): {e}')
        return

    await message.reply('<b>Убрала :з</b>\n\n<i>P.S. Если захочешь вернуть - пропиши <code>дай тег</code></i>')


@rt.message(F.chat.type == ChatType.PRIVATE, Command('wiki', ignore_case=True))
async def command_wiki(message: Message) -> None:
    user = message.from_user
    if not await db.users_create_update(user):
        await message.reply(f'⛔ <b>Непредвиденная ошибка.</b>')
        logs.record('bot/handlers_and_callbacks.py: command_wiki(): Сработало условие "if not user"', prefix='unexpected')
        return

    try:
        await dw.get_user(str(user.id))
    except exceptions.dokuwiki.DokuWikiUserNotFound:
        return await message.reply(
            text=(
                '🗃️ <b>Ты хочешь зарегистрироваться на Вики OEшечки?</b>\n'
                'Это позволит тебе создавать новые и редактировать существующие статьи.'
            ),
            reply_markup=kb.wiki_register(user.id)
        )

    return await message.reply(text=(
        '👤 <b>Ты уже зарегистрирован на Вики OEшечки <i>(молодец)</i></b>\n'
        'Скоро здесь ещё появиться возможность взаимодействовать с Вики прямо через Телеграм <i>(через меня)</i>.'
    ))

@rt.callback_query(F.data.startswith('wiki_reg_'))
async def callback_wiki_reg(callback: CallbackQuery) -> None:
    user = await db.users_read(int(callback.data.split('_')[-1]))
    if user is None:
        await callback.message.edit_text(f'⛔ <b>Непредвиденная ошибка.</b>')
        logs.record('bot/handlers_and_callbacks.py: callback_wiki(): Сработало условие "if user is None"', prefix='unexpected')
        await callback.answer()
        return

    def shuffle_string(string: str) -> str:
        """Для генерации пароля"""
        chars = list(string)
        shuffle(chars)
        return ''.join(chars)

    login: str = str(user.id)
    shuffled_full_name = shuffle_string(user.full_name)
    shuffled_id = shuffle_string(user.username or str(user.id))
    shuffled_language_code = shuffle_string(user.language_code or 'ru')
    password = shuffle_string(shuffled_full_name + shuffled_id + shuffled_language_code)
    password = re_sub('\s+', '', re_sub(r'<.*?>', '', demoji_replace(password)))
    name = user.full_name

    result = await dw.register_user(
        login=login,
        password=password,
        name=name
    )

    # Вывод
    if not result:
        await callback.message.edit_text(f'⛔ <b>Непредвиденная ошибка.</b>')
        logs.record('bot/handlers_and_callbacks.py: callback_wiki(): Сработало условие "if not result"', prefix='unexpected')
        await callback.answer()
        return

    await callback.message.edit_text(text=(
         '🔰 <b>Успешно!</b>\n'
        f'Логин: <code>{login}</code>\n'
        f'Пароль: <code>{password}</code>\n'
         '<i>Пароль можно поменять в настройках профиля.</i>\n\n'
         '<b>Куда вводить</b>\n'
         'С компьютера - сверху кнопка «Войти».\n'
         'С телефона - сверху кнопка «Инструменты». Она откроет всплывающее меню, где нужно выбрать опцию «Войти».\n\n'
         '⭐ <b>Введи команду /wiki снова, для новых опций</b>'
    ))
    await callback.answer()


'''
Апелляции. Структура

* user - пользователь, подающий апелляцию;
* admin - администратор, разбирающий апелляцию.

Пользователь вводит команду /appeal (:func:`command_appeal`).
Она проверяет, есть ли у пользователя активная апелляция и нет ли отстранения от подачи апелляций.

Все коллбэки апелляций ловит функция callback_appeal(). Она разделяет :code:`callback.data` нпо нижним подчёркиваниям (_) и
смотрит на второй аргумент (if-elif), возвращая вызов нужной функции.

Если все проверки command_appeal() пройдены, то бот
отправляет сообщение с предупреждением о ложном вводе и
прикрепляет к этому сообщению клавиатуру подтверждения подачи апелляции (:data:`kb.appeal_send`).

Если пользователь подтвердил подачу апелляции, то вызывается функция appeal_send, которая
устаналивает FSM на :data:`fsm.Appeal.user_message` и в данные (data) контекста добавляется параметр :code:`first_message = True`,
сигнализирующий о том, что это первое сообщение в этой апелляции.

:func:`message_appeal_user` подхватывает все сообщения пользователя в рамках этой апелляции.
Если это первое сообщение в переписке (:code:`first_message = True`), то возвращается вызов функции :func:`appeal_first_message`,
которая непосредственно создаёт объект апелляции и
отправляет сообщение в чат администрации с клавиатурой :func:`kb.appeal_new_admin`, а также уведомляет пользователя об ожидании, пока кто-нибудь её примет.


'''

@rt.message(F.chat.id == ADMIN_CHAT_ID, F.text.casefold() == 'апелляции')
async def message_appeals(message: Message) -> None:
    text: list[str] = []

    for appeal in appeals_active.values():
        text.append(f'<a href="{utils.msglnk(appeal.admin_chat_message)}">От {appeal.user.full_name}</a> — {utils.parse_date(appeal.date_create, 'd.MM', tzinfo=None)}')

    if not text:
        text.append('✅ <b>Нет активных апелляций.</b> Так держать!')
    else:
        text.append('nℹ️ <b>Напоминание:</b> в апелляции модератор всегда остаётся анонимным.')

    await message.reply('\n'.join(text))

@rt.message(F.chat.type == ChatType.PRIVATE, Command('appeal', ignore_case=True))
async def command_appeal(message: Message) -> None:
    if not await db.users_create_update(message.from_user):
        await message.reply(f'⛔ <b>Непредвиденная ошибка.</b>')
        logs.record('bot/handlers_and_callbacks.py: command_appeal(): Сработало условие "if not user"', prefix='unexpected')
        return

    user_id: ChatId = message.from_user.id
    if isinstance(utils.get_appeal(user_id), Appeal):
        return await message.reply('✋ <b>Отказ.</b> У тебя уже есть активная апелляция.')
    restriction = await utils.get_appeal_timeout(user_id)
    if restriction:
        return await message.reply(f'✋ <b>Отказ.</b> У тебя отстранение на подачу апелляций на <b>{utils.parse_date(restriction.date_until, as_timedeta=True)}</b>.')

    await message.reply(
        text=(
            '🆘 <b>Предупреждаю!</b>\n'
            'Апелляция нужна только для обжалования наказания.\n'
            'При ложном вводе, тебе выдадут это самое наказание, которое обжаловать уже будет нельзя.'
        ),
        reply_markup=kb.appeal_send
    )

@rt.callback_query(F.data.startswith('appeal_'))
async def callback_appeal(callback: CallbackQuery, state: FSMContext) -> None:
    kind: str = callback.data.split('_')[1]

    if kind == 'send':
        return await appeal_send(callback, state)
    elif kind == 'new':
        return await appeal_new(callback, state)
    elif kind == 'adm':
        return await appeal_adm(callback, state)
    elif kind == 'pg':
        return await appeal_pg(callback)
    elif kind == 'react':
        return await callback.answer('В разработке', show_alert=True)

async def appeal_send(callback: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(fsm.Appeal.user_message)
    await state.update_data(first_message=True)
    await callback.message.edit_text(
        text=(
            '🆘 <b>Новая апелляция</b>\n'
            'Все твои следующие сообщения будут пересылаться в админ чат, и наоборот.\n\n'
            'Сейчас тебе нужно написать первое сообщение. '
            'Советую начать его назвав своё наказание и отношение к нему, '
            'например почему считаешь его несправедливым, или сослаться на то, что оно действует уже очень долго.\n\n'
            'Изменять отправленные сообщения нельзя.\n'
            'Прикреплять картинки <i>пока что</i> нельзя.'
        )
    )

async def appeal_first_message(message: Message, state: FSMContext) -> None:
    user = message.from_user
    first_message_text: str = utils.nohtml(message.text)

    admin_chat_message = await bot.send_message(
        chat_id=ADMIN_CHAT_ID,
        message_thread_id=ADMIN_CHAT_APPEALS_THREAD_ID,
        text=(
            f'🆘 Загрузка апелляции от <b>{user.mention_html()}</b>\n'
            f'<blockquote>{first_message_text}</blockquote>\n\n'
             '‼️ Обычно это занимает не более пары секунд. Иначе произошла ошибка'
        )
    )

    first_message = AppealMessage(0, first_message_text, datetime.now(DEFAULT_TZ))
    new_appeal = Appeal(
        user=user,
        admin_chat_message=admin_chat_message,
        date_create=message.date
    )
    new_appeal.user_messages.append(first_message)

    appeals_active[user.id] = new_appeal
    await state.update_data(first_message=False)

    await admin_chat_message.edit_text(
        text=new_appeal.text,
        reply_markup=new_appeal.reply_markup
    )
    await message.answer('⏳ <b>Апелляция отправлена.</b> Ждём пока её примут <i>(обычно это происходит почти сразу)</i>.')
    await message.answer('Ты можешь продолжить писать сообщения, админам видна вся история.')

async def appeal_new(callback: CallbackQuery, state: FSMContext) -> None:
    callback_data, user_id = utils.get_callback_data(callback)
    kind: str = callback_data[2]
    text_user: str = ''
    admin = callback.from_user

    if not await db.users_create_update(admin):
        await callback.answer(f'⛔ <b>Непредвиденная ошибка.</b>', show_alert=True)
        logs.record('bot/handlers_and_callbacks.py: appeal_new(): Сработало условие "if not admin"', prefix='unexpected')
        return

    appeal = utils.get_appeal(user_id, check_admin=True)
    if isinstance(appeal, StringError):
        # Апелляция уже не существует
        await callback.answer(appeal)
        return await callback.message.delete()

    if kind == 'take':
        await state.set_state(fsm.Appeal.admin_message)
        await state.update_data(user_id=user_id)
        appeal.admin = admin
        text_user = '💬 <b>Твою апелляцию приняли.</b> Переписка между тобой и принявшим модератором начата.'

    elif kind == 'deny':
        appeals_active.pop(user_id)
        text_user = '🚫 <b>Твою апелляцию отклонили.</b> Подать повторную можно в любой момент, но рекомендуется подождать хотябы сутки. Спам апелляциями наказуем.'

    elif kind == 'timeout':
        await state.set_state(fsm.Appeal.admin_set_timeout)
        await state.update_data(user_id=user_id)
        await callback.answer()
        return await callback.message.edit_text(text=(
            '👟 <b>Введи в следующем сообщении время,'
            'на которое нужно отстранить этого пользователя, и причину.</b>\n\n'
            'Например:\n'
            '<pre>12 часов Спам апелляциями</pre>\n'
            '<pre>Навсегда неадекватная переписка</pre>\n'
            '<i>Напиши нормальную причину! Апеллянт увидит её.</i>\n\n'
            'Не рекомендую вводить слишком большой срок, типа больше пары дней.'
        ))

    await callback.message.edit_text(
        text=appeal.text,
        reply_markup=appeal.reply_markup
    )
    await bot.send_message(
        chat_id=user_id,
        text=text_user
    )

async def appeal_adm(callback: CallbackQuery, state: FSMContext) -> None:
    callback_data, user_id = utils.get_callback_data(callback)
    kind: str = callback_data[2]
    text_user: str = ''
    text_appeal_result: list[str, str] = ()

    appeal = utils.get_appeal(user_id, check_admin=True, from_user_id=callback.from_user.id)
    if isinstance(appeal, StringError):
        # Апелляция уже не существует
        return await callback.answer(appeal)

    await state.clear()
    appeals_active.pop(user_id)

    if kind == 'forgive':
        text_user = '✅ <b>Тебе согласились снять наказание.</b> Поздравляю!'
        text_appeal_result = '✅ Прощение'
    elif kind == 'reject':
        text_user = '🚫 <b>Твою апелляцию отклонили.</b> Подать повторную можно в любой момент, но рекомендуется подождать хотябы сутки. Спам апелляциями наказуем.'
        text_appeal_result = '🚫 Отказ'

    await callback.message.edit_text(
        text=(
             '🆘 <b>Решённая апелляция</b>\n'
            f'👤 От {appeal.user.mention_html()}\n'
            f'🆔 <code>@{appeal.user.id}</code>\n\n'
            f'🛡️ Разбирал {appeal.admin.mention_html()}\n'
            f'{text_appeal_result}\n\n'
            f'⌛ Продлилась <b>{utils.parse_date(appeal.date_create, 'H', as_timedeta=True)}</b>\n'
            f'💬 <b>{len(appeal.user_messages)}</b> сообщений от апеллянта, <b>{appeal.admin_messages_count}</b> от модератора'
        )
    )
    await bot.send_message(
        chat_id=user_id,
        text=text_user
    )
    await callback.answer()

async def appeal_pg(callback: CallbackQuery) -> None:
    callback_data, user_id = utils.get_callback_data(callback)
    kind: str = callback_data[2]

    appeal = utils.get_appeal(user_id, check_admin=True, from_user_id=callback.from_user.id)
    if isinstance(appeal, StringError):
        # Апелляция уже не существует
        return await callback.answer(appeal)

    if len(appeal.user_messages) == 1:
        return await callback.answer('Это единственное сообщение')

    new_current_page: int = appeal.current_page

    if kind == 'next':
        new_current_page += 1
    elif kind == 'prev':
        if new_current_page == -1:
            new_current_page = len(appeal.user_messages) - 1
        new_current_page -= 1

    if new_current_page > len(appeal.user_messages) - 1:
        new_current_page = 0
    elif new_current_page == len(appeal.user_messages) - 1:
        new_current_page = -1

    appeal.current_page = new_current_page

    try:
        await callback.message.edit_text(
            text=appeal.text,
            reply_markup=appeal.reply_markup
        )
    except TelegramRetryAfter as e:
        cooldown = utils.get_retryafter_cooldown(e)
        await callback.answer(f'✋ Помедленнее! Телеграм аж выдал мне ограничение на {cooldown}.', show_alert=True)

@rt.message(fsm.Appeal.user_message, F.chat.type == ChatType.PRIVATE)
async def message_appeal_user(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    user_id = message.from_user.id

    if data.get('first_message', False):
        return await appeal_first_message(message, state)
    appeal = utils.get_appeal(user_id)
    if isinstance(appeal, StringError):
        # Апелляция уже не существует
        return await state.clear()

    new_appeal_message = AppealMessage(len(appeal.user_messages), utils.nohtml(message.text), datetime.now(DEFAULT_TZ))
    appeal.user_messages.append(new_appeal_message)

    try:
        await appeal.admin_chat_message.edit_text(
            text=appeal.text,
            reply_markup=appeal.reply_markup
        )
    except TelegramRetryAfter as e:
        cooldown = utils.get_retryafter_cooldown(e)
        await message.reply(text=(
            f'✋ <b>Ты настолько часто отправляешь сообщения</b>, что аж сам Телеграм дал мне ограничение! Попробуй снова через <b>{cooldown}</b>.\n'
             'Я запомнила это сообщение, но модератор его пока-что не увидит. А ещё я ему уже сообщила об этом.\nЛучше ничего не пиши, пока не пройдёт задержка.'
        ))
        await appeal.admin_chat_message.reply(f'Он настолько часто отправлял сообщения, что сам Телеграм выдал мне ограничение на <b>{cooldown}</b>')

@rt.message(fsm.Appeal.admin_message, F.chat.id == ADMIN_CHAT_ID)
async def message_appeal_admin(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    user_id: ChatId = data['user_id']

    appeal = utils.get_appeal(user_id)
    if isinstance(appeal, StringError):
        # Апелляция уже не существует
        return await state.clear()

    if ADMIN_CHAT_APPEALS_THREAD_ID and (message.message_thread_id is None or message.message_thread_id != ADMIN_CHAT_APPEALS_THREAD_ID):
        return
    if message.reply_to_message is None or message.reply_to_message.message_id != appeal.admin_chat_message.message_id:
        return

    appeals_active[user_id].admin_messages_count += 1

    await bot.send_message(
        chat_id=user_id,
        text=(
             '💬 <b>Сообщение от модератора:</b>\n'
            f'<blockquote>{utils.nohtml(message.text)}</blockquote>'
        ),
        reply_markup=kb.appeal_reaction(user_id)
    )

@rt.message(fsm.Appeal.admin_set_timeout, F.chat.id == ADMIN_CHAT_ID)
async def appeal_timeout(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    user_id: ChatId = data['user_id']
    admin = message.from_user
    text: str = '👟 Тебе выдали отстранение на подачу апелляций '
    reason: str = 'Неизвестно'
    timeout: datetime | None = None

    appeal = utils.get_appeal(user_id)
    if isinstance(appeal, StringError):
        # Апелляция уже не существует
        await message.reply(appeal)
        return await state.clear()

    if message.text.casefold().startswith('навсегда '):
        message_text = message.text.split(' ', maxsplit=1)
        reason = message_text[1]
        text += f'<b>навсегда</b> по причине:\n<blockquote>{reason}</blockquote>\n\nТеперь твой единственный оставшийся вариант - написать на почту support@ourempire.pro'

    else:
        message_text = message.text.split(' ', maxsplit=2)
        if len(message_text) != 3:
            return await message.reply(text=(
                '✋ <b>Ты неправильно ввёл.</b> Примеры:\n'
                '<pre>12 часов Спам апелляциями</pre>\n'
                '<pre>Навсегда неадекватная переписка</pre>\n\n'
                '<b>Попробуй снова.</b>'
            ))

        reason = message_text[-1]
        timeout = utils.parse_time((message_text[0], message_text[1]))
        if isinstance(timeout, StringError):
            return await message.reply('✋ <b>Время указано неправильно.</b> ' + timeout + '. <b>Попробуй снова.</b>')
        text += f'на <b>{utils.parse_date(timeout, as_timedeta=True)}</b> по причине:\n<blockquote>{reason}</blockquote>'


    restriction = await db.restrictions_create(
        user=appeal.user,
        admin=admin,
        reason=reason,
        date_until=timeout
    )
    if restriction is None:
        await state.clear()
        await message.reply(f'⛔ <b>Непредвиденная ошибка.</b>')
        logs.record('bot/handlers_and_callbacks.py: appeal_timeout(): Сработало условие "if restriction is None"', prefix='unexpected')
        return

    await state.clear()
    appeals_active.pop(user_id)

    await message.reply('👟 <b>Успешно</b>')
    await bot.send_message(
        chat_id=user_id,
        text=text
    )
