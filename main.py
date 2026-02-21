from fields import *
from gspread_classes import *

  
@dp.callback_query(lambda c: c.data == "zvukari")
async def zvukari_handler(callback_query: types.CallbackQuery) -> None:
    msg = callback_query.message
    if msg is None:
        await callback_query.answer()
        return
    buttons = get_cell_full_info(worksheet, "J4")["list_of_users"]
    keyboard_buttons = [InlineKeyboardButton(text=btn, callback_data=f"zvukari_{i}") for i, btn in enumerate(buttons)]
    rows = [keyboard_buttons[i:i+4] for i in range(0, len(keyboard_buttons), 4)]
    rows.append([InlineKeyboardButton(text="Назад", callback_data="back")])
    keyboard = InlineKeyboardMarkup(inline_keyboard=rows)
    await bot.edit_message_text("Выбери себя в списке ниже, чтобы я тебя запомнил", chat_id=msg.chat.id, message_id=msg.message_id, reply_markup=keyboard)
    await callback_query.answer()

@dp.callback_query(lambda c: c.data == "ne_zvukari")
async def ne_zvukari_handler(callback_query: types.CallbackQuery) -> None:
    msg = callback_query.message
    if msg is None:
        await callback_query.answer()
        return
    buttons = get_cell_full_info(worksheet, "N4")["list_of_users"]
    keyboard_buttons = [InlineKeyboardButton(text=btn, callback_data=f"ne_zvukari_{i}") for i, btn in enumerate(buttons)]
    rows = [keyboard_buttons[i:i+4] for i in range(0, len(keyboard_buttons), 4)]
    rows.append([InlineKeyboardButton(text="Назад", callback_data="back")])
    keyboard = InlineKeyboardMarkup(inline_keyboard=rows)
    await bot.edit_message_text("Выбери себя в списке ниже, чтобы я тебя запомнил", chat_id=msg.chat.id, message_id=msg.message_id, reply_markup=keyboard)
    await callback_query.answer()

@dp.callback_query(lambda c: c.data and c.data.startswith("zvukari_"))
async def zvukari_chosen(callback_query: types.CallbackQuery) -> None:
    msg = callback_query.message
    if msg is None:
        await callback_query.answer()
        return
    try:
        idx = int(str(callback_query.data).split("_")[2])
    except Exception:
        await callback_query.answer("Не удалось распознать выбор", show_alert=True)
        return
    buttons = get_cell_full_info(worksheet, "J4")["list_of_users"]
    chosen = buttons[idx] if 0 <= idx < len(buttons) else "Unknown"
    
    if callback_query.from_user.username in [u["username"] for u in users]:
        for u in users:
            if u["username"] == callback_query.from_user.username:
                u["alias"] = chosen
                u["command"] = "zvukari"
                break
    else:
        users.append({
            "username": callback_query.from_user.username,
            "tg-Id": callback_query.from_user.id,
            "alias": chosen,
            "command": "zvukari"
        })
    
    # Здесь можно сохранить выбор в таблице или обработать иначе
    await bot.edit_message_text(f"Вы выбрали (звукари): {chosen}", chat_id=msg.chat.id, message_id=msg.message_id)
    await callback_query.answer()

@dp.callback_query(lambda c: c.data and c.data.startswith("ne_zvukari_"))
async def ne_zvukari_chosen(callback_query: types.CallbackQuery) -> None:
    msg = callback_query.message
    if msg is None:
        await callback_query.answer()
        return
    try:
        idx = int(str(callback_query.data).split("_")[2])
    except Exception:
        await callback_query.answer("Не удалось распознать выбор", show_alert=True)
        return
    buttons = get_cell_full_info(worksheet, "N4")["list_of_users"]
    chosen = buttons[idx] if 0 <= idx < len(buttons) else "Unknown"
    
    if callback_query.from_user.username in [u["username"] for u in users]:
        for u in users:
            if u["username"] == callback_query.from_user.username:
                u["alias"] = chosen
                u["command"] = "ne_zvukari"
                break
    else:
     users.append({
        "username": callback_query.from_user.username,
        "tg-Id": callback_query.from_user.id,
        "alias": chosen,
        "command": "ne_zvukari"
    })
    
    # Здесь можно сохранить выбор в таблице или обработать иначе
    await bot.edit_message_text(f"Вы выбрали (не звукари): {chosen}", chat_id=msg.chat.id, message_id=msg.message_id)
    await callback_query.answer()

@dp.callback_query(lambda c: c.data == "back")
async def back_handler(callback_query: types.CallbackQuery) -> None:
    msg = callback_query.message
    if msg is None:
        await callback_query.answer()
        return
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Звукари", callback_data="zvukari")],
        [InlineKeyboardButton(text="не звукари", callback_data="ne_zvukari")]
    ])
    await bot.edit_message_text("Выбери себя в списке ниже, чтобы я тебя запомнил", chat_id=msg.chat.id, message_id=msg.message_id, reply_markup=keyboard)
    await callback_query.answer()


@dp.message(CommandStart())
async def start_command_handler(message: types.Message, state: FSMContext) -> None:
    keyboard = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="Звукари", callback_data="zvukari")],[InlineKeyboardButton(text="не звукари", callback_data="ne_zvukari")]])
    if message.from_user.username in [u["username"] for u in users]:
        await message.answer("Приветствую тебя снова! Я уже знаю, кто ты по списку. Если вдруг была ошибка в выборе, нажми на кнопку ниже", reply_markup=keyboard)
    else:
        await message.answer("Выбери себя в списке ниже, чтобы я тебя запомнил. Если ты ошибёшься, напши /start снова", reply_markup=keyboard)

async def on_startup() -> None:
    await bot.set_webhook(url=f"{BASE_URL}{WEBHOOK_PATH}",allowed_updates=["message", "chat_member"])#, certificate=FSInputFile(SSL_CERT_PATH))
    
async def on_shutdown() -> None:
    # await bot.delete_webhook(drop_pending_updates=True)
    # await bot.session.close()
    with open("users.json", "w") as f:
        json.dump(users, f, indent=4, ensure_ascii=False)

def main() -> None:
        # dp.include_router(router)
    # dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)
    
    asyncio.run(dp.start_polling(bot))

    # app = web.Application()

    # webhook_requests_handler = SimpleRequestHandler(
    #     dispatcher=dp,
    #     bot=bot
    # )
    # webhook_requests_handler.register(app, path=WEBHOOK_PATH)
    # setup_application(app, dp, bot=bot)

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', stream=sys.stdout)
    pprint.pprint(get_weekdays_in_month(worksheet.split(" ")[0], int(worksheet.split(" ")[1]), [0, 1, 5]))
    # main()

# async def scheduled_message_sender() -> None:
#     while True:
#         try:
#             now = datetime.now().time()
#             if now.hour == 9 and now.minute == 0:  # Send at 9:00 AM
#                 for user in users:
#                     try:
#                         await bot.send_message(
#                             chat_id=user.get("tg_id"),
#                             text=f"Привет, {user.get('alias')}! Это твое напоминание."
#                         )
#                     except Exception as e:
#                         logging.error(f"Failed to send message to {user.get('username')}: {e}")
#                 await asyncio.sleep(60)
#             else:
#                 await asyncio.sleep(30)
#         except Exception as e:
#             logging.error(f"Scheduled sender error: {e}")
#             await asyncio.sleep(30)

# asyncio.create_task(scheduled_message_sender())