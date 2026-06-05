import discord
from discord.ext import commands
import asyncio
import os
import logging
from dotenv import load_dotenv
from replit_keep_alive import keep_alive

# Настройка логирования
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger(__name__)

# Загружаем переменные окружения
load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")
VOICE_CHANNEL_ID = int(os.getenv("VOICE_CHANNEL_ID", "1250472096237093045"))

# Прямые ссылки на Google Drive для стриминга
songs = [
    "https://drive.google.com/uc?export=download&id=1tEswL9oerw-P28O3dTdRmxSvySG8bLkT",
    "https://drive.google.com/uc?export=download&id=15NBkGMWkXdp2hS3cXjPzVsNc7WQ87BLC",
    "https://drive.google.com/uc?export=download&id=1Hb2FgPljD740W1UcQmcJLNruzLNZkxN7",
    "https://drive.google.com/uc?export=download&id=1stwwXv-BEvXZOdAN8t7jhH5Jw1PR_6TN",
    "https://drive.google.com/uc?export=download&id=1soWHTzuPOjr8pRH1iI-EdDSj-N_1kSVt",
    "https://drive.google.com/uc?export=download&id=1_F8f-0nFqtroEXhluONwijtH2KjIavAe",
    "https://drive.google.com/uc?export=download&id=14uawDoI1CjQG9WJCuPuFRoNvB2Krk1kp",
    "https://drive.google.com/uc?export=download&id=1QgH2-TH15Yyr9zFmoNfmtnFsA1lO5qLV",
    "https://drive.google.com/uc?export=download&id=138XXBl06RfD62uPLG59YjZ-I3tKl4WYK",
    "https://drive.google.com/uc?export=download&id=1-Yp4bqF1tcysdXCDVBCLB6vTJW_W_YfX",
    "https://drive.google.com/uc?export=download&id=1sVzIZ1Y7CyqAeXBM4EHhu7nyy00peGSb",
    "https://drive.google.com/uc?export=download&id=104pXXZ6W8hTdnS0y-kEEk369hZqEVy41",
    "https://drive.google.com/uc?export=download&id=1u47-S3ktaTcWcCqfoAr9_WWZS6PQB6ZP",
    "https://drive.google.com/uc?export=download&id=1OKwIkTtBLfm2FZJLqcS6QHh3auT63S5G",
    "https://drive.google.com/uc?export=download&id=1xvRLPqBZF0_dzSU65XbzpecoTDjuddNf",
    "https://drive.google.com/uc?export=download&id=1xBgtMfIMgQLyEh9cos50mAjeDPCnQixv",
    "https://drive.google.com/uc?export=download&id=1p2g7RxJutPBnlSNltAvUjaVsLuRawfPE",
    "https://drive.google.com/uc?export=download&id=1j3mWGLQA3vdiIaMhDsl50k7ySpwak8wf",
    "https://drive.google.com/uc?export=download&id=1HCrnJ3Ygr9wSbFwUW2eZd8iXuwlnrwI5",
    "https://drive.google.com/uc?export=download&id=1NKW4Pq9nJPO1eeP8Ca-UeBDUnSkBMjHJ",
]

current_track = 0
voice_client = None

intents = discord.Intents.default()
intents.voice_states = True
intents.members = True
bot = commands.Bot(command_prefix="!", intents=intents)

def play_next(error):
    global current_track, voice_client
    if voice_client and voice_client.is_connected():
        url = songs[current_track]
        current_track = (current_track + 1) % len(songs)
        logger.info(f"🎵 Запуск трека {current_track}/{len(songs)}")
        voice_client.play(discord.FFmpegPCMAudio(url), after=play_next)

@bot.event
async def on_voice_state_update(member, before, after):
    global voice_client
    # Защита от перемещения: если бота перетаскивают в другую комнату
    if member.id == bot.user.id and after.channel and after.channel.id != VOICE_CHANNEL_ID:
        guild = bot.get_guild(member.guild.id)
        target_channel = guild.get_channel(VOICE_CHANNEL_ID)
        if target_channel:
            logger.info(f"🔒 Бота попытались переместить, возвращаем в {target_channel.name}")
            await member.move_to(target_channel)

@bot.event
async def on_ready():
    logger.info(f"✅ Бот запущен как {bot.user}")
    logger.info(f"🎵 Начинаю подключение к голосовому каналу {VOICE_CHANNEL_ID}")
    await connect_to_voice()

async def connect_to_voice():
    global voice_client, current_track
    while True:
        try:
            logger.info(f"🔍 Поиск канала ID: {VOICE_CHANNEL_ID}")
            logger.info(f"🔍 Всего серверов: {len(bot.guilds)}")
            if bot.guilds:
                logger.info(f"🔍 Первый сервер: {bot.guilds[0].name}")

            channel = bot.get_channel(VOICE_CHANNEL_ID)
            if not channel:
                logger.error(f"❌ Голосовой канал не найден (ID: {VOICE_CHANNEL_ID})")
                await asyncio.sleep(10)
                continue

            logger.info(f"🔍 Канал найден: {channel.name}, тип: {channel.type}")
            if channel.type != discord.ChannelType.voice:
                logger.error("❌ Указанный канал не является голосовым")
                await asyncio.sleep(10)
                continue

            logger.info(f"🔗 Подключение к каналу {channel.name}")
            voice_client = await channel.connect()
            logger.info("✅ Подключено к голосовому каналу")

            # Запуск первого трека
            if songs:
                url = songs[current_track]
                current_track = (current_track + 1) % len(songs)
                logger.info(f"🎵 Запуск первого трека: {url}")
                voice_client.play(discord.FFmpegPCMAudio(url), after=play_next)
                logger.info("✅ Музыка запущена")
            else:
                logger.warning("⚠️ Список песен пуст, добавь ссылки в массив songs")

            # Поддерживаем соединение
            while voice_client.is_connected():
                await asyncio.sleep(1)

        except Exception as e:
            logger.error(f"❌ Ошибка: {e}")
            import traceback
            traceback.print_exc()
            await asyncio.sleep(5)

if __name__ == "__main__":
    if not TOKEN:
        logger.error("❌ BOT_TOKEN не найден в .env файле!")
        exit(1)
    
    # Запускаем keep-alive сервер
    keep_alive()
    
    # Запускаем бота
    bot.run(TOKEN)
