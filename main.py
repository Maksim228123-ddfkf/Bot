import asyncio
from datetime import datetime, timedelta
from collections import defaultdict
from typing import Dict, Tuple

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message, BotCommand
from aiogram.enums import ParseMode

# ========== КОНФИГ ==========
BOT_TOKEN = "8706998248:AAG5X-gFYCwZYrc-2yzvVROyBwMw5gAJd-s"
COOLDOWN_HOURS = 1
COOLDOWN_SECONDS = COOLDOWN_HOURS * 3600

users_data: Dict[int, Tuple[datetime, int]] = defaultdict(
    lambda: (datetime.min, 0)
)

# Ранги (звания)
RANKS = [
    (0, "🌬️ Новичок"),
    (10, "💨 Бздун"),
    (20, "🌪️ Ветродуйчик"),
    (30, "❄️ Кондиционер"),
    (40, "💨 Воздухан"),
    (50, "🍃 Ветер"),
    (60, "🌬️ Вьюга"),
    (70, "☃️ Зима"),
    (80, "🌀 Ураган"),
    (100, "🌪️ Торнадо"),
    (150, "💨 Повелитель ветров"),
    (500, "💨 Воздух Гвардейке"),
    (1000, "💨 Сдул Гвардейку нахуй")
]

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


async def set_commands():
    """Устанавливает список команд для отображения при вводе / (только латиница)"""
    commands = [
        BotCommand(command="air", description="💨 Пустить воздух (раз в час)"),
        BotCommand(command="top", description="🏆 Кто сколько нагнал воздухов"),
        BotCommand(command="rating", description="📊 Топ со званиями"),
        BotCommand(command="stats", description="📈 Твоя статистика"),
        BotCommand(command="ranks", description="📜 Таблица всех званий"),
        BotCommand(command="help", description="❓ Справка по командам"),
    ]
    await bot.set_my_commands(commands)


def get_nick(message: Message) -> str:
    user = message.from_user
    return user.full_name or user.username or "Кто-то"


def get_rank(count: int) -> str:
    for threshold, rank in reversed(RANKS):
        if count >= threshold:
            return rank
    return RANKS[0][1]


def format_time_remaining(seconds: int) -> str:
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    if hours > 0:
        return f"{hours} час {minutes} мин" if minutes > 0 else f"{hours} час"
    return f"{minutes} мин"


# Русские команды (алиасы)
@dp.message(Command("воздух"))
@dp.message(Command("air"))
async def handle_air(message: Message):
    user_id = message.from_user.id
    now = datetime.now()
    last_used, count = users_data[user_id]
    
    # Проверяем прошёл ли час
    if now - last_used < timedelta(seconds=COOLDOWN_SECONDS):
        remaining = COOLDOWN_SECONDS - int((now - last_used).total_seconds())
        remaining_str = format_time_remaining(remaining)
        
        current_rank = get_rank(count)
        next_rank = None
        for threshold, rank in RANKS:
            if threshold > count:
                next_rank = (threshold, rank)
                break
        
        reply = f"⏳ {get_nick(message)}, подожди {remaining_str} до следующего раза!\n"
        reply += f"📊 Сейчас у тебя {count} раз, звание: {current_rank}"
        if next_rank:
            need = next_rank[0] - count
            reply += f"\n🎯 До звания {next_rank[1]} осталось {need} воздухов"
        
        await message.reply(reply)
        return
    
    # Засчитываем воздух
    new_count = count + 1
    users_data[user_id] = (now, new_count)
    
    old_rank = get_rank(count)
    new_rank = get_rank(new_count)
    
    reply = f"💨 {get_nick(message)} подул хорошего воздуха в парке!\n"
    reply += f"📊 Всего воздухов: {new_count}\n"
    reply += f"🏅 Звание: {new_rank}"
    
    # Если звание повысилось
    if old_rank != new_rank:
        reply += f"\n\n🎉 ПОЗДРАВЛЯЮ! Повышение до {new_rank}! 🎉"
    
    await message.reply(reply)


@dp.message(Command("топ"))
@dp.message(Command("top"))
async def show_top(message: Message):
    if not users_data:
        await message.answer("🌬️ Пока никто не пускал воздух. Используй /air или /воздух чтобы начать!")
        return
    
    sorted_users = sorted(users_data.items(), key=lambda x: x[1][1], reverse=True)
    text = "💨 **ТОП ВОЗДУХОВ В ЧАТЕ** 💨\n\n"
    
    medals = ["🥇", "🥈", "🥉"]
    for i, (uid, (_, total)) in enumerate(sorted_users[:15], 1):
        try:
            member = await bot.get_chat_member(message.chat.id, uid)
            name = member.user.full_name or member.user.username or f"id{uid}"
        except:
            name = f"id{uid}"
        
        medal = medals[i-1] if i <= 3 else f"{i}."
        
        # Визуализация воздухов
        air_streak = "💨" * min(10, total // 5) if total > 0 else ""
        
        text += f"{medal} {name}\n   🌬️ {total} воздухов {air_streak}\n\n"
    
    await message.answer(text, parse_mode=ParseMode.MARKDOWN)


@dp.message(Command("рейтинг"))
@dp.message(Command("rating"))
async def show_ranking(message: Message):
    if not users_data:
        await message.answer("🌬️ Пока никто не пускал воздух. Используй /air или /воздух чтобы начать!")
        return
    
    sorted_users = sorted(users_data.items(), key=lambda x: x[1][1], reverse=True)
    text = "🏆 **РЕЙТИНГ ВОЗДУХОПУСКАТЕЛЕЙ** 🏆\n\n"
    
    medals = ["🥇", "🥈", "🥉"]
    for i, (uid, (_, total)) in enumerate(sorted_users[:15], 1):
        try:
            member = await bot.get_chat_member(message.chat.id, uid)
            name = member.user.full_name or member.user.username or f"id{uid}"
        except:
            name = f"id{uid}"
        
        medal = medals[i-1] if i <= 3 else f"{i}."
        rank = get_rank(total)
        text += f"{medal} {name}\n   💨 {total} воздухов | {rank}\n\n"
    
    await message.answer(text, parse_mode=ParseMode.MARKDOWN)


@dp.message(Command("статистика"))
@dp.message(Command("stats"))
async def personal_stats(message: Message):
    user_id = message.from_user.id
    _, total = users_data.get(user_id, (None, 0))
    nick = get_nick(message)
    rank = get_rank(total)
    
    # Находим следующий ранг
    next_rank = None
    for threshold, r in RANKS:
        if threshold > total:
            next_rank = (threshold, r)
            break
    
    text = f"📊 **Статистика {nick}**\n\n"
    text += f"💨 Всего воздухов: **{total}**\n"
    text += f"🏅 Текущее звание: **{rank}**\n"
    
    if next_rank:
        need = next_rank[0] - total
        text += f"🎯 До звания **{next_rank[1]}** осталось: **{need}** воздухов\n"
    
    text += f"\n⏱️ Интервал между воздухами: **{COOLDOWN_HOURS} час**"
    
    await message.answer(text, parse_mode=ParseMode.MARKDOWN)


@dp.message(Command("звания"))
@dp.message(Command("ranks"))
async def show_ranks(message: Message):
    text = "📜 **ТАБЛИЦА ЗВАНИЙ** 📜\n\n"
    for threshold, rank in RANKS:
        if threshold == 0:
            text += f"🌱 **0+** — {rank}\n"
        elif threshold == 1000:
            text += f"🔥 **{threshold}+** — {rank} 🔥\n"
        elif threshold == 500:
            text += f"💎 **{threshold}+** — {rank} 💎\n"
        else:
            text += f"💨 **{threshold}+** — {rank}\n"
    
    text += "\n🎯 Используй /air раз в час и повышай звание!"
    await message.answer(text, parse_mode=ParseMode.MARKDOWN)


@dp.message(Command("помощь"))
@dp.message(Command("help"))
async def help_command(message: Message):
    await message.answer(
        "🌬️ **Команды бота:**\n\n"
        "💨 `/air` или `/воздух` — пустить воздух (раз в час)\n"
        "🏆 `/top` или `/топ` — кто сколько нагнал воздухов\n"
        "📊 `/rating` или `/рейтинг` — топ со званиями\n"
        "📈 `/stats` или `/статистика` — твоя статистика\n"
        "📜 `/ranks` или `/звания` — таблица всех званий\n"
        "❓ `/help` или `/помощь` — эта подсказка\n\n"
        "🎯 Чем больше воздухов — тем круче звание!\n"
        "⭐ Особые звания:\n"
        "• 500 воздухов — Воздух Гвардейке\n"
        "• 1000 воздухов — Сдул Гвардейку нахуй",
        parse_mode=ParseMode.MARKDOWN
    )


async def main():
    # Устанавливаем команды для меню (только латиница)
    await set_commands()
    
    print("✅ Бот запущен!")
    print(f"⏱️ Интервал: {COOLDOWN_HOURS} час между воздухами")
    print("📝 Команды (латиница): /air, /top, /rating, /stats, /ranks, /help")
    print("📝 Команды (кириллица): /воздух, /топ, /рейтинг, /статистика, /звания, /помощь")
    print("💡 При вводе / в Telegram появится список команд на английском")
    
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())a
